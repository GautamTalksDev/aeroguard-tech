"""
Critique Agent - Second pass analysis to identify risks, alternatives, and evidence gaps
"""
import os
import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
from services.gemini_service import GeminiService

class CritiqueAgent:
    def __init__(self):
        self.gemini_service = GeminiService()
        self.use_mock = os.getenv("USE_MOCK_GEMINI", "true").lower() == "true" or self.gemini_service.use_mock
    
    async def critique_triage_result(
        self,
        triage_result: Dict[str, Any],
        top_signals: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Critique the triage result and identify:
        - What could be wrong
        - Alternative hypotheses
        - Evidence to reduce uncertainty
        """
        if self.use_mock:
            return self._mock_critique(triage_result, top_signals)
        
        try:
            prompt = self._build_critique_prompt(triage_result, top_signals)
            
            if self.gemini_service.model:
                response = await asyncio.to_thread(
                    self.gemini_service.model.generate_content,
                    prompt,
                    generation_config={
                        "temperature": 0.4,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 4096,
                    }
                )
                
                critique = self._parse_critique_response(response)
                return critique
            else:
                return self._mock_critique(triage_result, top_signals)
        except Exception as e:
            print(f"Critique agent error, using mock: {e}")
            return self._mock_critique(triage_result, top_signals)
    
    def _build_critique_prompt(
        self,
        triage_result: Dict[str, Any],
        top_signals: List[Dict[str, Any]]
    ) -> str:
        """Build prompt for critique analysis"""
        hypotheses = triage_result.get("hypotheses", [])
        confidence = triage_result.get("confidence", 0.5)
        conflict_score = triage_result.get("conflict_score", 0.5)
        
        prompt = f"""You are a critique agent reviewing a triage analysis. Your role is to identify potential issues, alternatives, and evidence gaps.

INITIAL TRIAGE RESULT:
- Confidence: {confidence}
- Conflict Score: {conflict_score}
- Hypotheses: {len(hypotheses)} hypotheses identified

TOP HYPOTHESES:
{json.dumps(hypotheses[:3], indent=2)}

TOP SIGNALS:
{json.dumps(top_signals[:5], indent=2)}

YOUR TASK:
Critique this analysis and provide:

1. RISKS IF WRONG: What could be wrong with this analysis? What are the risks if the hypotheses are incorrect?
2. ALTERNATIVE HYPOTHESES: What alternative explanations might explain the signal patterns?
3. MISSING EVIDENCE: What specific evidence would reduce uncertainty and improve confidence?

OUTPUT FORMAT (JSON):
{{
  "risks_if_wrong": [
    {{
      "risk": "Description of potential risk",
      "severity": "low|medium|high|critical",
      "impact": "What happens if this risk materializes"
    }}
  ],
  "alternative_hypotheses": [
    {{
      "hypothesis": "Alternative explanation",
      "plausibility": 0.0-1.0,
      "reasoning": "Why this alternative is plausible",
      "supporting_signals": ["signal_id1", "signal_id2"]
    }}
  ],
  "missing_evidence": [
    {{
      "evidence_type": "historical|external|correlation|validation|context",
      "description": "Specific evidence needed",
      "impact_on_confidence": "low|medium|high",
      "how_to_obtain": "How to get this evidence"
    }}
  ]
}}

Return ONLY valid JSON matching this structure."""
        return prompt
    
    def _parse_critique_response(self, response: Any) -> Dict[str, Any]:
        """Parse critique response from Gemini"""
        response_text = response.text if hasattr(response, 'text') else str(response)
        
        # Extract JSON
        json_start = response_text.find("{")
        json_end = response_text.rfind("}") + 1
        
        if json_start >= 0 and json_end > json_start:
            json_str = response_text[json_start:json_end]
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                pass
        
        # Fallback to mock if parsing fails
        return {
            "risks_if_wrong": [],
            "alternative_hypotheses": [],
            "missing_evidence": []
        }
    
    def _mock_critique(
        self,
        triage_result: Dict[str, Any],
        top_signals: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Deterministic mock critique"""
        import hashlib
        
        # Deterministic based on triage result
        result_hash = hashlib.md5(
            json.dumps(triage_result, sort_keys=True).encode()
        ).hexdigest()
        hash_int = int(result_hash[:8], 16)
        
        confidence = triage_result.get("confidence", 0.5)
        conflict_score = triage_result.get("conflict_score", 0.5)
        
        # Generate risks
        risks = []
        if confidence < 0.7:
            risks.append({
                "risk": "Low confidence may indicate incomplete analysis or conflicting data",
                "severity": "high" if confidence < 0.5 else "medium",
                "impact": "Decisions based on low confidence may lead to incorrect prioritization"
            })
        
        if conflict_score > 0.5:
            risks.append({
                "risk": "High conflict score suggests competing signals may be misinterpreted",
                "severity": "high",
                "impact": "Conflicting signals could mask true underlying patterns"
            })
        
        # Generate alternative hypotheses
        alternatives = []
        if len(top_signals) > 1:
            alternatives.append({
                "hypothesis": "Alternative: Signals may be correlated rather than causal",
                "plausibility": 0.6,
                "reasoning": "Signal patterns suggest correlation that might not indicate causation",
                "supporting_signals": [s.get("signal_id", "") for s in top_signals[:2]]
            })
        
        if conflict_score > 0.3:
            alternatives.append({
                "hypothesis": "Alternative: Data quality issues causing apparent conflicts",
                "plausibility": 0.5,
                "reasoning": "High conflict score might indicate data quality problems rather than true signal conflicts",
                "supporting_signals": [s.get("signal_id", "") for s in top_signals[:1]]
            })
        
        # Generate missing evidence
        missing_evidence = []
        if confidence < 0.7:
            missing_evidence.append({
                "evidence_type": "historical",
                "description": "Historical patterns for similar signal combinations",
                "impact_on_confidence": "high",
                "how_to_obtain": "Query historical database for similar signal patterns"
            })
        
        if conflict_score > 0.4:
            missing_evidence.append({
                "evidence_type": "external",
                "description": "External validation from independent sources",
                "impact_on_confidence": "medium",
                "how_to_obtain": "Fetch external market data and news feeds"
            })
        
        missing_evidence.append({
            "evidence_type": "correlation",
            "description": "Correlation analysis between conflicting signals",
            "impact_on_confidence": "medium",
            "how_to_obtain": "Run correlation analysis on signal time series"
        })
        
        return {
            "risks_if_wrong": risks,
            "alternative_hypotheses": alternatives,
            "missing_evidence": missing_evidence
        }

