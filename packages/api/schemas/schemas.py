"""
Strict JSON Schemas for AeroGuard API
All schemas include validation and examples
"""
from typing import Dict, Any, List
import json

# ============================================================================
# 1. SignalIngest - Time-series event
# ============================================================================

SIGNAL_INGEST_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "title": "SignalIngest",
    "description": "Time-series event signal for ingestion",
    "required": ["signal_id", "signal_type", "timestamp", "value", "source"],
    "properties": {
        "signal_id": {
            "type": "string",
            "pattern": "^[a-zA-Z0-9_-]+$",
            "minLength": 1,
            "maxLength": 100,
            "description": "Unique identifier for the signal"
        },
        "signal_type": {
            "type": "string",
            "enum": ["market", "technical", "sentiment", "regulatory", "operational", "security", "financial", "custom"],
            "description": "Category of the signal"
        },
        "timestamp": {
            "type": "string",
            "format": "date-time",
            "description": "ISO 8601 timestamp of the event"
        },
        "value": {
            "type": "number",
            "minimum": -1.0,
            "maximum": 1.0,
            "description": "Normalized signal value (-1 to 1)"
        },
        "source": {
            "type": "string",
            "minLength": 1,
            "maxLength": 200,
            "description": "Source system or origin of the signal"
        },
        "metadata": {
            "type": "object",
            "description": "Additional context and metadata",
            "properties": {
                "confidence": {
                    "type": "number",
                    "minimum": 0.0,
                    "maximum": 1.0,
                    "description": "Source confidence level"
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Categorization tags"
                },
                "raw_data": {
                    "type": "object",
                    "description": "Original unprocessed data"
                }
            },
            "additionalProperties": True
        },
        "correlation_ids": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Related signal or incident IDs"
        }
    },
    "additionalProperties": False
}

SIGNAL_INGEST_EXAMPLE = {
    "signal_id": "sig_market_20240124_001",
    "signal_type": "market",
    "timestamp": "2024-01-24T10:30:00Z",
    "value": 0.75,
    "source": "market_data_feed_v2",
    "metadata": {
        "confidence": 0.9,
        "tags": ["high-priority", "market-volatility"],
        "raw_data": {
            "price_change": 5.2,
            "volume": 1000000
        }
    },
    "correlation_ids": ["inc_20240124_001", "sig_technical_20240124_002"]
}

# ============================================================================
# 2. TriageRequest - Bundle of competing signals
# ============================================================================

TRIAGE_REQUEST_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "title": "TriageRequest",
    "description": "Bundle of competing signals for triage analysis",
    "required": ["request_id", "signals", "context"],
    "properties": {
        "request_id": {
            "type": "string",
            "pattern": "^[a-zA-Z0-9_-]+$",
            "minLength": 1,
            "maxLength": 100,
            "description": "Unique identifier for the triage request"
        },
        "signals": {
            "type": "array",
            "minItems": 1,
            "maxItems": 100,
            "items": {
                "type": "object",
                "required": ["signal_id", "signal_type", "timestamp", "value"],
                "properties": {
                    "signal_id": {"type": "string"},
                    "signal_type": {
                        "type": "string",
                        "enum": ["market", "technical", "sentiment", "regulatory", "operational", "security", "financial", "custom"]
                    },
                    "timestamp": {"type": "string", "format": "date-time"},
                    "value": {
                        "type": "number",
                        "minimum": -1.0,
                        "maximum": 1.0
                    },
                    "source": {"type": "string"},
                    "metadata": {"type": "object"}
                },
                "additionalProperties": False
            },
            "description": "Array of competing signals to analyze"
        },
        "context": {
            "type": "object",
            "required": ["timeframe", "domain"],
            "properties": {
                "timeframe": {
                    "type": "string",
                    "enum": ["realtime", "intraday", "daily", "weekly", "monthly"],
                    "description": "Time horizon for analysis"
                },
                "domain": {
                    "type": "string",
                    "enum": ["trading", "risk", "compliance", "operations", "security", "general"],
                    "description": "Business domain context"
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "critical"],
                    "default": "medium"
                },
                "user_id": {
                    "type": "string",
                    "description": "Requesting user identifier"
                },
                "session_id": {
                    "type": "string",
                    "description": "Session identifier for tracking"
                }
            },
            "additionalProperties": False
        },
        "evidence_image_base64": {
            "type": "string",
            "description": "Optional base64-encoded image evidence (JPEG/PNG). Include data URI prefix if present.",
            "pattern": "^(data:image/(jpeg|jpg|png);base64,)?[A-Za-z0-9+/=]+$"
        },
        "options": {
            "type": "object",
            "properties": {
                "include_counterfactuals": {
                    "type": "boolean",
                    "default": True
                },
                "max_hypotheses": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 10,
                    "default": 5
                },
                "evidence_threshold": {
                    "type": "number",
                    "minimum": 0.0,
                    "maximum": 1.0,
                    "default": 0.7
                }
            },
            "additionalProperties": False
        }
    },
    "additionalProperties": False
}

