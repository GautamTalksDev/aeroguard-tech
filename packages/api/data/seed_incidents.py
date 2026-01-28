#!/usr/bin/env python
"""
Seed script for creating 3 incidents with signals
"""
import asyncio
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.mongodb_service import MongoDBService
from services.embedding_service import EmbeddingService
from services.triage_agent import TriageAgent

# Seed data for 3 incidents
SEED_INCIDENTS = [
    {
        "incident_id": "inc_conflict_001",
        "title": "Conflicting Login Anomaly vs Scheduled Maintenance",
        "description": "High conflict between security alerts and maintenance logs",
        "priority_score": 0.75,
        "conflict_score": 0.85,  # High conflict
        "confidence": 0.45,  # Low confidence due to conflict
        "signals": [
            {
                "signal_id": "sig_security_001",
                "signal_type": "security",
                "timestamp": (datetime.utcnow() - timedelta(minutes=30)).isoformat() + "Z",
                "value": 0.9,  # High security alert
                "source": "security_monitor",
                "source_trust": 0.95,
                "metadata": {
                    "alert_type": "unusual_login_pattern",
                    "ip_address": "192.168.1.100",
                    "user_id": "user_12345",
                    "incident_id": "inc_conflict_001"
                }
            },
            {
                "signal_id": "sig_security_002",
                "signal_type": "security",
                "timestamp": (datetime.utcnow() - timedelta(minutes=28)).isoformat() + "Z",
                "value": 0.85,
                "source": "security_monitor",
                "source_trust": 0.95,
                "metadata": {
                    "alert_type": "multiple_failed_attempts",
                    "ip_address": "192.168.1.100",
                    "incident_id": "inc_conflict_001"
                }
            },
            {
                "signal_id": "sig_security_003",
                "signal_type": "security",
                "timestamp": (datetime.utcnow() - timedelta(minutes=25)).isoformat() + "Z",
                "value": 0.8,
                "source": "intrusion_detection",
                "source_trust": 0.9,
                "metadata": {
                    "alert_type": "suspicious_activity",
                    "incident_id": "inc_conflict_001"
                }
            },
            {
                "signal_id": "sig_ops_001",
                "signal_type": "operational",
                "timestamp": (datetime.utcnow() - timedelta(minutes=35)).isoformat() + "Z",
                "value": -0.7,  # Negative - indicates maintenance
                "source": "ops_team",
                "source_trust": 0.85,
                "metadata": {
                    "event_type": "scheduled_maintenance",
                    "maintenance_window": "2024-01-24T10:00:00Z",
                    "incident_id": "inc_conflict_001"
                }
            },
            {
                "signal_id": "sig_ops_002",
                "signal_type": "operational",
                "timestamp": (datetime.utcnow() - timedelta(minutes=32)).isoformat() + "Z",
                "value": -0.6,
                "source": "ops_team",
                "source_trust": 0.85,
                "metadata": {
                    "event_type": "maintenance_notification",
                    "incident_id": "inc_conflict_001"
                }
            },
            {
                "signal_id": "sig_ops_003",
                "signal_type": "operational",
                "timestamp": (datetime.utcnow() - timedelta(minutes=30)).isoformat() + "Z",
                "value": -0.5,
                "source": "system_logs",
                "source_trust": 0.8,
                "metadata": {
                    "event_type": "system_maintenance",
                    "incident_id": "inc_conflict_001"
                }
            },
            {
                "signal_id": "sig_ops_004",
                "signal_type": "operational",
                "timestamp": (datetime.utcnow() - timedelta(minutes=27)).isoformat() + "Z",
                "value": -0.4,
                "source": "system_logs",
                "source_trust": 0.8,
                "metadata": {
                    "event_type": "maintenance_activity",
                    "incident_id": "inc_conflict_001"
                }
            },
            {
                "signal_id": "sig_ops_005",
                "signal_type": "operational",
                "timestamp": (datetime.utcnow() - timedelta(minutes=20)).isoformat() + "Z",
                "value": -0.3,
                "source": "ops_team",
                "source_trust": 0.85,
                "metadata": {
                    "event_type": "maintenance_complete",
                    "incident_id": "inc_conflict_001"
                }
            }
        ],
        "missing_evidence": [
            {
                "evidence_type": "correlation",
                "description": "Correlation analysis between security alerts and maintenance logs to determine if alerts are false positives",
                "impact": "high",
                "suggested_sources": ["security_correlation_engine", "maintenance_db"]
            }
        ]
    },
    {
        "incident_id": "inc_lowconf_002",
        "title": "Consistent but Low Confidence Signals",
        "description": "Multiple consistent signals but lacking sufficient evidence",
        "priority_score": 0.5,
        "conflict_score": 0.2,  # Low conflict
        "confidence": 0.35,  # Low confidence
        "signals": [
            {
                "signal_id": "sig_market_001",
                "signal_type": "market",
                "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat() + "Z",
                "value": 0.4,
                "source": "market_data_feed",
                "source_trust": 0.7,
                "metadata": {
                    "market_indicator": "volume_spike",
                    "incident_id": "inc_lowconf_002"
                }
            },
            {
                "signal_id": "sig_market_002",
                "signal_type": "market",
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=50)).isoformat() + "Z",
                "value": 0.35,
                "source": "market_data_feed",
                "source_trust": 0.7,
                "metadata": {
                    "market_indicator": "price_movement",
                    "incident_id": "inc_lowconf_002"
                }
            },
            {
                "signal_id": "sig_market_003",
                "signal_type": "market",
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=40)).isoformat() + "Z",
                "value": 0.38,
                "source": "market_analytics",
                "source_trust": 0.65,
                "metadata": {
                    "market_indicator": "trend_analysis",
                    "incident_id": "inc_lowconf_002"
                }
            },
            {
                "signal_id": "sig_technical_001",
                "signal_type": "technical",
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=30)).isoformat() + "Z",
                "value": 0.42,
                "source": "technical_analysis",
                "source_trust": 0.75,
                "metadata": {
                    "indicator": "rsi_level",
                    "incident_id": "inc_lowconf_002"
                }
            },
            {
                "signal_id": "sig_technical_002",
                "signal_type": "technical",
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=20)).isoformat() + "Z",
                "value": 0.4,
                "source": "technical_analysis",
                "source_trust": 0.75,
                "metadata": {
                    "indicator": "macd_signal",
                    "incident_id": "inc_lowconf_002"
                }
            },
            {
                "signal_id": "sig_sentiment_001",
                "signal_type": "sentiment",
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=10)).isoformat() + "Z",
                "value": 0.35,
                "source": "sentiment_engine",
                "source_trust": 0.6,
                "metadata": {
                    "sentiment_score": 0.35,
                    "incident_id": "inc_lowconf_002"
                }
            },
            {
                "signal_id": "sig_sentiment_002",
                "signal_type": "sentiment",
                "timestamp": (datetime.utcnow() - timedelta(hours=1)).isoformat() + "Z",
                "value": 0.32,
                "source": "sentiment_engine",
                "source_trust": 0.6,
                "metadata": {
                    "sentiment_score": 0.32,
                    "incident_id": "inc_lowconf_002"
                }
            },
            {
                "signal_id": "sig_financial_001",
                "signal_type": "financial",
                "timestamp": (datetime.utcnow() - timedelta(minutes=50)).isoformat() + "Z",
                "value": 0.38,
                "source": "financial_data",
                "source_trust": 0.8,
                "metadata": {
                    "financial_indicator": "liquidity_ratio",
                    "incident_id": "inc_lowconf_002"
                }
            }
        ],
        "missing_evidence": [
            {
                "evidence_type": "historical",
                "description": "Historical patterns for similar signal combinations to validate consistency",
                "impact": "high",
                "suggested_sources": ["historical_pattern_db"]
            },
            {
                "evidence_type": "external",
                "description": "External market data and news to validate signal patterns",
                "impact": "medium",
                "suggested_sources": ["news_api", "market_data_provider"]
            }
        ]
    },
    {
        "incident_id": "inc_scam_003",
        "title": "Scam Donation Attempt",
        "description": "Suspicious donation attempt from untrusted source and wallet",
        "priority_score": 0.65,
        "conflict_score": 0.3,
        "confidence": 0.7,  # Higher confidence due to clear scam indicators
        "signals": [
            {
                "signal_id": "sig_security_004",
                "signal_type": "security",
                "timestamp": (datetime.utcnow() - timedelta(minutes=15)).isoformat() + "Z",
                "value": 0.85,  # High security alert
                "source": "fraud_detection",
                "source_trust": 0.9,
                "metadata": {
                    "alert_type": "suspicious_transaction",
                    "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU",
                    "incident_id": "inc_scam_003"
                }
            },
            {
                "signal_id": "sig_security_005",
                "signal_type": "security",
                "timestamp": (datetime.utcnow() - timedelta(minutes=14)).isoformat() + "Z",
                "value": 0.8,
                "source": "fraud_detection",
                "source_trust": 0.9,
                "metadata": {
                    "alert_type": "known_scam_wallet",
                    "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU",
                    "incident_id": "inc_scam_003"
                }
            },
            {
                "signal_id": "sig_security_006",
                "signal_type": "security",
                "timestamp": (datetime.utcnow() - timedelta(minutes=13)).isoformat() + "Z",
                "value": 0.75,
                "source": "wallet_analysis",
                "source_trust": 0.85,
                "metadata": {
                    "alert_type": "wallet_reputation_low",
                    "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU",
                    "reputation_score": 0.15,
                    "incident_id": "inc_scam_003"
                }
            },
            {
                "signal_id": "sig_financial_002",
                "signal_type": "financial",
                "timestamp": (datetime.utcnow() - timedelta(minutes=12)).isoformat() + "Z",
                "value": 0.7,
                "source": "transaction_monitor",
                "source_trust": 0.8,
                "metadata": {
                    "transaction_type": "donation_attempt",
                    "amount": 1000.0,
                    "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU",
                    "incident_id": "inc_scam_003"
                }
            },
            {
                "signal_id": "sig_financial_003",
                "signal_type": "financial",
                "timestamp": (datetime.utcnow() - timedelta(minutes=11)).isoformat() + "Z",
                "value": 0.65,
                "source": "transaction_monitor",
                "source_trust": 0.8,
                "metadata": {
                    "transaction_type": "suspicious_pattern",
                    "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU",
                    "incident_id": "inc_scam_003"
                }
            },
            {
                "signal_id": "sig_custom_001",
                "signal_type": "custom",
                "timestamp": (datetime.utcnow() - timedelta(minutes=10)).isoformat() + "Z",
                "value": 0.8,
                "source": "source_reputation_db",
                "source_trust": 0.4,  # Low trust - suspicious source
                "metadata": {
                    "source_type": "external_api",
                    "source_id": "suspicious_api_001",
                    "reputation": 0.2,
                    "incident_id": "inc_scam_003"
                }
            },
            {
                "signal_id": "sig_custom_002",
                "signal_type": "custom",
                "timestamp": (datetime.utcnow() - timedelta(minutes=9)).isoformat() + "Z",
                "value": 0.75,
                "source": "source_reputation_db",
                "source_trust": 0.4,
                "metadata": {
                    "source_type": "external_api",
                    "source_id": "suspicious_api_001",
                    "reputation": 0.2,
                    "incident_id": "inc_scam_003"
                }
            },
            {
                "signal_id": "sig_regulatory_001",
                "signal_type": "regulatory",
                "timestamp": (datetime.utcnow() - timedelta(minutes=8)).isoformat() + "Z",
                "value": 0.7,
                "source": "compliance_monitor",
                "source_trust": 0.9,
                "metadata": {
                    "compliance_check": "sanctions_list",
                    "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU",
                    "status": "flagged",
                    "incident_id": "inc_scam_003"
                }
            }
        ],
        "missing_evidence": [
            {
                "evidence_type": "validation",
                "description": "Additional wallet verification and transaction history to confirm scam pattern",
                "impact": "high",
                "suggested_sources": ["wallet_verification_service", "blockchain_explorer"]
            }
        ]
    }
]

