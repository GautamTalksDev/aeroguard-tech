"""
Explainability Service - Provides explanations for rankings, conflicts, and missing evidence
"""
from typing import Dict, List, Any, Optional
from datetime import datetime

class ExplainabilityService:
    def __init__(self):
        pass
    
    def explain_ranking(
        self,
        decisions: List[Dict[str, Any]],
        signals: List[Dict[str, Any]],
        analysis_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive explanation for decision rankings
        """
        ranked = analysis_result.get("ranked_decisions", [])
        competing = analysis_result.get("competing_signals", [])
        explanation = analysis_result.get("explanation", {})
        
        # Build detailed explanation
        detailed_explanation = {
            "summary": explanation.get("ranking_rationale", "Ranking based on signal analysis"),
            "ranking_details": [],
            "signal_analysis": {
                "total_signals": len(signals),
                "competing_count": len(competing),
                "signal_strength_distribution": self._analyze_signal_strength(signals)
            },
            "confidence_breakdown": explanation.get("confidence_breakdown", {}),
            "uncertainty_sources": self._identify_uncertainty_sources(ranked),
            "conflicts": {
                "key_conflicts": explanation.get("key_conflicts", []),
                "conflict_details": self._explain_conflicts(competing)
            },
            "evidence_gaps": {
                "missing_evidence": explanation.get("evidence_gaps", []),
                "impact_assessment": self._assess_evidence_impact(ranked)
            },
            "recommendations": self._generate_recommendations(ranked, competing, signals),
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Add per-decision explanations
        for decision in ranked:
            detailed_explanation["ranking_details"].append({
                "decision_id": decision.get("id"),
                "title": decision.get("title"),
                "priority_score": decision.get("priority_score"),
                "why_ranked_here": decision.get("reasoning", "No reasoning provided"),
                "confidence": decision.get("confidence"),
                "uncertainty": decision.get("uncertainty"),
                "uncertainty_reasons": decision.get("missing_evidence", []),
                "conflicting_signals": decision.get("conflicting_signals", []),
                "risk_factors": decision.get("risk_factors", [])
            })
        
        return detailed_explanation
    
    def _analyze_signal_strength(self, signals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze signal strength distribution"""
        if not signals:
            return {"average": 0, "min": 0, "max": 0, "distribution": "none"}
        
        values = [s.get("value", 0) for s in signals]
        return {
            "average": sum(values) / len(values),
            "min": min(values),
            "max": max(values),
            "distribution": "normal" if len(values) > 2 else "insufficient"
        }
    
    def _identify_uncertainty_sources(self, decisions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify sources of uncertainty"""
        sources = []
        for decision in decisions:
            uncertainty = decision.get("uncertainty", 0)
            if uncertainty > 0.5:
                sources.append({
                    "decision_id": decision.get("id"),
                    "uncertainty_level": uncertainty,
                    "sources": decision.get("missing_evidence", []),
                    "impact": "high" if uncertainty > 0.7 else "medium"
                })
        return sources
    
    def _explain_conflicts(self, competing_signals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Explain signal conflicts in detail"""
        conflicts = []
        for signal in competing_signals:
            conflicts_with = signal.get("conflicts_with", [])
            if conflicts_with:
                conflicts.append({
                    "signal_id": signal.get("signal_id"),
                    "signal_type": signal.get("signal_type"),
                    "direction": signal.get("direction"),
                    "conflicts_with": conflicts_with,
                    "reason": f"Signal {signal.get('signal_id')} ({signal.get('direction')}) conflicts with {', '.join(conflicts_with)}",
                    "resolution_suggestion": "Gather additional context to resolve conflict"
                })
        return conflicts
    
    def _assess_evidence_impact(self, decisions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess impact of missing evidence"""
        high_impact = []
        medium_impact = []
        
        for decision in decisions:
            missing = decision.get("missing_evidence", [])
            uncertainty = decision.get("uncertainty", 0)
            
            if uncertainty > 0.7 and missing:
                high_impact.append({
                    "decision_id": decision.get("id"),
                    "missing_evidence": missing,
                    "current_uncertainty": uncertainty,
                    "estimated_improvement": "Could reduce uncertainty by 20-30%"
                })
            elif uncertainty > 0.5 and missing:
                medium_impact.append({
                    "decision_id": decision.get("id"),
                    "missing_evidence": missing,
                    "current_uncertainty": uncertainty
                })
        
        return {
            "high_impact": high_impact,
            "medium_impact": medium_impact,
            "total_gaps": sum(len(d.get("missing_evidence", [])) for d in decisions)
        }
    
    def _generate_recommendations(
        self,
        decisions: List[Dict[str, Any]],
        competing_signals: List[Dict[str, Any]],
        signals: List[Dict[str, Any]]
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Check for high uncertainty
        high_uncertainty = [d for d in decisions if d.get("uncertainty", 0) > 0.7]
        if high_uncertainty:
            recommendations.append(
                f"Gather additional evidence for {len(high_uncertainty)} high-uncertainty decisions"
            )
        
        # Check for conflicts
        if competing_signals:
            recommendations.append(
                f"Resolve {len(competing_signals)} competing signal conflicts to improve confidence"
            )
        
        # Check for missing evidence
        total_missing = sum(len(d.get("missing_evidence", [])) for d in decisions)
        if total_missing > 0:
            recommendations.append(
                f"Address {total_missing} evidence gaps to enhance decision quality"
            )
        
        # Signal quality
        if len(signals) < 3:
            recommendations.append("Collect more signals to improve analysis reliability")
        
        if not recommendations:
            recommendations.append("Analysis quality is good. Monitor for new signals.")
        
        return recommendations
    
    def explain_whatif_scenario(
        self,
        base_result: Dict[str, Any],
        scenario_result: Dict[str, Any],
        scenario_changes: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Explain what-if scenario changes"""
        base_ranked = base_result.get("ranked_decisions", [])
        scenario_ranked = scenario_result.get("ranked_decisions", [])
        
        # Find ranking changes
        ranking_changes = []
        for i, base_decision in enumerate(base_ranked):
            base_id = base_decision.get("id")
            scenario_decision = next(
                (d for d in scenario_ranked if d.get("id") == base_id),
                None
            )
            
            if scenario_decision:
                scenario_index = scenario_ranked.index(scenario_decision)
                if i != scenario_index:
                    ranking_changes.append({
                        "decision_id": base_id,
                        "old_rank": i + 1,
                        "new_rank": scenario_index + 1,
                        "rank_change": scenario_index - i,
                        "old_priority": base_decision.get("priority_score"),
                        "new_priority": scenario_decision.get("priority_score"),
                        "priority_change": scenario_decision.get("priority_score") - base_decision.get("priority_score"),
                        "reason": f"Priority changed from {base_decision.get('priority_score')} to {scenario_decision.get('priority_score')} due to scenario changes"
                    })
        
        return {
            "scenario_description": scenario_changes.get("description", "What-if scenario"),
            "changes_applied": scenario_changes,
            "ranking_changes": ranking_changes,
            "impact_summary": {
                "decisions_affected": len(ranking_changes),
                "average_priority_change": sum(
                    abs(c.get("priority_change", 0)) for c in ranking_changes
                ) / max(len(ranking_changes), 1),
                "most_impacted": max(ranking_changes, key=lambda x: abs(x.get("priority_change", 0))) if ranking_changes else None
            },
            "recommendations": self._whatif_recommendations(ranking_changes, scenario_changes)
        }
    
    def _whatif_recommendations(
        self,
        ranking_changes: List[Dict[str, Any]],
        scenario_changes: Dict[str, Any]
    ) -> List[str]:
        """Generate recommendations based on what-if results"""
        recommendations = []
        
        significant_changes = [c for c in ranking_changes if abs(c.get("rank_change", 0)) > 2]
        if significant_changes:
            recommendations.append(
                f"{len(significant_changes)} decisions have significant rank changes - review priorities"
            )
        
        priority_increases = [c for c in ranking_changes if c.get("priority_change", 0) > 10]
        if priority_increases:
            recommendations.append(
                f"{len(priority_increases)} decisions increased in priority - consider immediate action"
            )
        
        return recommendations