TRIAGE_REQUEST_EXAMPLE = {
    "request_id": "triage_20240124_001",
    "signals": [
        {
            "signal_id": "sig_market_001",
            "signal_type": "market",
            "timestamp": "2024-01-24T10:30:00Z",
            "value": 0.8,
            "source": "market_feed",
            "metadata": {}
        },
        {
            "signal_id": "sig_technical_002",
            "signal_type": "technical",
            "timestamp": "2024-01-24T10:29:00Z",
            "value": -0.3,
            "source": "technical_analysis",
            "metadata": {}
        },
        {
            "signal_id": "sig_sentiment_003",
            "signal_type": "sentiment",
            "timestamp": "2024-01-24T10:28:00Z",
            "value": 0.6,
            "source": "sentiment_engine",
            "metadata": {}
        }
    ],
    "context": {
        "timeframe": "intraday",
        "domain": "trading",
        "priority": "high",
        "user_id": "analyst_001",
        "session_id": "session_20240124_001"
    },
    "options": {
        "include_counterfactuals": True,
        "max_hypotheses": 5,
        "evidence_threshold": 0.7
    }
}

# ============================================================================
# 3. TriageResponse - Must include all required fields
# ============================================================================

TRIAGE_RESPONSE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "title": "TriageResponse",
    "description": "Triage analysis response with confidence, conflicts, evidence, hypotheses, and counterfactuals",
    "required": [
        "request_id",
        "confidence",
        "conflict_score",
        "missing_evidence",
        "hypotheses",
        "counterfactuals",
        "timestamp",
        "analysis_metadata"
    ],
    "properties": {
        "request_id": {
            "type": "string",
            "pattern": "^[a-zA-Z0-9_-]+$",
            "description": "Original triage request ID"
        },
        "confidence": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 1.0,
            "description": "Overall confidence in the triage analysis (0-1)"
        },
        "conflict_score": {
            "type": "number",
            "minimum": 0.0,
            "maximum": 1.0,
            "description": "Level of conflict between signals (0=no conflict, 1=high conflict)"
        },
        "missing_evidence": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["evidence_type", "description", "impact"],
                "properties": {
                    "evidence_type": {
                        "type": "string",
                        "enum": ["historical", "external", "correlation", "validation", "context"],
                        "description": "Type of missing evidence"
                    },
                    "description": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 500,
                        "description": "Description of what evidence is missing"
                    },
                    "impact": {
                        "type": "string",
                        "enum": ["low", "medium", "high", "critical"],
                        "description": "Impact of missing evidence on confidence"
                    },
                    "impact_on_confidence": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Impact on confidence if this evidence is obtained"
                    },
                    "how_to_obtain": {
                        "type": "string",
                        "maxLength": 500,
                        "description": "How to obtain this evidence"
                    },
                    "suggested_sources": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Suggested sources to obtain this evidence"
                    }
                },
                "additionalProperties": False
            },
            "description": "List of missing evidence that would improve analysis"
        },
        "hypotheses": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["hypothesis_id", "description", "probability", "supporting_signals", "confidence"],
                "properties": {
                    "hypothesis_id": {
                        "type": "string",
                        "pattern": "^hyp_[a-zA-Z0-9_-]+$"
                    },
                    "description": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 1000,
                        "description": "Clear description of the hypothesis"
                    },
                    "probability": {
                        "type": "number",
                        "minimum": 0.0,
                        "maximum": 1.0,
                        "description": "Estimated probability of this hypothesis being true"
                    },
                    "confidence": {
                        "type": "number",
                        "minimum": 0.0,
                        "maximum": 1.0,
                        "description": "Confidence in this specific hypothesis"
                    },
                    "supporting_signals": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Signal IDs that support this hypothesis"
                    },
                    "contradicting_signals": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Signal IDs that contradict this hypothesis"
                    },
                    "reasoning": {
                        "type": "string",
                        "maxLength": 2000,
                        "description": "Explanation of why this hypothesis is plausible"
                    }
                },
                "additionalProperties": False
            },
            "description": "Ranked list of hypotheses explaining the signal patterns"
        },
        "counterfactuals": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["counterfactual_id", "description", "scenario", "impact"],
                "properties": {
                    "counterfactual_id": {
                        "type": "string",
                        "pattern": "^cf_[a-zA-Z0-9_-]+$"
                    },
                    "description": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 1000,
                        "description": "Description of the counterfactual scenario"
                    },
                    "scenario": {
                        "type": "string",
                        "enum": ["signal_change", "missing_signal", "timing_change", "context_change"],
                        "description": "Type of counterfactual scenario"
                    },
                    "impact": {
                        "type": "object",
                        "required": ["confidence_change", "hypothesis_change"],
                        "properties": {
                            "confidence_change": {
                                "type": "number",
                                "description": "Change in overall confidence if this scenario occurred"
                            },
                            "hypothesis_change": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "hypothesis_id": {"type": "string"},
                                        "probability_delta": {"type": "number"}
                                    }
                                }
                            }
                        },
                        "additionalProperties": False
                    },
                    "conditions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Conditions that would make this counterfactual true"
                    }
                },
                "additionalProperties": False
            },
            "description": "Counterfactual scenarios and their impacts"
        },
        "timestamp": {
            "type": "string",
            "format": "date-time",
            "description": "When the analysis was performed"
        },
        "analysis_metadata": {
            "type": "object",
            "required": ["model_version", "processing_time_ms"],
            "properties": {
                "model_version": {
                    "type": "string",
                    "description": "Version of the analysis model used"
                },
                "processing_time_ms": {
                    "type": "number",
                    "minimum": 0,
                    "description": "Time taken to process the request in milliseconds"
                },
                "signals_analyzed": {
                    "type": "integer",
                    "minimum": 0
                },
                "warnings": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "function_calls": {
                    "type": "array",
                    "items": {"type": "object"},
                    "description": "Function calls made during analysis"
                }
            },
            "additionalProperties": False
        },
        "risks_if_wrong": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["risk", "severity", "impact"],
                "properties": {
                    "risk": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 500,
                        "description": "Description of potential risk"
                    },
                    "severity": {
                        "type": "string",
                        "enum": ["low", "medium", "high", "critical"],
                        "description": "Severity of the risk"
                    },
                    "impact": {
                        "type": "string",
                        "maxLength": 1000,
                        "description": "What happens if this risk materializes"
                    }
                },
                "additionalProperties": False
            },
            "description": "Risks if the analysis is wrong"
        },
        "alternative_hypotheses": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["hypothesis", "plausibility", "reasoning"],
                "properties": {
                    "hypothesis": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 500,
                        "description": "Alternative hypothesis explanation"
                    },
                    "plausibility": {
                        "type": "number",
                        "minimum": 0.0,
                        "maximum": 1.0,
                        "description": "Plausibility of this alternative (0-1)"
                    },
                    "reasoning": {
                        "type": "string",
                        "maxLength": 1000,
                        "description": "Why this alternative is plausible"
                    },
                    "supporting_signals": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Signal IDs that support this alternative"
                    }
                },
                "additionalProperties": False
            },
            "description": "Alternative hypotheses that could explain the signals"
        }
    },
    "additionalProperties": False
}