async def seed_incidents():
    """Seed database with 3 incidents and their signals"""
    mongodb = MongoDBService()
    embedding_service = EmbeddingService()
    
    await mongodb.connect()
    await mongodb.initialize_collections()
    
    print("Seeding incidents and signals...")
    
    for incident_data in SEED_INCIDENTS:
        incident_id = incident_data["incident_id"]
        signals = incident_data["signals"]
        
        # Insert signals
        print(f"\nInserting {len(signals)} signals for {incident_id}...")
        for signal in signals:
            try:
                signal_id = await mongodb.insert_signal(signal)
                print(f"  ✓ Inserted signal: {signal['signal_id']}")
            except Exception as e:
                print(f"  ✗ Failed to insert signal {signal['signal_id']}: {e}")
        
        # Create incident with embedding
        incident = {
            "incident_id": incident_id,
            "title": incident_data["title"],
            "description": incident_data["description"],
            "priority_score": incident_data["priority_score"],
            "conflict_score": incident_data["conflict_score"],
            "confidence": incident_data["confidence"],
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "status": "open",
            "signals": [s["signal_id"] for s in signals],
            "missing_evidence": incident_data.get("missing_evidence", [])
        }
        
        # Generate embedding text from hypotheses and key signals
        hypotheses_text = f"Incident: {incident_data['title']}. "
        hypotheses_text += f"Description: {incident_data['description']}. "
        hypotheses_text += f"Signals: {', '.join([s['signal_id'] for s in signals[:5]])}"
        
        # Generate and store embedding
        embedding = await embedding_service.generate_embedding(hypotheses_text)
        
        incident["embedding"] = embedding
        incident["embedding_text"] = hypotheses_text
        
        # Insert incident
        try:
            await mongodb.insert_incident_with_embedding(incident)
            print(f"✓ Inserted incident: {incident_id}")
        except Exception as e:
            print(f"✗ Failed to insert incident {incident_id}: {e}")
    
    print("\n✓ Seeding complete!")
    print(f"\nSeeded {len(SEED_INCIDENTS)} incidents with {sum(len(i['signals']) for i in SEED_INCIDENTS)} total signals")
    
    await mongodb.disconnect()

if __name__ == "__main__":
    asyncio.run(seed_incidents())

