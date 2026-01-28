"""
Gemini AI Service with function calling, strict JSON schema, and self-check
"""
import os
import json
import asyncio
import warnings
from typing import Dict, List, Any, Optional, TYPE_CHECKING
import jsonschema
from pydantic import BaseModel, Field

# Try new genai package first, fallback to deprecated generativeai
try:
    import google.genai as genai
    from google.genai.types import HarmCategory, HarmBlockThreshold
    GEMINI_NEW_API = True
except ImportError:
    try:
        # Suppress deprecation warning since we use mock mode by default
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

class GeminiService:
    def __init__(self):
<<<<<<< HEAD
        from core.config import config
        self.api_key = config.GEMINI_API_KEY or ""
        self.model_name = config.GEMINI_MODEL
        self.use_mock = not config.should_use_real_llm()
=======
        self.api_key = os.getenv("GEMINI_API_KEY", "")
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-pro")
        self.use_mock = os.getenv("USE_MOCK_GEMINI", "true").lower() == "true" or not self.api_key or genai is None
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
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
    
    async def health_check(self) -> Dict[str, Any]:
        if self.use_mock:
            return {"status": "mock", "available": True}
        if self.model is None:
            return {"status": "error", "available": False, "error": "Model not initialized"}
        try:
<<<<<<< HEAD
            # Simple test call - use correct API based on version
            if GEMINI_NEW_API:
                # New API uses different method
                response = await asyncio.to_thread(
                    lambda: self.model.generate_content("test", generation_config={"max_output_tokens": 10})
                )
            else:
                # Old API
                response = await asyncio.to_thread(self.model.generate_content, "test")
            return {"status": "connected", "available": True}
        except Exception as e:
            error_msg = str(e)
            # Check if it's a model not found error
            if "not found" in error_msg.lower() or "not supported" in error_msg.lower():
                return {
                    "status": "error", 
                    "available": False, 
                    "error": f"Model {self.model_name} not found. Try 'gemini-1.5-flash' or 'gemini-1.5-pro'"
                }
            return {"status": "error", "available": False, "error": error_msg}