TRIAGE_RESPONSE_EXAMPLE = {
    "request_id": "triage_20240124_001",
    "confidence": 0.72,
    "conflict_score": 0.45,
    "missing_evidence": [
        {
            "evidence_type": "historical",
            "description": "Historical price patterns for similar market conditions",
            "impact": "high",
            "suggested_sources": ["historical_db", "market_archive"]
        },
        {
            "evidence_type": "external",
            "description": "External market news and events",
            "impact": "medium",
            "suggested_sources": ["news_api", "regulatory_feed"]
        }
    ],
    "hypotheses": [
        {
            "hypothesis_id": "hyp_market_volatility",
            "description": "Market experiencing increased volatility due to technical indicators diverging from sentiment",
            "probability": 0.65,
            "confidence": 0.75,
            "supporting_signals": ["sig_market_001", "sig_sentiment_003"],
            "contradicting_signals": ["sig_technical_002"],
            "reasoning": "Strong market and sentiment signals suggest upward movement, but technical analysis indicates potential reversal"
        },
        {
            "hypothesis_id": "hyp_data_quality",
            "description": "Data quality issues causing conflicting signals",
            "probability": 0.25,
            "confidence": 0.60,
            "supporting_signals": [],
            "contradicting_signals": ["sig_technical_002"],
            "reasoning": "Technical signal appears anomalous compared to other signals"
        }
    ],
    "counterfactuals": [
        {
            "counterfactual_id": "cf_technical_reversal",
            "description": "If technical signal showed positive value instead of negative",
            "scenario": "signal_change",
            "impact": {
                "confidence_change": 0.15,
                "hypothesis_change": [
                    {
                        "hypothesis_id": "hyp_market_volatility",
                        "probability_delta": 0.20
                    }
                ]
            },
            "conditions": ["Technical indicator recalculation", "Data source correction"]
        }
    ],
    "timestamp": "2024-01-24T10:31:00Z",
    "analysis_metadata": {
        "model_version": "v2.1.0",
        "processing_time_ms": 245,
        "signals_analyzed": 3,
        "warnings": []
    }
}

