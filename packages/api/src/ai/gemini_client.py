"""
Gemini Multimodal Triage Client
Analyzes incidents with image, sensor, location, and timestamp data
Forces strict JSON output matching IncidentAnalysis schema
"""
import os
import json
import base64
import asyncio
import time
from typing import Dict, Any, Optional, Tuple, List
from datetime import datetime
import warnings

# Try to import Gemini
try:
    import google.genai as genai
    from google.genai.types import HarmCategory, HarmBlockThreshold
    GEMINI_NEW_API = True
except ImportError:
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=FutureWarning)
            from google import generativeai as genai
            from google.generativeai.types import HarmCategory, HarmBlockThreshold
        GEMINI_NEW_API = False
    except ImportError:
        genai = None
        HarmCategory = None
        HarmBlockThreshold = None
        GEMINI_NEW_API = False

<<<<<<< HEAD
from core.config import config
=======
from config import config
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

# IncidentAnalysis schema (matches TypeScript schema)
INCIDENT_ANALYSIS_SCHEMA = {
    "type": "object",
    "required": ["incident_type", "severity", "confidence", "explanation", "supporting_factors"],
    "properties": {
        "incident_type": {
            "type": "string",
            "minLength": 1
        },
        "severity": {
            "type": "string",
            "enum": ["low", "medium", "high", "critical"]
        },
        "confidence": {
            "type": "number",
            "minimum": 0,
            "maximum": 1
        },
        "explanation": {
            "type": "string",
            "minLength": 10
        },
        "supporting_factors": {
            "type": "array",
            "items": {"type": "string"},
            "minItems": 1
        }
    },
    "additionalProperties": False
}


class GeminiMultimodalError(Exception):
    """Custom error for Gemini multimodal triage"""
    def __init__(self, message: str, parse_errors: Optional[list] = None):
        self.message = message
        self.parse_errors = parse_errors or []
        super().__init__(self.message)