=======
            # Simple test call
            response = await asyncio.to_thread(self.model.generate_content, "test")
            return {"status": "connected", "available": True}
        except Exception as e:
            return {"status": "error", "available": False, "error": str(e)}
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    
    def _get_decision_schema(self) -> Dict[str, Any]:
        """Strict JSON schema for decision support"""
        return {
            "type": "object",
            "properties": {
                "ranked_decisions": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "title": {"type": "string"},
                            "priority_score": {"type": "number", "minimum": 0, "maximum": 100},
                            "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                            "uncertainty": {"type": "number", "minimum": 0, "maximum": 1},
                            "reasoning": {"type": "string"},
                            "conflicting_signals": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "missing_evidence": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "risk_factors": {
                                "type": "array",
                                "items": {"type": "string"}
                            }
                        },
                        "required": ["id", "title", "priority_score", "confidence", "uncertainty", "reasoning"]
                    }
                },
                "competing_signals": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "signal_id": {"type": "string"},
                            "signal_type": {"type": "string"},
                            "strength": {"type": "number", "minimum": 0, "maximum": 1},
                            "direction": {"type": "string", "enum": ["positive", "negative", "neutral"]},
                            "conflicts_with": {"type": "array", "items": {"type": "string"}},
                            "evidence": {"type": "string"}
                        },
                        "required": ["signal_id", "signal_type", "strength", "direction"]
                    }
                },
                "explanation": {
                    "type": "object",
                    "properties": {
                        "ranking_rationale": {"type": "string"},
                        "key_conflicts": {"type": "array", "items": {"type": "string"}},
                        "evidence_gaps": {"type": "array", "items": {"type": "string"}},
                        "confidence_breakdown": {"type": "object"}
                    },
                    "required": ["ranking_rationale", "key_conflicts", "evidence_gaps"]
                }
            },
            "required": ["ranked_decisions", "competing_signals", "explanation"]
        }
    
    def _get_function_declarations(self) -> List[Dict[str, Any]]:
        """Function declarations for Gemini function calling"""
        return [
            {
                "name": "analyze_decision_signals",
                "description": "Analyze competing signals for decision prioritization",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "signals": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "id": {"type": "string"},
                                    "type": {"type": "string"},
                                    "value": {"type": "number"},
                                    "timestamp": {"type": "string"}
                                }
                            }
                        }
                    }
                }
            },
            {
                "name": "calculate_uncertainty",
                "description": "Calculate uncertainty metrics for decisions",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "decision_id": {"type": "string"},
                        "signal_variance": {"type": "number"},
                        "evidence_quality": {"type": "number"}
                    }
                }
            }
        ]
    
    async def analyze_decisions(
        self,
        decisions: List[Dict[str, Any]],
        signals: List[Dict[str, Any]],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze decisions with competing signals, uncertainty, and explainability
        """
        if self.use_mock:
            return self._mock_analyze_decisions(decisions, signals, context)
        
        try:
            # Build prompt with strict schema requirement
            prompt = self._build_analysis_prompt(decisions, signals, context)
            
            # Use function calling
            tools = [{"function_declarations": self._get_function_declarations()}]
            
            # Generate with function calling
            try:
                # Try with tools (function calling)
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    prompt,
                    tools=tools,
                    generation_config={
                        "temperature": 0.3,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 8192,
                    }
                )
            except Exception as tool_error:
                # Fallback to basic generation if tools not supported
                print(f"Function calling not available, using basic generation: {tool_error}")
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    prompt,
                    generation_config={
                        "temperature": 0.3,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 8192,
                    }
                )
            
            # Extract function calls if any
            result_text = response.text
            
            # Parse JSON from response
            json_start = result_text.find("{")
            json_end = result_text.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                result_json = json.loads(result_text[json_start:json_end])
            else:
                # Try to extract JSON from function call
                if response.candidates and response.candidates[0].content:
                    for part in response.candidates[0].content.parts:
                        if hasattr(part, 'function_call'):
                            result_json = json.loads(part.function_call.args)
                            break
                else:
                    raise ValueError("No valid JSON found in response")
            
            # Validate against schema
            schema = self._get_decision_schema()
            jsonschema.validate(instance=result_json, schema=schema)
            
            # Self-check pass
            validated_result = await self._self_check(result_json, decisions, signals)
            
            return validated_result
            
        except Exception as e:
            # Fallback to mock on error
            print(f"Gemini error, using mock: {e}")
            return self._mock_analyze_decisions(decisions, signals, context)
    
    def _build_analysis_prompt(
        self,
        decisions: List[Dict[str, Any]],
        signals: List[Dict[str, Any]],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build structured prompt for analysis"""
        prompt = f"""You are an advanced analyst decision-support system. Analyze the following decisions and signals.

DECISIONS TO ANALYZE:
{json.dumps(decisions, indent=2)}

AVAILABLE SIGNALS:
{json.dumps(signals, indent=2)}

CONTEXT:
{json.dumps(context or {}, indent=2)}

REQUIREMENTS:
1. Rank decisions by priority_score (0-100) considering all signals
2. Calculate confidence (0-1) and uncertainty (0-1) for each decision
3. Identify competing/conflicting signals
4. List missing evidence that would improve confidence
5. Provide explainable reasoning for rankings

OUTPUT FORMAT (STRICT JSON SCHEMA):
{json.dumps(self._get_decision_schema(), indent=2)}

Return ONLY valid JSON matching this exact schema. Include:
- ranked_decisions: array of decisions with priority_score, confidence, uncertainty, reasoning
- competing_signals: array of signals with conflicts
- explanation: ranking_rationale, key_conflicts, evidence_gaps

Ensure all numbers are within specified ranges and all required fields are present."""
        return prompt
    
    async def _self_check(
        self,
        result: Dict[str, Any],
        original_decisions: List[Dict[str, Any]],
        original_signals: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Self-check pass: validate and enhance result"""
        # Validate schema compliance
        schema = self._get_decision_schema()
        jsonschema.validate(instance=result, schema=schema)
        
        # Ensure all original decisions are included
        decision_ids = {d.get("id") for d in original_decisions}
        result_ids = {d.get("id") for d in result.get("ranked_decisions", [])}
        
        if decision_ids != result_ids:
            # Add missing decisions with default values
            for decision in original_decisions:
                if decision.get("id") not in result_ids:
                    result["ranked_decisions"].append({
                        "id": decision.get("id"),
                        "title": decision.get("title", "Unknown"),
                        "priority_score": 50.0,
                        "confidence": 0.5,
                        "uncertainty": 0.5,
                        "reasoning": "Insufficient signal data for analysis",
                        "conflicting_signals": [],
                        "missing_evidence": ["Signal data"],
                        "risk_factors": []
                    })
        
        # Ensure all scores are in valid ranges
        for decision in result.get("ranked_decisions", []):
            decision["priority_score"] = max(0, min(100, decision.get("priority_score", 50)))
            decision["confidence"] = max(0, min(1, decision.get("confidence", 0.5)))
            decision["uncertainty"] = max(0, min(1, decision.get("uncertainty", 0.5)))
        
        return result
    
    def _mock_analyze_decisions(
        self,
        decisions: List[Dict[str, Any]],
        signals: List[Dict[str, Any]],
        context: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Mock analysis for demo reliability"""
        import random
        
        # Simulate ranking based on signal strength
        signal_strength = sum(s.get("value", 0) for s in signals) / max(len(signals), 1)
        
        ranked = []
        for i, decision in enumerate(decisions):
            base_score = 50 + (signal_strength * 30)
            priority = base_score + random.uniform(-10, 10)
            confidence = 0.6 + (signal_strength * 0.2) + random.uniform(-0.1, 0.1)
            uncertainty = 1.0 - confidence + random.uniform(-0.1, 0.1)
            
            ranked.append({
                "id": decision.get("id", f"decision_{i}"),
                "title": decision.get("title", f"Decision {i+1}"),
                "priority_score": max(0, min(100, priority)),
                "confidence": max(0, min(1, confidence)),
                "uncertainty": max(0, min(1, uncertainty)),
                "reasoning": f"Based on {len(signals)} signals with average strength {signal_strength:.2f}. Mock analysis indicates moderate priority.",
                "conflicting_signals": [s.get("id") for s in signals[:2]] if len(signals) > 1 else [],
                "missing_evidence": ["Historical trend data", "External validation"],
                "risk_factors": ["Uncertain signal quality", "Limited context"]
            })
        
        # Sort by priority
        ranked.sort(key=lambda x: x["priority_score"], reverse=True)
        
        return {
            "ranked_decisions": ranked,
            "competing_signals": [
                {
                    "signal_id": s.get("id", f"signal_{i}"),
                    "signal_type": s.get("type", "unknown"),
                    "strength": s.get("value", 0.5),
                    "direction": random.choice(["positive", "negative", "neutral"]),
                    "conflicts_with": [signals[j].get("id") for j in range(len(signals)) if j != i][:2],
                    "evidence": f"Mock signal data for {s.get('type', 'unknown')}"
                }
                for i, s in enumerate(signals[:5])
            ],
            "explanation": {
                "ranking_rationale": f"Mock analysis ranked {len(ranked)} decisions based on {len(signals)} available signals. Priority determined by signal strength and decision context.",
                "key_conflicts": [f"Signal {i} conflicts with Signal {i+1}" for i in range(min(2, len(signals)-1))],
                "evidence_gaps": ["Historical data", "External validation", "Real-time updates"],
                "confidence_breakdown": {
                    "signal_quality": 0.7,
                    "data_completeness": 0.6,
                    "context_relevance": 0.8
                }
            }
        }
    
    async def multimodal_analyze(
        self,
        text: str,
        image_data: Optional[bytes] = None
    ) -> Dict[str, Any]:
        """Multimodal analysis (text + image)"""
        if self.use_mock:
            return {
                "analysis": "Mock multimodal analysis",
                "text_insights": text[:100],
                "image_detected": image_data is not None,
                "confidence": 0.75
            }
        
        try:
            if image_data:
                import PIL.Image
                import io
                image = PIL.Image.open(io.BytesIO(image_data))
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    [text, image]
                )
            else:
                response = await asyncio.to_thread(
                    self.model.generate_content,
                    text
                )
            
            return {
                "analysis": response.text,
                "text_insights": text,
                "image_detected": image_data is not None,
                "confidence": 0.85
            }
        except Exception as e:
            return self._mock_analyze_decisions([], [], None)