# ============================================================================
# 4. GeminiFunctionCalls - Specific function declarations
# ============================================================================

GEMINI_FUNCTION_CALLS_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "title": "GeminiFunctionCalls",
    "description": "Function call requests from Gemini AI",
    "required": ["function_name", "parameters"],
    "properties": {
        "function_name": {
            "type": "string",
            "enum": ["request_more_evidence", "freeze_flow", "link_incidents", "escalate_to_human"],
            "description": "Name of the function to call"
        },
        "parameters": {
            "type": "object",
            "description": "Function-specific parameters",
            "oneOf": [
                {
                    "title": "request_more_evidence",
                    "properties": {
                        "evidence_types": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "enum": ["historical", "external", "correlation", "validation", "context"]
                            },
                            "minItems": 1
                        },
                        "priority": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "critical"]
                        },
                        "reason": {
                            "type": "string",
                            "maxLength": 500
                        }
                    },
                    "required": ["evidence_types", "priority", "reason"],
                    "additionalProperties": False
                },
                {
                    "title": "freeze_flow",
                    "properties": {
                        "duration_seconds": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 3600
                        },
                        "reason": {
                            "type": "string",
                            "maxLength": 500
                        },
                        "affected_signals": {
                            "type": "array",
                            "items": {"type": "string"}
                        }
                    },
                    "required": ["duration_seconds", "reason"],
                    "additionalProperties": False
                },
                {
                    "title": "link_incidents",
                    "properties": {
                        "incident_ids": {
                            "type": "array",
                            "items": {"type": "string"},
                            "minItems": 2
                        },
                        "link_type": {
                            "type": "string",
                            "enum": ["causal", "temporal", "correlation", "pattern"]
                        },
                        "confidence": {
                            "type": "number",
                            "minimum": 0.0,
                            "maximum": 1.0
                        },
                        "reasoning": {
                            "type": "string",
                            "maxLength": 1000
                        }
                    },
                    "required": ["incident_ids", "link_type", "confidence", "reasoning"],
                    "additionalProperties": False
                },
                {
                    "title": "escalate_to_human",
                    "properties": {
                        "severity": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "critical"]
                        },
                        "reason": {
                            "type": "string",
                            "maxLength": 1000
                        },
                        "recommended_actions": {
                            "type": "array",
                            "items": {"type": "string"}
                        },
                        "context_summary": {
                            "type": "string",
                            "maxLength": 2000
                        }
                    },
                    "required": ["severity", "reason", "context_summary"],
                    "additionalProperties": False
                }
            ]
        },
        "call_id": {
            "type": "string",
            "pattern": "^call_[a-zA-Z0-9_-]+$",
            "description": "Unique identifier for this function call"
        },
        "timestamp": {
            "type": "string",
            "format": "date-time"
        }
    },
    "additionalProperties": False
}

GEMINI_FUNCTION_CALLS_EXAMPLES = {
    "request_more_evidence": {
        "function_name": "request_more_evidence",
        "parameters": {
            "evidence_types": ["historical", "external"],
            "priority": "high",
            "reason": "Conflicting signals require additional context to resolve"
        },
        "call_id": "call_20240124_001",
        "timestamp": "2024-01-24T10:31:00Z"
    },
    "freeze_flow": {
        "function_name": "freeze_flow",
        "parameters": {
            "duration_seconds": 300,
            "reason": "High conflict score detected, pausing signal processing for review",
            "affected_signals": ["sig_market_001", "sig_technical_002"]
        },
        "call_id": "call_20240124_002",
        "timestamp": "2024-01-24T10:31:00Z"
    },
    "link_incidents": {
        "function_name": "link_incidents",
        "parameters": {
            "incident_ids": ["inc_20240124_001", "inc_20240124_002"],
            "link_type": "temporal",
            "confidence": 0.85,
            "reasoning": "Both incidents occurred within 5 minutes and share similar signal patterns"
        },
        "call_id": "call_20240124_003",
        "timestamp": "2024-01-24T10:31:00Z"
    },
    "escalate_to_human": {
        "function_name": "escalate_to_human",
        "parameters": {
            "severity": "critical",
            "reason": "Confidence below threshold (0.3) with high conflict score (0.8)",
            "recommended_actions": [
                "Review all conflicting signals",
                "Check external data sources",
                "Consider manual intervention"
            ],
            "context_summary": "Market signal strongly positive (0.8) but technical analysis strongly negative (-0.7), with sentiment neutral. Historical patterns suggest this combination is rare (<1% occurrence)."
        },
        "call_id": "call_20240124_004",
        "timestamp": "2024-01-24T10:31:00Z"
    }
}