class GeminiMultimodalClient:
    """Client for Gemini multimodal incident analysis"""
    
    PROMPT_VERSION = "v1.0.0"
    DEFAULT_MODEL = "gemini-pro-vision"  # Vision-capable model
    
    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        """
        Initialize Gemini multimodal client
        
        Args:
            api_key: Gemini API key. If None, uses GEMINI_API_KEY from config
            model_name: Model name. If None, uses GEMINI_MODEL from config or default
        """
        self.api_key = api_key or config.GEMINI_API_KEY
        self.model_name = model_name or config.GEMINI_MODEL or self.DEFAULT_MODEL
        self.use_mock = config.USE_MOCK_GEMINI or not self.api_key or genai is None
        
        if not self.use_mock and genai is not None:
            try:
                genai.configure(api_key=self.api_key)
                if HarmCategory and HarmBlockThreshold:
                    self.model = genai.GenerativeModel(
                        self.model_name,
                        safety_settings={
                            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                        }
                    )
                else:
                    self.model = genai.GenerativeModel(self.model_name)
            except Exception as e:
                print(f"Gemini initialization error, using mock: {e}")
                self.use_mock = True
                self.model = None
        else:
            self.model = None
    
    def _build_multimodal_prompt(
        self,
        image_base64: str,
        sensor: Optional[Dict[str, Any]],
        location: Optional[Dict[str, Any]],
        timestamp: str
    ) -> str:
        """Build prompt for multimodal analysis"""
        
        # Build context sections
        context_parts = []
        
        if sensor:
            sensor_text = json.dumps(sensor, indent=2)
            context_parts.append(f"SENSOR DATA:\n{sensor_text}")
        
        if location:
            location_text = json.dumps(location, indent=2)
            context_parts.append(f"LOCATION DATA:\n{location_text}")
        
        context_parts.append(f"TIMESTAMP: {timestamp}")
        
        context_section = "\n\n".join(context_parts) if context_parts else "No additional context provided."
        
        prompt = f"""You are an advanced incident analysis system. Analyze the provided image and context data to determine the incident type, severity, and supporting factors.

CONTEXT:
{context_section}

IMAGE:
An evidence image has been provided. Analyze it carefully for:
- Visual indicators of incidents (damage, anomalies, suspicious activity)
- Patterns or signatures that match known incident types
- Severity indicators visible in the image
- Supporting evidence that confirms or contradicts sensor data

REQUIREMENTS:
1. Analyze the image in combination with sensor and location data
2. Determine the incident type (e.g., "suspicious_transaction", "security_breach", "equipment_failure", "environmental_hazard")
3. Assess severity: low, medium, high, or critical
4. Calculate confidence (0-1) based on how clearly the evidence supports your assessment
5. Provide a detailed explanation (minimum 10 characters) of your analysis
6. List at least one supporting factor that led to your assessment

OUTPUT FORMAT:
You MUST return ONLY valid JSON matching this exact schema:
{json.dumps(INCIDENT_ANALYSIS_SCHEMA, indent=2)}

CRITICAL: Return ONLY the JSON object, no additional text, no markdown, no code blocks. Start with {{ and end with }}.

Example valid output:
{{
  "incident_type": "suspicious_transaction",
  "severity": "high",
  "confidence": 0.85,
  "explanation": "The image shows unusual transaction patterns combined with sensor data indicating abnormal account activity. Multiple visual indicators suggest potential fraud.",
  "supporting_factors": [
    "Image shows transaction amount 10x higher than account average",
    "Sensor data indicates login from new device",
    "Location data shows transaction from unusual geographic region"
  ]
}}"""
        
        return prompt
    
    def _build_repair_prompt(
        self,
        image_base64: str,
        sensor: Optional[Dict[str, Any]],
        location: Optional[Dict[str, Any]],
        timestamp: str,
        parse_errors: list
    ) -> str:
        """Build repair prompt with validation errors"""
        base_prompt = self._build_multimodal_prompt(image_base64, sensor, location, timestamp)
        
        repair_section = f"""

VALIDATION ERRORS:
Your previous response failed validation. Errors:
{chr(10).join(f"- {error}" for error in parse_errors)}

REPAIR INSTRUCTIONS:
1. Fix ALL validation errors listed above
2. Ensure ALL required fields are present: incident_type, severity, confidence, explanation, supporting_factors
3. Ensure severity is exactly one of: "low", "medium", "high", "critical"
4. Ensure confidence is a number between 0 and 1
5. Ensure explanation is at least 10 characters
6. Ensure supporting_factors is an array with at least 1 string
7. Return ONLY valid JSON - no markdown, no code blocks, no additional text
8. Start with {{ and end with }}

Return the corrected JSON now:"""
        
        return base_prompt + repair_section
    
    def _parse_image_base64(self, image_base64: str) -> Tuple[bytes, str]:
        """
        Parse base64 image string and return (image_bytes, mime_type)
        
        Args:
            image_base64: Base64 string, optionally with data URI prefix
        
        Returns:
            Tuple of (image_bytes, mime_type)
        """
        # Remove data URI prefix if present
        if image_base64.startswith("data:image/"):
            # Extract mime type
            mime_part = image_base64.split(";")[0]
            mime_type = mime_part.split(":")[1]  # e.g., "image/png"
            
            # Extract base64 data
            base64_data = image_base64.split(",", 1)[1]
        else:
            # Assume PNG if no prefix
            mime_type = "image/png"
            base64_data = image_base64
        
        # Decode base64
        try:
            image_bytes = base64.b64decode(base64_data)
        except Exception as e:
            raise GeminiMultimodalError(f"Failed to decode base64 image: {str(e)}")
        
        return image_bytes, mime_type
    
    def _validate_incident_analysis(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate incident analysis against schema
        
        Returns:
            Tuple of (is_valid, errors_list)
        """
        errors = []
        
        # Check required fields
        required_fields = ["incident_type", "severity", "confidence", "explanation", "supporting_factors"]
        for field in required_fields:
            if field not in data:
                errors.append(f"Missing required field: {field}")
        
        # Validate severity
        if "severity" in data:
            valid_severities = ["low", "medium", "high", "critical"]
            if data["severity"] not in valid_severities:
                errors.append(f"Invalid severity: {data['severity']}. Must be one of: {', '.join(valid_severities)}")
        
        # Validate confidence
        if "confidence" in data:
            conf = data["confidence"]
            if not isinstance(conf, (int, float)):
                errors.append(f"Confidence must be a number, got {type(conf).__name__}")
            elif not (0 <= conf <= 1):
                errors.append(f"Confidence must be between 0 and 1, got {conf}")
        
        # Validate explanation
        if "explanation" in data:
            exp = data["explanation"]
            if not isinstance(exp, str):
                errors.append(f"Explanation must be a string, got {type(exp).__name__}")
            elif len(exp) < 10:
                errors.append(f"Explanation must be at least 10 characters, got {len(exp)}")
        
        # Validate supporting_factors
        if "supporting_factors" in data:
            factors = data["supporting_factors"]
            if not isinstance(factors, list):
                errors.append(f"supporting_factors must be an array, got {type(factors).__name__}")
            elif len(factors) < 1:
                errors.append("supporting_factors must have at least 1 item")
            else:
                for i, factor in enumerate(factors):
                    if not isinstance(factor, str):
                        errors.append(f"supporting_factors[{i}] must be a string, got {type(factor).__name__}")
        
        # Check for additional properties
        allowed_fields = set(required_fields)
        for key in data.keys():
            if key not in allowed_fields:
                errors.append(f"Unexpected field: {key}. Schema does not allow additional properties.")
        
        return len(errors) == 0, errors
    
    async def analyze_multimodal(
        self,
        image_base64: str,
        sensor: Optional[Dict[str, Any]] = None,
        location: Optional[Dict[str, Any]] = None,
        timestamp: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze multimodal incident data (image + sensor + location + timestamp)
        
        Args:
            image_base64: Base64-encoded image (with or without data URI prefix)
            sensor: Optional sensor data dict
            location: Optional location data dict (e.g., {"lat": 0.0, "lng": 0.0, "label": "Location"})
            timestamp: Optional ISO 8601 timestamp (defaults to current time)
        
        Returns:
            Dict with:
                - analysis: IncidentAnalysis dict (incident_type, severity, confidence, explanation, supporting_factors)
                - meta: Metadata dict (model, prompt_version, latency_ms)
        
        Raises:
            GeminiMultimodalError: If analysis fails
        """
        if timestamp is None:
            timestamp = datetime.utcnow().isoformat()
        
        start_time = time.time()
        
        # Mock mode
        if self.use_mock or self.model is None:
            return self._mock_analyze_multimodal(image_base64, sensor, location, timestamp)
        
        # Parse image
        try:
            image_bytes, mime_type = self._parse_image_base64(image_base64)
        except GeminiMultimodalError as e:
            raise GeminiMultimodalError(f"Image parsing failed: {str(e)}")
        
        # Build prompt
        prompt = self._build_multimodal_prompt(image_base64, sensor, location, timestamp)
        
        # Prepare image for Gemini
        try:
            import PIL.Image
            import io
            image = PIL.Image.open(io.BytesIO(image_bytes))
        except ImportError:
            raise GeminiMultimodalError("PIL (Pillow) is required for image processing. Install with: pip install Pillow")
        except Exception as e:
            raise GeminiMultimodalError(f"Failed to open image: {str(e)}")
        
        # Try analysis (with retry on parse failure)
        for attempt in range(2):  # Initial attempt + 1 retry
            try:
                # Call Gemini with image and prompt
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    [prompt, image],
                    generation_config={
                        "temperature": 0.3,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 2048,
                    }
                )
                
                response_text = response.text.strip()
                
                # Remove markdown code blocks if present
                if response_text.startswith("```json"):
                    response_text = response_text[7:]  # Remove ```json
                elif response_text.startswith("```"):
                    response_text = response_text[3:]  # Remove ```
                
                if response_text.endswith("```"):
                    response_text = response_text[:-3]  # Remove closing ```
                
                response_text = response_text.strip()
                
                # Extract JSON
                json_start = response_text.find("{")
                json_end = response_text.rfind("}") + 1
                
                if json_start < 0 or json_end <= json_start:
                    raise ValueError("No JSON object found in response")
                
                json_str = response_text[json_start:json_end]
                
                # Parse JSON
                try:
                    analysis_data = json.loads(json_str)
                except json.JSONDecodeError as e:
                    if attempt == 0:
                        # Retry with repair prompt
                        parse_errors = [f"JSON parse error: {str(e)}"]
                        prompt = self._build_repair_prompt(image_base64, sensor, location, timestamp, parse_errors)
                        print(f"JSON parse failed, retrying with repair prompt...")
                        continue
                    else:
                        raise GeminiMultimodalError(f"Failed to parse JSON after retry: {str(e)}", parse_errors=[str(e)])
                
                # Validate against schema
                is_valid, validation_errors = self._validate_incident_analysis(analysis_data)
                
                if not is_valid:
                    if attempt == 0:
                        # Retry with repair prompt
                        prompt = self._build_repair_prompt(image_base64, sensor, location, timestamp, validation_errors)
                        print(f"Validation failed, retrying with repair prompt...")
                        continue
                    else:
                        raise GeminiMultimodalError(
                            f"Validation failed after retry: {', '.join(validation_errors)}",
                            parse_errors=validation_errors
                        )
                
                # Success!
                latency_ms = (time.time() - start_time) * 1000
                
                return {
                    "analysis": analysis_data,
                    "meta": {
                        "model": self.model_name,
                        "prompt_version": self.PROMPT_VERSION,
                        "latency_ms": round(latency_ms, 2)
                    }
                }
                
            except GeminiMultimodalError:
                # Re-raise our custom errors
                raise
            except Exception as e:
                if attempt == 0:
                    # Retry on any other error
                    print(f"Error on attempt {attempt + 1}, retrying: {str(e)}")
                    await asyncio.sleep(0.5)  # Brief delay
                    continue
                else:
                    raise GeminiMultimodalError(f"Analysis failed after retry: {str(e)}")
        
        # Should never reach here
        raise GeminiMultimodalError("Analysis failed after all retries")
    
    def _mock_analyze_multimodal(
        self,
        image_base64: str,
        sensor: Optional[Dict[str, Any]],
        location: Optional[Dict[str, Any]],
        timestamp: str
    ) -> Dict[str, Any]:
        """Mock multimodal analysis for testing"""
        import hashlib
        
        # Deterministic mock based on inputs
        input_hash = hashlib.md5(
            f"{image_base64[:100]}{json.dumps(sensor)}{json.dumps(location)}{timestamp}".encode()
        ).hexdigest()
        
        hash_int = int(input_hash[:8], 16)
        
        # Deterministic values
        severity_options = ["low", "medium", "high", "critical"]
        severity = severity_options[hash_int % 4]
        
        confidence = 0.6 + (hash_int % 30) / 100  # 0.6 to 0.9
        
        incident_types = [
            "suspicious_transaction",
            "security_breach",
            "equipment_failure",
            "environmental_hazard",
            "unauthorized_access"
        ]
        incident_type = incident_types[hash_int % len(incident_types)]
        
        analysis = {
            "incident_type": incident_type,
            "severity": severity,
            "confidence": round(confidence, 2),
            "explanation": f"Mock analysis: Detected {incident_type} with {severity} severity based on image and sensor data. This is a deterministic mock response for testing.",
            "supporting_factors": [
                f"Image analysis indicates {incident_type} pattern",
                f"Sensor data shows {severity} level indicators",
                "Mock supporting factor for testing"
            ]
        }
        
        return {
            "analysis": analysis,
            "meta": {
                "model": f"{self.model_name}-mock",
                "prompt_version": self.PROMPT_VERSION,
                "latency_ms": 50.0
            }
        }


# Convenience function
async def analyze_multimodal(
    image_base64: str,
    sensor: Optional[Dict[str, Any]] = None,
    location: Optional[Dict[str, Any]] = None,
    timestamp: Optional[str] = None,
    api_key: Optional[str] = None,
    model_name: Optional[str] = None
) -> Dict[str, Any]:
    """
    Convenience function for multimodal analysis
    
    Args:
        image_base64: Base64-encoded image
        sensor: Optional sensor data dict
        location: Optional location data dict
        timestamp: Optional ISO 8601 timestamp
        api_key: Optional API key (uses config if not provided)
        model_name: Optional model name (uses config if not provided)
    
    Returns:
        Dict with 'analysis' and 'meta' keys
    """
    client = GeminiMultimodalClient(api_key=api_key, model_name=model_name)
    return await client.analyze_multimodal(image_base64, sensor, location, timestamp)

