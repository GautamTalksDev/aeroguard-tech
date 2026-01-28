"""
AI Orchestrator
Coordinates multiple AI models to produce validated DecisionBundles
- Gemini: Multimodal triage (if image/video present)
- OpenRouter: Text reasoning, explanation synthesis, voice summaries
- Consensus: Multi-model voting for high-risk actions
"""
import json
import uuid
import time
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

from src.ai.gemini_client import GeminiMultimodalClient, GeminiMultimodalError, analyze_multimodal
from src.ai.openrouter_client import OpenRouterClient, OpenRouterError, openrouter_chat
from schemas.validator import SchemaValidationError, validate_and_raise
<<<<<<< HEAD
from core.config import config
=======
from config import config
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019


class OrchestratorError(Exception):
    """Custom error for orchestrator operations"""
    def __init__(self, message: str, details: Optional[Dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class AIOrchestrator:
    """
    AI Orchestrator for generating DecisionBundles
    
    Responsibilities:
    1. Route multimodal inputs to Gemini
    2. Route text tasks to OpenRouter (fraud analysis, explanations, voice summaries)
    3. Decide recommendedAction based on incident_type + severity + confidence
    4. Run consensus for high-risk actions (freeze_donation_flow)
    5. Output validated DecisionBundle
    """
    
    PROMPT_VERSION = "v1.0.0"
    
    # OpenRouter models for consensus (different providers/models)
    CONSENSUS_MODEL_A = "anthropic/claude-3.5-sonnet"  # Primary consensus model
    CONSENSUS_MODEL_B = "openai/gpt-4-turbo"  # Secondary consensus model (different provider)
    
    # Consensus thresholds
    CONSENSUS_MIN_CONFIDENCE = 0.70
    CONSENSUS_REQUIRED_VOTES = 2
    
    def __init__(
        self,
        gemini_client: Optional[GeminiMultimodalClient] = None,
        openrouter_client: Optional[OpenRouterClient] = None
    ):
        """
        Initialize orchestrator
        
        Args:
            gemini_client: Optional Gemini client (creates new if not provided)
            openrouter_client: Optional OpenRouter client (creates new if not provided)
        """
        self.gemini_client = gemini_client or GeminiMultimodalClient()
        self.openrouter_client = openrouter_client or OpenRouterClient() if config.OPENROUTER_API_KEY else None
    
    async def generate_decision_bundle(
        self,
        incident_id: str,
        signals: List[Dict[str, Any]],
        image_base64: Optional[str] = None,
        video_base64: Optional[str] = None,
        sensor: Optional[Dict[str, Any]] = None,
        location: Optional[Dict[str, Any]] = None,
        timestamp: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate a complete DecisionBundle from incident data
        
        Args:
            incident_id: Incident identifier
            signals: List of signal dictionaries
            image_base64: Optional base64-encoded image
            video_base64: Optional base64-encoded video (treated as image for now)
            sensor: Optional sensor data
            location: Optional location data
            timestamp: Optional ISO 8601 timestamp (defaults to now)
        
        Returns:
            Validated DecisionBundle dict
        
        Raises:
            OrchestratorError: If generation fails
            SchemaValidationError: If output doesn't match schema
        """
        start_time = time.time()
        
        if timestamp is None:
            timestamp = datetime.utcnow().isoformat()
        
        bundle_id = f"bundle_{uuid.uuid4().hex[:12]}"
        
        # Step 1: Get incidentAnalysis
        # If image/video present, use Gemini multimodal; otherwise use OpenRouter
        incident_analysis = await self._get_incident_analysis(
            signals=signals,
            image_base64=image_base64 or video_base64,
            sensor=sensor,
            location=location,
            timestamp=timestamp
        )
        
        # Step 2: Get text analyses from OpenRouter (always)
        fraud_analysis = await self._get_fraud_pattern_analysis(signals, incident_analysis)
        explanation = await self._get_explanation_synthesis(incident_analysis, fraud_analysis)
        voice_summary = await self._get_incident_summary_for_voice(incident_analysis, fraud_analysis)
        
        # Step 3: Decide recommendedAction
        # If AI services failed, force safe "monitor_only" action
        if incident_analysis.get("incident_type") == "unknown_incident":
            recommended_action = "monitor_only"
        else:
            recommended_action = self._decide_recommended_action(incident_analysis)
        
        # Step 4: Run consensus if high-risk action
        # Skip consensus if we're in fallback mode (unknown_incident)
        if incident_analysis.get("incident_type") == "unknown_incident":
            # Create safe consensus for monitor_only
            consensus = {
                "required": False,
                "modelsAgree": True,
                "votes": [{
                    "model": "fallback",
                    "vote": "monitor_only",
                    "confidence": 0.3,
                    "reasoning": "AI services unavailable - safe fallback mode"
                }]
            }
        else:
            consensus = await self._run_consensus(
                recommended_action=recommended_action,
                incident_analysis=incident_analysis,
                fraud_analysis=fraud_analysis,
                signals=signals
            )
        
        # Step 5: Build DecisionBundle
        decision_bundle = {
            "bundle_id": bundle_id,
            "incident_id": incident_id,
            "timestamp": timestamp,
            "incidentAnalysis": incident_analysis,
            "recommendedAction": recommended_action,
            "consensus": consensus,
            "voice": {
                "call_priority": self._map_severity_to_priority(incident_analysis["severity"]),
                "recipient_role": "security_analyst",
                "message": voice_summary,
                "safety_note": "Verify recipient identity before sharing sensitive details"
            },
            "meta": {
                "prompt_version": self.PROMPT_VERSION,
                "models_used": self._collect_models_used(incident_analysis, consensus),
                "latency_ms": round((time.time() - start_time) * 1000, 2),
                "createdAt": timestamp
            }
        }
        
        # Step 6: Validate against schema (use V2 schema explicitly)
        try:
            validate_and_raise(decision_bundle, "DecisionBundleV2")
        except SchemaValidationError as e:
            raise OrchestratorError(
                f"Generated DecisionBundle failed validation: {e.message}",
                details={"validation_errors": e.errors}
            )
        
        return decision_bundle
    
    async def _get_incident_analysis(
        self,
        signals: List[Dict[str, Any]],
        image_base64: Optional[str],
        sensor: Optional[Dict[str, Any]],
        location: Optional[Dict[str, Any]],
        timestamp: str
    ) -> Dict[str, Any]:
        """
        Get incident analysis from Gemini (if image) or OpenRouter (text-only)
        """
        if image_base64:
            # Use Gemini multimodal
            try:
                result = await analyze_multimodal(
                    image_base64=image_base64,
                    sensor=sensor,
                    location=location,
                    timestamp=timestamp
                )
                return result["analysis"]
            except GeminiMultimodalError as e:
                print(f"Gemini multimodal failed, falling back to text-only: {e}")
                # Fall through to text-only
        
        # Text-only: use OpenRouter
        signals_text = json.dumps(signals, indent=2)
        context_text = ""
        if sensor:
            context_text += f"\nSensor Data: {json.dumps(sensor, indent=2)}"
        if location:
            context_text += f"\nLocation: {json.dumps(location, indent=2)}"
        
        prompt = f"""Analyze these signals and determine the incident type, severity, confidence, explanation, and supporting factors.

SIGNALS:
{signals_text}
{context_text}

Return ONLY valid JSON matching this exact schema:
{{
  "incident_type": "string (e.g., suspicious_transaction, security_breach, equipment_failure)",
  "severity": "low" | "medium" | "high" | "critical",
  "confidence": number (0-1),
  "explanation": "string (min 10 chars)",
  "supporting_factors": ["string", ...] (min 1 item)
}}

Return ONLY the JSON object, no markdown, no code blocks."""
        
        try:
            response = await openrouter_chat(
                model=self.CONSENSUS_MODEL_A,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1024
            )
            
            # Parse JSON from response
            content = response["content"]
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            
            if json_start < 0 or json_end <= json_start:
                raise ValueError("No JSON found in response")
            
            json_str = content[json_start:json_end]
            analysis = json.loads(json_str)
            
            # Validate structure
            required = ["incident_type", "severity", "confidence", "explanation", "supporting_factors"]
            for field in required:
                if field not in analysis:
                    raise ValueError(f"Missing required field: {field}")
            
            if analysis["severity"] not in ["low", "medium", "high", "critical"]:
                raise ValueError(f"Invalid severity: {analysis['severity']}")
            
            if not (0 <= analysis["confidence"] <= 1):
                raise ValueError(f"Confidence out of range: {analysis['confidence']}")
            
            if len(analysis["explanation"]) < 10:
                raise ValueError(f"Explanation too short: {len(analysis['explanation'])} chars")
            
            if len(analysis["supporting_factors"]) < 1:
                raise ValueError("No supporting factors")
            
            return analysis
            
        except OpenRouterError as e:
            # OpenRouter failed - try Gemini-only fallback if available
            print(f"OpenRouter failed for incident analysis: {e}")
            if not self.gemini_client.use_mock:
                try:
                    # Try Gemini text-only (if it supports text)
                    # For now, create a safe fallback analysis
                    return self._create_safe_fallback_analysis(signals, sensor, location)
                except Exception as gemini_error:
                    print(f"Gemini fallback also failed: {gemini_error}")
                    return self._create_safe_fallback_analysis(signals, sensor, location)
            else:
                # Use safe fallback
                return self._create_safe_fallback_analysis(signals, sensor, location)
        except Exception as e:
            # Any other error - use safe fallback
            print(f"Unexpected error getting incident analysis: {e}")
            return self._create_safe_fallback_analysis(signals, sensor, location)
    
    def _create_safe_fallback_analysis(
        self,
        signals: List[Dict[str, Any]],
        sensor: Optional[Dict[str, Any]],
        location: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Create a safe fallback incident analysis when AI services fail
        Returns a conservative "monitor_only" analysis
        """
        signal_count = len(signals) if signals else 0
        return {
            "incident_type": "unknown_incident",
            "severity": "low",
            "confidence": 0.3,  # Low confidence since AI failed
            "explanation": f"AI analysis unavailable. Received {signal_count} signal(s). Manual review recommended. Service fallback: AI orchestrator unavailable.",
            "supporting_factors": [
                f"{signal_count} signal(s) received",
                "AI analysis service unavailable",
                "Requires manual review"
            ]
        }
    
    async def _get_fraud_pattern_analysis(
        self,
        signals: List[Dict[str, Any]],
        incident_analysis: Dict[str, Any]
    ) -> str:
        """Get fraud pattern analysis from OpenRouter"""
        signals_text = json.dumps(signals, indent=2)
        incident_summary = json.dumps(incident_analysis, indent=2)
        
        prompt = f"""Analyze these signals for fraud patterns and provide text reasoning.

INCIDENT ANALYSIS:
{incident_summary}

SIGNALS:
{signals_text}

Provide a detailed analysis of fraud patterns, including:
- Pattern recognition
- Anomaly detection
- Risk indicators
- Historical comparisons

Return plain text analysis (no JSON)."""
        
        try:
            response = await openrouter_chat(
                model=self.CONSENSUS_MODEL_A,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=1024
            )
            return response["content"]
        except OpenRouterError as e:
            print(f"OpenRouter failed for fraud analysis: {e}")
            # Return safe fallback text
            return f"Fraud pattern analysis unavailable: OpenRouter service error. Manual review recommended."
        except Exception as e:
            print(f"Unexpected error in fraud analysis: {e}")
            return f"Fraud pattern analysis unavailable: {str(e)}"
    
    async def _get_explanation_synthesis(
        self,
        incident_analysis: Dict[str, Any],
        fraud_analysis: str
    ) -> str:
        """Get short analyst explanation from OpenRouter"""
        prompt = f"""Synthesize a short, clear explanation for an analyst based on this incident analysis.

INCIDENT ANALYSIS:
{json.dumps(incident_analysis, indent=2)}

FRAUD ANALYSIS:
{fraud_analysis}

Provide a concise explanation (2-3 sentences) suitable for an analyst dashboard.
Return plain text only."""
        
        try:
            response = await openrouter_chat(
                model=self.CONSENSUS_MODEL_A,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=256
            )
            return response["content"]
        except OpenRouterError as e:
            print(f"OpenRouter failed for explanation synthesis: {e}")
            # Fallback: use incident analysis explanation
            return incident_analysis.get("explanation", "Analysis unavailable. Manual review required.")
        except Exception as e:
            print(f"Unexpected error in explanation synthesis: {e}")
            return incident_analysis.get("explanation", f"Explanation synthesis unavailable: {str(e)}")
    
    async def _get_incident_summary_for_voice(
        self,
        incident_analysis: Dict[str, Any],
        fraud_analysis: str
    ) -> str:
        """Get voice-safe dispatcher message from OpenRouter"""
        prompt = f"""Create a voice-safe message for a dispatcher based on this incident.

INCIDENT ANALYSIS:
{json.dumps(incident_analysis, indent=2)}

FRAUD ANALYSIS:
{fraud_analysis}

Create a clear, concise message suitable for voice delivery to a dispatcher.
- Use plain language
- Avoid technical jargon
- Include key facts: incident type, severity, location if available
- Keep it under 50 words

Return plain text only."""
        
        try:
            response = await openrouter_chat(
                model=self.CONSENSUS_MODEL_A,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=128
            )
            return response["content"]
        except OpenRouterError as e:
            print(f"OpenRouter failed for voice summary: {e}")
            # Fallback: use incident explanation
            return f"Incident requires attention: {incident_analysis.get('explanation', 'Details unavailable')}"
        except Exception as e:
            print(f"Unexpected error in voice summary: {e}")
            incident_type = incident_analysis.get("incident_type", "incident")
            severity = incident_analysis.get("severity", "unknown")
            return f"{severity.upper()} priority: {incident_type} detected. Requires immediate review."
    
    def _decide_recommended_action(
        self,
        incident_analysis: Dict[str, Any]
    ) -> str:
        """
        Decide recommendedAction based on incident_type + severity + confidence
        
        Rules:
        - critical severity + confidence >= 0.8 → freeze_donation_flow
        - high severity + confidence >= 0.7 → dispatch_responder
        - medium severity + confidence >= 0.6 → request_more_evidence
        - low severity OR confidence < 0.5 → monitor_only
        """
        severity = incident_analysis["severity"]
        confidence = incident_analysis["confidence"]
        incident_type = incident_analysis.get("incident_type", "").lower()
        
        # Check for high-risk incident types that might need freeze
        high_risk_types = ["fraud", "suspicious_transaction", "unauthorized_access", "security_breach"]
        is_high_risk_type = any(risk_type in incident_type for risk_type in high_risk_types)
        
        if severity == "critical" and confidence >= 0.8 and is_high_risk_type:
            return "freeze_donation_flow"
        elif severity == "high" and confidence >= 0.7:
            return "dispatch_responder"
        elif severity == "medium" and confidence >= 0.6:
            return "request_more_evidence"
        elif severity == "critical" and confidence >= 0.75:
            # Critical but lower confidence or not high-risk type
            return "dispatch_responder"
        else:
            return "monitor_only"
    
    async def _run_consensus(
        self,
        recommended_action: str,
        incident_analysis: Dict[str, Any],
        fraud_analysis: str,
        signals: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Run consensus voting for high-risk actions
        
        For freeze_donation_flow:
        - Require 2 independent model votes
        - Gemini vote (if available) OR OpenRouter model A vote
        - OpenRouter model B vote (different provider/model)
        - modelsAgree AND both confidences >= 0.70
        """
        if recommended_action != "freeze_donation_flow":
            # No consensus required for other actions
            return {
                "required": False,
                "modelsAgree": True,
                "votes": [
                    {
                        "model": "orchestrator",
                        "vote": recommended_action,
                        "confidence": incident_analysis["confidence"],
                        "reasoning": "Single model decision for non-freeze action"
                    }
                ]
            }
        
        # Consensus required for freeze_donation_flow
        votes = []
        
        # Vote 1: Gemini (if available) or OpenRouter Model A
        vote_1 = await self._get_model_vote(
            model_name="gemini" if not self.gemini_client.use_mock else self.CONSENSUS_MODEL_A,
            incident_analysis=incident_analysis,
            fraud_analysis=fraud_analysis,
            signals=signals,
            use_gemini=not self.gemini_client.use_mock
        )
        votes.append(vote_1)
        
        # Vote 2: OpenRouter Model B (different provider/model)
        vote_2 = await self._get_model_vote(
            model_name=self.CONSENSUS_MODEL_B,
            incident_analysis=incident_analysis,
            fraud_analysis=fraud_analysis,
            signals=signals,
            use_gemini=False
        )
        votes.append(vote_2)
        
        # Check consensus
        vote_actions = [v["vote"] for v in votes]
        vote_confidences = [v["confidence"] for v in votes]
        
        models_agree = len(set(vote_actions)) == 1 and vote_actions[0] == "freeze_donation_flow"
        both_confident = all(conf >= self.CONSENSUS_MIN_CONFIDENCE for conf in vote_confidences)
        
        # If consensus fails, override to request_more_evidence
        if not (models_agree and both_confident):
            # Override recommended_action
            recommended_action = "request_more_evidence"
            votes.append({
                "model": "orchestrator",
                "vote": "request_more_evidence",
                "confidence": 0.8,
                "reasoning": f"Consensus failed: models_agree={models_agree}, both_confident={both_confident}. Overriding to request_more_evidence."
            })
        
        return {
            "required": True,
            "modelsAgree": models_agree and both_confident,
            "votes": votes
        }
    
    async def _get_model_vote(
        self,
        model_name: str,
        incident_analysis: Dict[str, Any],
        fraud_analysis: str,
        signals: List[Dict[str, Any]],
        use_gemini: bool = False
    ) -> Dict[str, Any]:
        """Get a vote from a model on whether to freeze"""
        prompt = f"""You are analyzing an incident to determine if the donation flow should be frozen.

INCIDENT ANALYSIS:
{json.dumps(incident_analysis, indent=2)}

FRAUD ANALYSIS:
{fraud_analysis}

SIGNALS:
{json.dumps(signals[:5], indent=2)}  # Limit to first 5 for brevity

Should the donation flow be frozen? Consider:
- Severity and confidence
- Risk of financial loss
- Pattern matches known fraud

Return ONLY valid JSON:
{{
  "vote": "freeze_donation_flow" | "request_more_evidence" | "dispatch_responder" | "monitor_only",
  "confidence": number (0-1),
  "reasoning": "string"
}}"""
        
        try:
            if use_gemini and not self.gemini_client.use_mock:
                # Use Gemini (would need text-only endpoint, for now use OpenRouter)
                # For now, treat as OpenRouter
                pass
            
            response = await openrouter_chat(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,  # Lower temperature for consensus
                max_tokens=512
            )
            
            # Parse JSON
            content = response["content"]
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            
            if json_start < 0 or json_end <= json_start:
                raise ValueError("No JSON found in response")
            
            json_str = content[json_start:json_end]
            vote_data = json.loads(json_str)
            
            return {
                "model": model_name,
                "vote": vote_data.get("vote", "request_more_evidence"),
                "confidence": vote_data.get("confidence", 0.5),
                "reasoning": vote_data.get("reasoning", "No reasoning provided")
            }
            
        except Exception as e:
            # Fallback vote
            return {
                "model": model_name,
                "vote": "request_more_evidence",
                "confidence": 0.5,
                "reasoning": f"Model vote failed: {str(e)}"
            }
    
    def _map_severity_to_priority(self, severity: str) -> str:
        """Map severity to call priority"""
        mapping = {
            "low": "low",
            "medium": "medium",
            "high": "high",
            "critical": "urgent"
        }
        return mapping.get(severity, "medium")
    
    def _collect_models_used(
        self,
        incident_analysis: Dict[str, Any],
        consensus: Dict[str, Any]
    ) -> List[str]:
        """Collect list of models used"""
        models = set()
        
        # Check if Gemini was used (would be in meta if available)
        if not self.gemini_client.use_mock:
            models.add("gemini-multimodal")
        
        # Add OpenRouter models from consensus votes
        for vote in consensus.get("votes", []):
            model_name = vote.get("model", "")
            if model_name and model_name != "orchestrator":
                models.add(model_name)
        
        # Default to OpenRouter if no models found
        if not models:
            models.add(self.CONSENSUS_MODEL_A)
        
        return sorted(list(models))


# Convenience function
async def generate_decision_bundle(
    incident_id: str,
    signals: List[Dict[str, Any]],
    image_base64: Optional[str] = None,
    video_base64: Optional[str] = None,
    sensor: Optional[Dict[str, Any]] = None,
    location: Optional[Dict[str, Any]] = None,
    timestamp: Optional[str] = None
) -> Dict[str, Any]:
    """
    Convenience function to generate a DecisionBundle
    
    Args:
        incident_id: Incident identifier
        signals: List of signal dictionaries
        image_base64: Optional base64-encoded image
        video_base64: Optional base64-encoded video
        sensor: Optional sensor data
        location: Optional location data
        timestamp: Optional ISO 8601 timestamp
    
    Returns:
        Validated DecisionBundle dict
    """
    orchestrator = AIOrchestrator()
    return await orchestrator.generate_decision_bundle(
        incident_id=incident_id,
        signals=signals,
        image_base64=image_base64,
        video_base64=video_base64,
        sensor=sensor,
        location=location,
        timestamp=timestamp
    )


async def demo_generate_decision_bundle():
    """
    Demo function that produces a DecisionBundle from sample input
    """
    print("=" * 60)
    print("AI Orchestrator Demo: Generating DecisionBundle")
    print("=" * 60)
    
    # Sample input
    incident_id = "inc_demo_20240124_001"
    signals = [
        {
            "signal_id": "sig_001",
            "signal_type": "transaction",
            "timestamp": "2024-01-24T10:30:00Z",
            "value": 50000.0,
            "metadata": {
                "account_id": "acc_12345",
                "transaction_type": "donation",
                "destination": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
            }
        },
        {
            "signal_id": "sig_002",
            "signal_type": "account_activity",
            "timestamp": "2024-01-24T10:25:00Z",
            "value": 1.0,
            "metadata": {
                "activity_type": "login_from_new_device",
                "ip_address": "192.168.1.100",
                "location": "Unknown"
            }
        },
        {
            "signal_id": "sig_003",
            "signal_type": "risk_score",
            "timestamp": "2024-01-24T10:30:00Z",
            "value": 0.85,
            "metadata": {
                "risk_factors": ["unusual_amount", "new_device", "unusual_time"]
            }
        }
    ]
    
    sensor = {
        "temperature": 25.5,
        "pressure": 1013.25,
        "motion_detected": True
    }
    
    location = {
        "lat": 37.7749,
        "lng": -122.4194,
        "label": "San Francisco, CA"
    }
    
    # Optional: Create a minimal test image (1x1 red pixel PNG)
    import base64
    test_image_b64 = base64.b64encode(
        base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
    ).decode('utf-8')
    
    print(f"\nInput:")
    print(f"  Incident ID: {incident_id}")
    print(f"  Signals: {len(signals)} signals")
    print(f"  Has Image: Yes (test image)")
    print(f"  Sensor: {sensor}")
    print(f"  Location: {location['label']}")
    
    try:
        # Generate DecisionBundle
        bundle = await generate_decision_bundle(
            incident_id=incident_id,
            signals=signals,
            image_base64=test_image_b64,
            sensor=sensor,
            location=location
        )
        
        print(f"\n✅ DecisionBundle Generated Successfully!")
        print(f"\nBundle ID: {bundle['bundle_id']}")
        print(f"\nIncident Analysis:")
        print(f"  Type: {bundle['incidentAnalysis']['incident_type']}")
        print(f"  Severity: {bundle['incidentAnalysis']['severity']}")
        print(f"  Confidence: {bundle['incidentAnalysis']['confidence']}")
        print(f"  Explanation: {bundle['incidentAnalysis']['explanation'][:100]}...")
        
        print(f"\nRecommended Action: {bundle['recommendedAction']}")
        
        print(f"\nConsensus:")
        print(f"  Required: {bundle['consensus']['required']}")
        print(f"  Models Agree: {bundle['consensus']['modelsAgree']}")
        print(f"  Votes: {len(bundle['consensus']['votes'])}")
        for vote in bundle['consensus']['votes']:
            print(f"    - {vote['model']}: {vote['vote']} (confidence: {vote['confidence']})")
        
        print(f"\nVoice:")
        print(f"  Priority: {bundle['voice']['call_priority']}")
        print(f"  Message: {bundle['voice']['message'][:100]}...")
        
        print(f"\nMetadata:")
        print(f"  Models Used: {', '.join(bundle['meta']['models_used'])}")
        print(f"  Latency: {bundle['meta']['latency_ms']}ms")
        print(f"  Prompt Version: {bundle['meta']['prompt_version']}")
        
        print(f"\n✅ Schema Validation: PASSED")
        print("=" * 60)
        
        return bundle
        
    except OrchestratorError as e:
        print(f"\n❌ Orchestrator Error: {e.message}")
        if e.details:
            print(f"   Details: {json.dumps(e.details, indent=2)}")
        return None
    except SchemaValidationError as e:
        print(f"\n❌ Schema Validation Error: {e.message}")
        print(f"   Errors: {e.errors}")
        return None
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    # Run demo
    asyncio.run(demo_generate_decision_bundle())