# ============================================================================
# 5. AuditRecord - Must include Solana tx + badge requirement
# ============================================================================

AUDIT_RECORD_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "title": "AuditRecord",
    "description": "Audit record with Solana transaction and badge requirements",
    "required": [
        "audit_id",
        "timestamp",
        "action_type",
        "actor",
        "solana_transaction",
        "badge_requirement",
        "metadata"
    ],
    "properties": {
        "audit_id": {
            "type": "string",
            "pattern": "^audit_[a-zA-Z0-9_-]+$",
            "description": "Unique audit record identifier"
        },
        "timestamp": {
            "type": "string",
            "format": "date-time",
            "description": "When the action occurred"
        },
        "action_type": {
            "type": "string",
            "enum": [
                "signal_ingest",
                "triage_request",
                "triage_response",
                "function_call",
                "escalation",
                "badge_mint",
                "transfer_hook",
                "admin_action"
            ],
            "description": "Type of action being audited"
        },
        "actor": {
            "type": "object",
            "required": ["actor_id", "actor_type"],
            "properties": {
                "actor_id": {
                    "type": "string",
                    "minLength": 1
                },
                "actor_type": {
                    "type": "string",
                    "enum": ["user", "system", "ai", "external"]
                },
                "wallet_address": {
                    "type": "string",
                    "pattern": "^[1-9A-HJ-NP-Za-km-z]{32,44}$",
                    "description": "Solana wallet address if applicable"
                }
            },
            "additionalProperties": False
        },
        "solana_transaction": {
            "type": "object",
            "required": ["tx_signature", "status", "block_time"],
            "properties": {
                "tx_signature": {
                    "type": "string",
                    "pattern": "^[1-9A-HJ-NP-Za-km-z]{87,88}$",
                    "description": "Solana transaction signature"
                },
                "status": {
                    "type": "string",
                    "enum": ["pending", "confirmed", "finalized", "failed", "mock"],
                    "description": "Transaction status"
                },
                "block_time": {
                    "type": "integer",
                    "minimum": 0,
                    "description": "Unix timestamp of block confirmation"
                },
                "slot": {
                    "type": "integer",
                    "minimum": 0,
                    "description": "Solana slot number"
                },
                "fee": {
                    "type": "integer",
                    "minimum": 0,
                    "description": "Transaction fee in lamports"
                },
                "program_id": {
                    "type": "string",
                    "description": "Program ID if applicable"
                }
            },
            "additionalProperties": False
        },
        "badge_requirement": {
            "type": "object",
            "required": ["required", "badge_type", "criteria"],
            "properties": {
                "required": {
                    "type": "boolean",
                    "description": "Whether a badge is required for this action"
                },
                "badge_type": {
                    "type": "string",
                    "enum": ["decision_maker", "analyst", "escalator", "admin", "custom"],
                    "description": "Type of badge required"
                },
                "criteria": {
                    "type": "object",
                    "properties": {
                        "min_confidence": {
                            "type": "number",
                            "minimum": 0.0,
                            "maximum": 1.0
                        },
                        "min_experience_level": {
                            "type": "string",
                            "enum": ["junior", "mid", "senior", "expert"]
                        },
                        "required_permissions": {
                            "type": "array",
                            "items": {"type": "string"}
                        }
                    },
                    "additionalProperties": False
                },
                "badge_id": {
                    "type": "string",
                    "description": "Badge ID if badge was minted/verified"
                },
                "badge_verified": {
                    "type": "boolean",
                    "description": "Whether badge verification succeeded"
                },
                "verification_tx": {
                    "type": "string",
                    "description": "Transaction signature for badge verification"
                }
            },
            "additionalProperties": False
        },
        "metadata": {
            "type": "object",
            "required": ["request_id", "ip_address"],
            "properties": {
                "request_id": {
                    "type": "string",
                    "description": "Related request ID if applicable"
                },
                "ip_address": {
                    "type": "string",
                    "format": "ipv4",
                    "description": "IP address of the actor"
                },
                "user_agent": {
                    "type": "string",
                    "maxLength": 500
                },
                "session_id": {
                    "type": "string"
                },
                "additional_context": {
                    "type": "object",
                    "description": "Additional context for the audit"
                }
            },
            "additionalProperties": False
        },
        "compliance": {
            "type": "object",
            "properties": {
                "regulatory_requirements": {
                    "type": "array",
                    "items": {"type": "string"}
                },
                "data_retention_days": {
                    "type": "integer",
                    "minimum": 0
                },
                "encryption_required": {
                    "type": "boolean"
                }
            },
            "additionalProperties": False
        }
    },
    "additionalProperties": False
}

