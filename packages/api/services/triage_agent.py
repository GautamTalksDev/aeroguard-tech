"""
Gemini Triage Agent - Advanced triage analysis with function calling and strict validation
Now uses AI Orchestrator to route tasks to appropriate providers
"""
import os
import json
import asyncio
import base64
from typing import Dict, List, Any, Optional
from datetime import datetime
from services.gemini_service import GeminiService
from services.ai_orchestrator_service import AIOrchestratorService
from services.embedding_service import EmbeddingService
from services.critique_agent import CritiqueAgent
from schemas.validator import validate_triage_response, SchemaValidationError
from schemas.schemas import TRIAGE_RESPONSE_SCHEMA, TRIAGE_REQUEST_SCHEMA

class TriageAgent:
    def __init__(self):
        self.gemini_service = GeminiService()
        self.ai_orchestrator = AIOrchestratorService()
        self.embedding_service = EmbeddingService()
        self.critique_agent = CritiqueAgent()
        self.use_mock = os.getenv("USE_MOCK_GEMINI", "true").lower() == "true" or self.gemini_service.use_mock
        self.max_retries = 2
    
    def _get_triage_function_declarations(self) -> List[Dict[str, Any]]:
        """Function declarations for triage agent"""
        return [
            {
                "name": "link_incidents",
                "description": "Link related incidents based on patterns, causality, or temporal relationships",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "incident_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "minItems": 2,
                            "description": "Array of incident IDs to link"
                        },
                        "link_type": {
                            "type": "string",
                            "enum": ["causal", "temporal", "correlation", "pattern"],
                            "description": "Type of link between incidents"
                        },
                        "confidence": {
                            "type": "number",
                            "minimum": 0.0,
                            "maximum": 1.0,
                            "description": "Confidence in the link (0-1)"
                        },
                        "reasoning": {
                            "type": "string",
                            "maxLength": 1000,
                            "description": "Explanation for why these incidents are linked"
                        }
                    },
                    "required": ["incident_ids", "link_type", "confidence", "reasoning"]
                }
            },
            {
                "name": "request_more_evidence",
                "description": "Request additional evidence to improve triage confidence",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "evidence_types": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "enum": ["historical", "external", "correlation", "validation", "context"]
                            },
                            "minItems": 1,
                            "description": "Types of evidence needed"
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "critical"],
                            "description": "Priority of evidence request"
                        },
                        "reason": {
                            "type": "string",
                            "maxLength": 500,
                            "description": "Reason why this evidence is needed"
                        }
                    },
                    "required": ["evidence_types", "priority", "reason"]
                }
            },
            {
                "name": "freeze_flow",
                "description": "Pause signal processing flow for review or investigation",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "duration_seconds": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 3600,
                            "description": "Duration to freeze flow in seconds"
                        },
                        "reason": {
                            "type": "string",
                            "maxLength": 500,
                            "description": "Reason for freezing the flow"
                        },
                        "affected_signals": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Signal IDs affected by the freeze"
                        }
                    },
                    "required": ["duration_seconds", "reason"]
                }
            },
            {
                "name": "escalate_to_human",
                "description": "Escalate triage decision to human analyst",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "severity": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "critical"],
                            "description": "Severity level requiring human review"
                        },
                        "reason": {
                            "type": "string",
                            "maxLength": 1000,
                            "description": "Reason for escalation"
                        },
                        "recommended_actions": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Recommended actions for human analyst"
                        },
                        "context_summary": {
                            "type": "string",
                            "maxLength": 2000,
                            "description": "Summary of context for human review"
                        }
                    },
                    "required": ["severity", "reason", "context_summary"]
                }
            }
        ]
    
    async def process_triage_request(
        self,
        signals: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Process triage request (alias for analyze_triage with simplified interface)
        """
        triage_request = {
            "request_id": f"req_{datetime.utcnow().timestamp()}",
            "signals": signals,
            "context": context,
            "options": {}
        }
        return await self.analyze_triage(triage_request)
    
    async def analyze_triage(
        self,
        triage_request: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze triage request with function calling and strict validation
        Auto-retries up to 2 times if validation fails
        """
        if self.use_mock:
            return await self._mock_analyze_triage(triage_request)
        
        # Validate input
        try:
            from schemas.validator import validate_triage_request
            validate_triage_request(triage_request)
        except SchemaValidationError as e:
            raise ValueError(f"Invalid TriageRequest: {e.message}")
        
        # Build prompt
        prompt = self._build_triage_prompt(triage_request)
        
        # Try with retries
        for attempt in range(self.max_retries + 1):
            try:
                # Generate with function calling
                response = await self._call_gemini_with_functions(prompt, triage_request)
                
                # Parse and validate response
                triage_response = self._parse_response(response)
                
                # Validate against schema
                validate_triage_response(triage_response)
                
                # Second pass: Critique agent
                top_signals = sorted(
                    triage_request.get("signals", []),
                    key=lambda x: abs(x.get("value", 0)),
                    reverse=True
                )[:5]
                
                # Use asyncio to run critique agent
                import asyncio
                critique = await asyncio.to_thread(
                    lambda: asyncio.run(self.critique_agent.critique_triage_result(
                        triage_response,
                        top_signals
                    ))
                ) if hasattr(asyncio, 'to_thread') else await self.critique_agent.critique_triage_result(
                    triage_response,
                    top_signals
                )
                
                # Merge critique into response
                triage_response["risks_if_wrong"] = critique.get("risks_if_wrong", [])
                triage_response["alternative_hypotheses"] = critique.get("alternative_hypotheses", [])
                
                # Merge missing evidence (combine with existing)
                existing_missing = triage_response.get("missing_evidence", [])
                critique_missing = critique.get("missing_evidence", [])
                
                # Merge and deduplicate
                merged_missing = existing_missing.copy()
                for crit_ev in critique_missing:
                    # Check if similar evidence already exists
                    if not any(
                        ev.get("description", "").lower() == crit_ev.get("description", "").lower()
                        for ev in existing_missing
                    ):
                        # Add critique-specific fields
                        merged_ev = {
                            "evidence_type": crit_ev.get("evidence_type", "external"),
                            "description": crit_ev.get("description", ""),
                            "impact": crit_ev.get("impact_on_confidence", "medium"),
                            "how_to_obtain": crit_ev.get("how_to_obtain", ""),
                            "suggested_sources": []
                        }
                        merged_missing.append(merged_ev)
                
                triage_response["missing_evidence"] = merged_missing
                
                # Re-validate with merged data
                validate_triage_response(triage_response)
                
                return triage_response
                
            except SchemaValidationError as e:
                if attempt < self.max_retries:
                    # Retry with repair prompt
                    repair_prompt = self._build_repair_prompt(triage_request, e.errors, attempt + 1)
                    prompt = repair_prompt
                    print(f"Schema validation failed, retrying (attempt {attempt + 2}/{self.max_retries + 1})...")
                else:
                    # Final attempt failed, use mock
                    print(f"All retries failed, using mock response")
                    return self._mock_analyze_triage(triage_request)
            except Exception as e:
                if attempt < self.max_retries:
                    print(f"Error on attempt {attempt + 1}, retrying: {e}")
                    await asyncio.sleep(1)  # Brief delay before retry
                else:
                    print(f"All retries failed, using mock response: {e}")
                    return self._mock_analyze_triage(triage_request)
    
    def _build_triage_prompt(self, request: Dict[str, Any]) -> str:
        """Build prompt for triage analysis"""
        signals = request.get("signals", [])
        context = request.get("context", {})
        has_image = bool(request.get("evidence_image_base64"))
        
        image_section = ""
        if has_image:
            image_section = """

EVIDENCE IMAGE:
An evidence image has been provided with this request. Analyze the image carefully and:
- Reference visual elements that support or contradict the signals
- Note any patterns, anomalies, or important details visible in the image
- Incorporate image-based insights into your hypotheses and confidence assessment
- Mention the image in your reasoning when relevant"""
        
        prompt = f"""You are an advanced triage agent analyzing competing signals.

TRIAGE REQUEST ID: {request.get("request_id", "unknown")}

COMPETING SIGNALS ({len(signals)} signals):
{json.dumps(signals, indent=2)}

CONTEXT:
- Timeframe: {context.get("timeframe", "unknown")}
- Domain: {context.get("domain", "unknown")}
- Priority: {context.get("priority", "medium")}
{image_section}

REQUIREMENTS:
1. Analyze all competing signals{(" and the provided evidence image" if has_image else "")}
2. Calculate confidence (0-1) and conflict_score (0-1)
3. Identify missing evidence that would improve confidence
4. Generate hypotheses explaining signal patterns (min 1, max 10){(" - incorporate image insights" if has_image else "")}
5. Create counterfactual scenarios
6. Use function calling when needed:
   - link_incidents(): If signals suggest related incidents
   - request_more_evidence(): If confidence is low
   - freeze_flow(): If signals are highly conflicting
   - escalate_to_human(): If confidence is critically low

OUTPUT FORMAT (STRICT JSON SCHEMA):
{json.dumps(TRIAGE_RESPONSE_SCHEMA, indent=2)}

You MUST return valid JSON matching this exact schema. All required fields must be present:
- request_id
- confidence (0-1)
- conflict_score (0-1)
- missing_evidence[] (array)
- hypotheses[] (array, min 1)
- counterfactuals[] (array)
- timestamp
- analysis_metadata

Return ONLY the JSON object, no additional text."""
        return prompt
    
    def _build_repair_prompt(
        self,
        request: Dict[str, Any],
        errors: List[str],
        attempt: int
    ) -> str:
        """Build repair prompt for retry"""
        base_prompt = self._build_triage_prompt(request)
        
        repair_section = f"""

VALIDATION ERRORS (Attempt {attempt}):
{chr(10).join(f"- {error}" for error in errors)}

REPAIR INSTRUCTIONS:
1. Fix all validation errors listed above
2. Ensure all required fields are present
3. Ensure all numbers are within specified ranges
4. Ensure all arrays meet minimum length requirements
5. Return ONLY valid JSON matching the schema exactly

Previous response was invalid. Please correct it and return valid JSON."""
        
        return base_prompt + repair_section
    
    async def _call_gemini_with_functions(
        self,
        prompt: str,
        request: Dict[str, Any]
    ) -> Any:
        """
        Call AI via orchestrator - routes to Gemini for multimodal or OpenRouter for text-only
        Falls back to direct Gemini call if orchestrator unavailable
        """
        # Check if we have images (multimodal)
        evidence_image = request.get("evidence_image_base64")
        has_images = bool(evidence_image)
        
        # Prepare images if present
        images = None
        if evidence_image:
            try:
                # Remove data URI prefix if present
                image_data = evidence_image
                if evidence_image.startswith("data:image/"):
                    image_data = evidence_image.split(",", 1)[1]
                
                image_bytes = base64.b64decode(image_data)
                images = [image_bytes]
            except Exception as e:
                print(f"Error processing image, continuing without it: {e}")
                has_images = False
        
        # Use orchestrator for routing (text-only tasks)
        # For multimodal tasks with images, we still use Gemini directly since
        # orchestrator's multimodal support needs full image handling
        if not has_images:
            try:
                # Text-only triage - use orchestrator to route to OpenRouter or Gemini
                orchestrator_result = await self.ai_orchestrator.text_analysis(
                    prompt=prompt,
                    context=request.get("context"),
                    system_prompt="You are an advanced triage agent. Return valid JSON matching the TriageResponse schema."
                )
                
                # Adapt orchestrator response to expected format
                if "result" in orchestrator_result:
                    result_data = orchestrator_result["result"]
                    
                    # Extract text from result
                    if isinstance(result_data, dict):
                        # Check if it's already a TriageResponse-like structure
                        if "confidence" in result_data and "hypotheses" in result_data:
                            # Already structured as triage response, convert to JSON string
                            result_text = json.dumps(result_data)
                        elif "text" in result_data:
                            # Text response, use it directly
                            result_text = result_data["text"]
                        else:
                            # Other dict structure, convert to JSON
                            result_text = json.dumps(result_data)
                    elif isinstance(result_data, str):
                        result_text = result_data
                    else:
                        # Other type, convert to string
                        result_text = json.dumps(result_data) if result_data else prompt
                    
                    # Create mock response object compatible with _parse_response
                    class MockResponse:
                        def __init__(self, text):
                            self.text = text
                            self.candidates = []
                    
                    return MockResponse(result_text)
            except Exception as e:
                print(f"Orchestrator call failed, falling back to direct Gemini: {e}")
                # Continue to fallback below
        
        # Fallback to direct Gemini call (original behavior)
        if not self.gemini_service.model:
            raise ValueError("Gemini model not available and orchestrator failed")
        
        tools = [{"function_declarations": self._get_triage_function_declarations()}]
        
        # Prepare content (text + optional image)
        content_parts = [prompt]
        
        # Add image if present
        if evidence_image:
            try:
                # Remove data URI prefix if present
                image_data = evidence_image
                if evidence_image.startswith("data:image/"):
                    # Extract base64 part
                    image_data = evidence_image.split(",", 1)[1]
                
                image_bytes = base64.b64decode(image_data)
                
                # Determine MIME type
                mime_type = "image/jpeg"
                if evidence_image.startswith("data:image/png"):
                    mime_type = "image/png"
                elif evidence_image.startswith("data:image/jpeg") or evidence_image.startswith("data:image/jpg"):
                    mime_type = "image/jpeg"
                
                # Add image part
                content_parts.append({
                    "mime_type": mime_type,
                    "data": image_bytes
                })
            except Exception as e:
                print(f"Error processing image, continuing without it: {e}")
        
        try:
            response = await asyncio.to_thread(
                self.gemini_service.model.generate_content,
                content_parts,
                tools=tools,
                generation_config={
                    "temperature": 0.3,
                    "top_p": 0.95,
                    "top_k": 40,
                    "max_output_tokens": 8192,
                }
            )
            return response
        except Exception as e:
            # Fallback without tools
            print(f"Function calling failed, trying without tools: {e}")
            try:
                response = await asyncio.to_thread(
                    self.gemini_service.model.generate_content,
                    content_parts,
                    generation_config={
                        "temperature": 0.3,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 8192,
                    }
                )
                return response
            except Exception as e2:
                # Final fallback: text only
                print(f"Multimodal failed, using text only: {e2}")
                response = await asyncio.to_thread(
                    self.gemini_service.model.generate_content,
                    prompt,
                    tools=tools,
                    generation_config={
                        "temperature": 0.3,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 8192,
                    }
                )
                return response
    
    def _parse_response(self, response: Any) -> Dict[str, Any]:
        """Parse Gemini response to extract JSON and function calls"""
        function_calls = []
        
        # Extract function calls first
        if hasattr(response, 'candidates') and response.candidates:
            for candidate in response.candidates:
                if hasattr(candidate, 'content') and candidate.content:
                    for part in candidate.content.parts:
                        if hasattr(part, 'function_call'):
                            func_call = part.function_call
                            func_name = func_call.name if hasattr(func_call, 'name') else None
                            func_args = func_call.args if hasattr(func_call, 'args') else {}
                            
                            if func_name:
                                # Parse args if it's a dict/string
                                if isinstance(func_args, str):
                                    try:
                                        func_args = json.loads(func_args)
                                    except:
                                        func_args = {}
                                
                                function_calls.append({
                                    "function_name": func_name,
                                    "parameters": func_args,
                                    "call_id": f"call_{len(function_calls)}",
                                    "timestamp": datetime.utcnow().isoformat()
                                })
        
        # Try to get text response
        response_text = response.text if hasattr(response, 'text') else str(response)
        
        # Extract JSON from response
        json_start = response_text.find("{")
        json_end = response_text.rfind("}") + 1
        
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            try:
                result = json.loads(json_str)
                # Add function calls to metadata
                if function_calls and "analysis_metadata" in result:
                    result["analysis_metadata"]["function_calls"] = function_calls
                elif function_calls:
                    if "analysis_metadata" not in result:
                        result["analysis_metadata"] = {}
                    result["analysis_metadata"]["function_calls"] = function_calls
                return result
            except json.JSONDecodeError as e:
                raise ValueError(f"Could not parse JSON from response: {e}")
        
        raise ValueError("Could not extract JSON from response")
    
    async def _mock_analyze_triage(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Mock triage analysis with deterministic JSON and simulated function calls
        """
        import hashlib
        from datetime import datetime
        
        # Deterministic based on request
        request_hash = hashlib.md5(
            json.dumps(request, sort_keys=True).encode()
        ).hexdigest()
        
        # Use hash to generate deterministic values
        hash_int = int(request_hash[:8], 16)
        
        signals = request.get("signals", [])
        signal_count = len(signals)
        signal_values = [s.get("value", 0) for s in signals]
        avg_signal = sum(signal_values) / max(len(signal_values), 1)
        
        # Deterministic confidence and conflict
        confidence = 0.5 + (hash_int % 30) / 100  # 0.5 to 0.8
        conflict_score = (hash_int % 50) / 100  # 0.0 to 0.5
        
        # Generate deterministic hypotheses
        hypotheses = []
        for i in range(min(3, signal_count)):
            hyp_hash = int(hashlib.md5(f"{request_hash}_{i}".encode()).hexdigest()[:8], 16)
            hypotheses.append({
                "hypothesis_id": f"hyp_{i}",
                "description": f"Hypothesis {i+1}: Signal pattern analysis based on {signal_count} signals",
                "probability": 0.3 + (hyp_hash % 40) / 100,
                "confidence": confidence - (i * 0.1),
                "supporting_signals": [s.get("signal_id", f"s{i}") for s in signals[:2]],
                "contradicting_signals": [],
                "reasoning": f"Deterministic analysis indicates pattern {i+1} with {confidence:.2f} confidence"
            })
        
        # Simulated function calls
        function_calls = []
        
        # Determine if we should call functions based on hash
        if hash_int % 3 == 0:
            function_calls.append({
                "function_name": "request_more_evidence",
                "parameters": {
                    "evidence_types": ["historical", "external"],
                    "priority": "high",
                    "reason": "Confidence below threshold, need additional context"
                },
                "call_id": f"call_{request_hash[:8]}",
                "timestamp": datetime.utcnow().isoformat()
            })
        
        if conflict_score > 0.4:
            function_calls.append({
                "function_name": "freeze_flow",
                "parameters": {
                    "duration_seconds": 300,
                    "reason": f"High conflict score ({conflict_score:.2f}) detected",
                    "affected_signals": [s.get("signal_id", "") for s in signals[:2]]
                },
                "call_id": f"call_{request_hash[8:16]}",
                "timestamp": datetime.utcnow().isoformat()
            })
        
        if confidence < 0.4:
            function_calls.append({
                "function_name": "escalate_to_human",
                "parameters": {
                    "severity": "high",
                    "reason": f"Low confidence ({confidence:.2f}) requires human review",
                    "recommended_actions": ["Review all signals", "Check external sources"],
                    "context_summary": f"Analysis of {signal_count} signals resulted in low confidence"
                },
                "call_id": f"call_{request_hash[16:24]}",
                "timestamp": datetime.utcnow().isoformat()
            })
        
        # Get critique (second pass)
        top_signals = sorted(
            signals,
            key=lambda x: abs(x.get("value", 0)),
            reverse=True
        )[:5]
        
        # Build initial response
        initial_response = {
            "request_id": request.get("request_id", "unknown"),
            "confidence": round(confidence, 4),
            "conflict_score": round(conflict_score, 4),
            "missing_evidence": [
                {
                    "evidence_type": "historical",
                    "description": "Historical patterns for similar signal combinations",
                    "impact": "high",
                    "suggested_sources": ["historical_db"]
                },
                {
                    "evidence_type": "external",
                    "description": "External market data and news",
                    "impact": "medium",
                    "suggested_sources": ["news_api"]
                }
            ],
            "hypotheses": hypotheses,
            "counterfactuals": [
                {
                    "counterfactual_id": "cf_1",
                    "description": "If signal values were inverted",
                    "scenario": "signal_change",
                    "impact": {
                        "confidence_change": 0.15,
                        "hypothesis_change": []
                    },
                    "conditions": ["Signal value inversion"]
                }
            ],
            "timestamp": datetime.utcnow().isoformat(),
            "analysis_metadata": {
                "model_version": "v1.0.0-mock",
                "processing_time_ms": 50,
                "signals_analyzed": signal_count,
                "warnings": [],
                "function_calls": function_calls  # Include simulated function calls
            }
        }
        
        # Get critique (use mock directly since we're in mock mode)
        critique = {
            "risks_if_wrong": [
                {
                    "risk": "Low confidence may indicate missing critical signals",
                    "severity": "medium",
                    "impact": "May miss important patterns"
                }
            ],
            "alternative_hypotheses": [
                {
                    "hypothesis": "Signals may be correlated rather than independent",
                    "plausibility": 0.6,
                    "reasoning": "Multiple signals from similar sources",
                    "supporting_signals": [s.get("signal_id", "") for s in top_signals[:2]]
                }
            ],
            "missing_evidence": [
                {
                    "evidence_type": "correlation",
                    "description": "Correlation analysis between signals",
                    "impact_on_confidence": "high",
                    "how_to_obtain": "Run correlation analysis on signal history"
                }
            ]
        }
        
        # Merge critique
        initial_response["risks_if_wrong"] = critique.get("risks_if_wrong", [])
        initial_response["alternative_hypotheses"] = critique.get("alternative_hypotheses", [])
        
        # Merge missing evidence
        existing_missing = initial_response.get("missing_evidence", [])
        critique_missing = critique.get("missing_evidence", [])
        
        merged_missing = existing_missing.copy()
        for crit_ev in critique_missing:
            if not any(
                ev.get("description", "").lower() == crit_ev.get("description", "").lower()
                for ev in existing_missing
            ):
                merged_ev = {
                    "evidence_type": crit_ev.get("evidence_type", "external"),
                    "description": crit_ev.get("description", ""),
                    "impact": crit_ev.get("impact_on_confidence", "medium"),
                    "how_to_obtain": crit_ev.get("how_to_obtain", ""),
                    "suggested_sources": []
                }
                merged_missing.append(merged_ev)
        
        initial_response["missing_evidence"] = merged_missing
        
        return initial_response