AUDIT_RECORD_EXAMPLE = {
    "audit_id": "audit_20240124_001",
    "timestamp": "2024-01-24T10:31:00Z",
    "action_type": "triage_response",
    "actor": {
        "actor_id": "analyst_001",
        "actor_type": "user",
        "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU"
    },
    "solana_transaction": {
        "tx_signature": "5VERv8NMvzbJMEkV8xnrLkEaWRt6p5SXZUTrjvT4T6wu7fGfNdkPKkapz8v6Nqdksnmbi11WiKSmg8qpB4bzfN2",
        "status": "confirmed",
        "block_time": 1706094660,
        "slot": 250000000,
        "fee": 5000,
        "program_id": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"
    },
    "badge_requirement": {
        "required": True,
        "badge_type": "analyst",
        "criteria": {
            "min_confidence": 0.7,
            "min_experience_level": "mid",
            "required_permissions": ["triage_access", "signal_view"]
        },
        "badge_id": "badge_analyst_20240124_001",
        "badge_verified": True,
        "verification_tx": "4VERv8NMvzbJMEkV8xnrLkEaWRt6p5SXZUTrjvT4T6wu7fGfNdkPKkapz8v6Nqdksnmbi11WiKSmg8qpB4bzfN3"
    },
    "metadata": {
        "request_id": "triage_20240124_001",
        "ip_address": "192.168.1.100",
        "user_agent": "Mozilla/5.0...",
        "session_id": "session_20240124_001",
        "additional_context": {
            "confidence": 0.72,
            "signals_analyzed": 3
        }
    },
    "compliance": {
        "regulatory_requirements": ["SOX", "GDPR"],
        "data_retention_days": 90,
        "encryption_required": True
    }
}

# ============================================================================
# 6. DecisionBundle - Complete decision bundle with system recommendation
# ============================================================================

DECISION_BUNDLE_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "title": "DecisionBundle",
    "description": "Complete decision bundle with system recommendation and action gates",
    "required": [
        "bundle_id",
        "incident_id",
        "timestamp",
        "system_recommendation",
        "decision_log",
        "action_gates",
        "evidence_requests"
    ],
    "properties": {
        "bundle_id": {
            "type": "string",
            "pattern": "^bundle_[a-zA-Z0-9_-]+$",
            "minLength": 1,
            "maxLength": 100,
            "description": "Unique identifier for the decision bundle"
        },
        "incident_id": {
            "type": "string",
            "minLength": 1,
            "description": "Associated incident ID"
        },
        "timestamp": {
            "type": "string",
            "format": "date-time",
            "description": "ISO 8601 timestamp"
        },
        "system_recommendation": {
            "type": "object",
            "required": ["action", "confidence", "reasoning", "priority"],
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["dispatch", "freeze", "request_evidence", "escalate", "monitor"],
                    "description": "Recommended action"
                },
                "confidence": {
                    "type": "number",
                    "minimum": 0,
                    "maximum": 1,
                    "description": "Confidence in recommendation (0-1)"
                },
                "reasoning": {
                    "type": "string",
                    "minLength": 1,
                    "description": "Explanation for the recommendation"
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "critical"],
                    "description": "Priority level"
                },
                "estimated_impact": {
                    "type": "string",
                    "description": "Estimated impact description"
                },
                "risk_factors": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of identified risk factors"
                }
            },
            "additionalProperties": False
        },
        "decision_log": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["log_id", "timestamp", "decision", "actor", "reasoning"],
                "properties": {
                    "log_id": {
                        "type": "string",
                        "minLength": 1
                    },
                    "timestamp": {
                        "type": "string",
                        "format": "date-time"
                    },
                    "decision": {
                        "type": "string",
                        "enum": ["dispatch", "freeze", "request_evidence", "escalate", "monitor", "override"]
                    },
                    "actor": {
                        "type": "object",
                        "required": ["actor_id", "actor_type"],
                        "properties": {
                            "actor_id": {"type": "string"},
                            "actor_type": {
                                "type": "string",
                                "enum": ["system", "analyst", "ai_orchestrator"]
                            },
                            "wallet_address": {"type": "string"}
                        },
                        "additionalProperties": False
                    },
                    "reasoning": {"type": "string"},
                    "confidence": {
                        "type": "number",
                        "minimum": 0,
                        "maximum": 1
                    },
                    "metadata": {
                        "type": "object",
                        "additionalProperties": True
                    }
                },
                "additionalProperties": False
            }
        },
        "action_gates": {
            "type": "object",
            "required": ["dispatch", "freeze", "request_evidence", "escalate"],
            "properties": {
                "dispatch": {
                    "type": "object",
                    "required": ["enabled", "badge_required"],
                    "properties": {
                        "enabled": {"type": "boolean"},
                        "badge_required": {"type": "boolean"},
                        "badge_type": {"type": "string"},
                        "conditions": {
                            "type": "array",
                            "items": {"type": "string"}
                        }
                    },
                    "additionalProperties": False
                },
                "freeze": {
                    "type": "object",
                    "required": ["enabled", "badge_required"],
                    "properties": {
                        "enabled": {"type": "boolean"},
                        "badge_required": {"type": "boolean"},
                        "badge_type": {"type": "string"},
                        "max_duration_seconds": {"type": "number", "minimum": 0}
                    },
                    "additionalProperties": False
                },
                "request_evidence": {
                    "type": "object",
                    "required": ["enabled"],
                    "properties": {
                        "enabled": {"type": "boolean"},
                        "max_requests": {"type": "number", "minimum": 0}
                    },
                    "additionalProperties": False
                },
                "escalate": {
                    "type": "object",
                    "required": ["enabled", "badge_required"],
                    "properties": {
                        "enabled": {"type": "boolean"},
                        "badge_required": {"type": "boolean"},
                        "badge_type": {"type": "string"},
                        "min_severity": {
                            "type": "string",
                            "enum": ["low", "medium", "high", "critical"]
                        }
                    },
                    "additionalProperties": False
                }
            },
            "additionalProperties": False
        },
        "evidence_requests": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["request_id", "evidence_type", "priority", "status"],
                "properties": {
                    "request_id": {"type": "string"},
                    "evidence_type": {"type": "string"},
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high", "critical"]
                    },
                    "status": {
                        "type": "string",
                        "enum": ["pending", "fulfilled", "expired"]
                    },
                    "requested_at": {"type": "string", "format": "date-time"},
                    "fulfilled_at": {"type": "string", "format": "date-time"},
                    "metadata": {"type": "object", "additionalProperties": True}
                },
                "additionalProperties": False
            }
        },
        "metadata": {
            "type": "object",
            "properties": {
                "ai_provider": {"type": "string"},
                "model_version": {"type": "string"},
                "processing_time_ms": {"type": "number", "minimum": 0},
                "cost_estimate": {"type": "number", "minimum": 0}
            },
            "additionalProperties": False
        }
    },
    "additionalProperties": False
}

# ============================================================================
# 7. DecisionBundleV2 - TypeScript-compatible structure with incidentAnalysis, consensus, voice
# ============================================================================

DECISION_BUNDLE_V2_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "title": "DecisionBundleV2",
    "description": "Decision bundle with incidentAnalysis, recommendedAction, consensus, voice, and meta",
    "required": [
        "bundle_id",
        "incident_id",
        "timestamp",
        "incidentAnalysis",
        "recommendedAction",
        "consensus",
        "voice",
        "meta"
    ],
    "properties": {
        "bundle_id": {
            "type": "string",
            "pattern": "^bundle_[a-zA-Z0-9_-]+$",
            "minLength": 1,
            "maxLength": 100
        },
        "incident_id": {
            "type": "string",
            "minLength": 1
        },
        "timestamp": {
            "type": "string",
            "format": "date-time"
        },
        "incidentAnalysis": {
            "type": "object",
            "required": ["incident_type", "severity", "confidence", "explanation", "supporting_factors"],
            "properties": {
                "incident_type": {"type": "string", "minLength": 1},
                "severity": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
                "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                "explanation": {"type": "string", "minLength": 10},
                "supporting_factors": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1
                }
            },
            "additionalProperties": False
        },
        "recommendedAction": {
            "type": "string",
            "enum": ["request_more_evidence", "dispatch_responder", "freeze_donation_flow", "monitor_only"]
        },
        "consensus": {
            "type": "object",
            "required": ["required", "modelsAgree", "votes"],
            "properties": {
                "required": {"type": "boolean"},
                "modelsAgree": {"type": "boolean"},
                "votes": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "required": ["model", "vote", "confidence"],
                        "properties": {
                            "model": {"type": "string", "minLength": 1},
                            "vote": {
                                "type": "string",
                                "enum": ["request_more_evidence", "dispatch_responder", "freeze_donation_flow", "monitor_only"]
                            },
                            "confidence": {"type": "number", "minimum": 0, "maximum": 1},
                            "reasoning": {"type": "string"}
                        },
                        "additionalProperties": False
                    },
                    "minItems": 1
                }
            },
            "additionalProperties": False
        },
        "voice": {
            "type": "object",
            "required": ["call_priority", "recipient_role", "message"],
            "properties": {
                "call_priority": {"type": "string", "enum": ["low", "medium", "high", "urgent"]},
                "recipient_role": {"type": "string", "minLength": 1},
                "message": {"type": "string", "minLength": 1},
                "safety_note": {"type": "string"}
            },
            "additionalProperties": False
        },
        "meta": {
            "type": "object",
            "required": ["prompt_version", "models_used", "latency_ms", "createdAt"],
            "properties": {
                "prompt_version": {"type": "string", "minLength": 1},
                "models_used": {
                    "type": "array",
                    "items": {"type": "string"},
                    "minItems": 1
                },
                "latency_ms": {"type": "number", "minimum": 0},
                "createdAt": {"type": "string", "format": "date-time"}
            },
            "additionalProperties": False
        }
    },
    "additionalProperties": False
}

DECISION_BUNDLE_EXAMPLE = {
    "bundle_id": "bundle_inc_20240124_001",
    "incident_id": "inc_20240124_001",
    "timestamp": "2024-01-24T10:35:00Z",
    "system_recommendation": {
        "action": "dispatch",
        "confidence": 0.85,
        "reasoning": "High confidence based on multiple converging signals. Risk factors are manageable with standard response protocols.",
        "priority": "high",
        "estimated_impact": "Moderate - requires immediate attention but within standard response capabilities",
        "risk_factors": [
            "Multiple signal sources converging",
            "Historical pattern matches known incident types",
            "Low conflict score between signals"
        ]
    },
    "decision_log": [
        {
            "log_id": "log_001",
            "timestamp": "2024-01-24T10:35:00Z",
            "decision": "dispatch",
            "actor": {
                "actor_id": "ai_orchestrator",
                "actor_type": "ai_orchestrator"
            },
            "reasoning": "System recommendation based on triage analysis",
            "confidence": 0.85
        }
    ],
    "action_gates": {
        "dispatch": {
            "enabled": True,
            "badge_required": True,
            "badge_type": "VERIFIED_ANALYST",
            "conditions": ["confidence >= 0.7", "priority != low"]
        },
        "freeze": {
            "enabled": True,
            "badge_required": True,
            "badge_type": "VERIFIED_ANALYST",
            "max_duration_seconds": 3600
        },
        "request_evidence": {
            "enabled": True,
            "max_requests": 5
        },
        "escalate": {
            "enabled": True,
            "badge_required": True,
            "badge_type": "VERIFIED_RESPONDER",
            "min_severity": "high"
        }
    },
    "evidence_requests": [],
    "metadata": {
        "ai_provider": "openrouter",
        "model_version": "anthropic/claude-3.5-sonnet",
        "processing_time_ms": 1250,
        "cost_estimate": 0.002
    }
}

# ============================================================================
# Schema Registry
# ============================================================================

SCHEMA_REGISTRY = {
    "SignalIngest": SIGNAL_INGEST_SCHEMA,
    "TriageRequest": TRIAGE_REQUEST_SCHEMA,
    "TriageResponse": TRIAGE_RESPONSE_SCHEMA,
    "GeminiFunctionCalls": GEMINI_FUNCTION_CALLS_SCHEMA,
    "AuditRecord": AUDIT_RECORD_SCHEMA,
    "DecisionBundle": DECISION_BUNDLE_SCHEMA,
    "DecisionBundleV2": DECISION_BUNDLE_V2_SCHEMA
}

EXAMPLE_REGISTRY = {
    "SignalIngest": SIGNAL_INGEST_EXAMPLE,
    "TriageRequest": TRIAGE_REQUEST_EXAMPLE,
    "TriageResponse": TRIAGE_RESPONSE_EXAMPLE,
    "GeminiFunctionCalls": GEMINI_FUNCTION_CALLS_EXAMPLES,
    "AuditRecord": AUDIT_RECORD_EXAMPLE,
    "DecisionBundle": DECISION_BUNDLE_EXAMPLE
}

