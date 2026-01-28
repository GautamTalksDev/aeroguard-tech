"""
Seed Data API Endpoints
"""
from fastapi import APIRouter, HTTPException
from services.mongodb_service import MongoDBService
from services.embedding_service import EmbeddingService
<<<<<<< HEAD
from datetime import datetime, timedelta, timezone
import asyncio
# Import WebSocket manager for real-time updates
try:
    from routers.websocket import manager as ws_manager
except ImportError:
    ws_manager = None

router = APIRouter()
# Use the same mongodb_service instance as incidents router
from routers.incidents import get_mongodb_service
mongodb_service = None  # Will be initialized via get_mongodb_service()
=======
from datetime import datetime, timedelta
import asyncio

router = APIRouter()
mongodb_service = MongoDBService()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
embedding_service = EmbeddingService()

# Seed data (same as seed_incidents.py)
SEED_INCIDENTS = [
    {
        "incident_id": "inc_conflict_001",
        "title": "Conflicting Login Anomaly vs Scheduled Maintenance",
        "description": "High conflict between security alerts and maintenance logs",
        "priority_score": 0.75,
        "conflict_score": 0.85,
        "confidence": 0.45,
<<<<<<< HEAD
        "location": {
            "latitude": 45.4215,
            "longitude": -75.6972,
            "label": "Downtown Ottawa"
        },
        "severity": "high",
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        "signals": [
            {
                "signal_id": "sig_security_001",
                "signal_type": "security",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=30)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=30)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.9,
                "source": "security_monitor",
                "source_trust": 0.95,
                "metadata": {"alert_type": "unusual_login_pattern", "ip_address": "192.168.1.100", "user_id": "user_12345", "incident_id": "inc_conflict_001"}
            },
            {
                "signal_id": "sig_security_002",
                "signal_type": "security",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=28)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=28)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.85,
                "source": "security_monitor",
                "source_trust": 0.95,
                "metadata": {"alert_type": "multiple_failed_attempts", "ip_address": "192.168.1.100", "incident_id": "inc_conflict_001"}
            },
            {
                "signal_id": "sig_security_003",
                "signal_type": "security",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=25)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=25)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.8,
                "source": "intrusion_detection",
                "source_trust": 0.9,
                "metadata": {"alert_type": "suspicious_activity", "incident_id": "inc_conflict_001"}
            },
            {
                "signal_id": "sig_ops_001",
                "signal_type": "operational",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=35)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=35)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": -0.7,
                "source": "ops_team",
                "source_trust": 0.85,
                "metadata": {"event_type": "scheduled_maintenance", "maintenance_window": "2024-01-24T10:00:00Z", "incident_id": "inc_conflict_001"}
            },
            {
                "signal_id": "sig_ops_002",
                "signal_type": "operational",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=32)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=32)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": -0.6,
                "source": "ops_team",
                "source_trust": 0.85,
                "metadata": {"event_type": "maintenance_notification", "incident_id": "inc_conflict_001"}
            },
            {
                "signal_id": "sig_ops_003",
                "signal_type": "operational",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=30)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=30)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": -0.5,
                "source": "system_logs",
                "source_trust": 0.8,
                "metadata": {"event_type": "system_maintenance", "incident_id": "inc_conflict_001"}
            },
            {
                "signal_id": "sig_ops_004",
                "signal_type": "operational",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=27)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=27)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": -0.4,
                "source": "system_logs",
                "source_trust": 0.8,
                "metadata": {"event_type": "maintenance_activity", "incident_id": "inc_conflict_001"}
            },
            {
                "signal_id": "sig_ops_005",
                "signal_type": "operational",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=20)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=20)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": -0.3,
                "source": "ops_team",
                "source_trust": 0.85,
                "metadata": {"event_type": "maintenance_complete", "incident_id": "inc_conflict_001"}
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
        "conflict_score": 0.2,
        "confidence": 0.35,
<<<<<<< HEAD
        "location": {
            "latitude": 45.3972,
            "longitude": -75.7094,
            "label": "West Ottawa"
        },
        "severity": "medium",
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        "signals": [
            {
                "signal_id": "sig_market_001",
                "signal_type": "market",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.4,
                "source": "market_data_feed",
                "source_trust": 0.7,
                "metadata": {"market_indicator": "volume_spike", "incident_id": "inc_lowconf_002"}
            },
            {
                "signal_id": "sig_market_002",
                "signal_type": "market",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(hours=1, minutes=50)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=50)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.35,
                "source": "market_data_feed",
                "source_trust": 0.7,
                "metadata": {"market_indicator": "price_movement", "incident_id": "inc_lowconf_002"}
            },
            {
                "signal_id": "sig_market_003",
                "signal_type": "market",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(hours=1, minutes=40)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=40)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.38,
                "source": "market_analytics",
                "source_trust": 0.65,
                "metadata": {"market_indicator": "trend_analysis", "incident_id": "inc_lowconf_002"}
            },
            {
                "signal_id": "sig_technical_001",
                "signal_type": "technical",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(hours=1, minutes=30)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=30)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.42,
                "source": "technical_analysis",
                "source_trust": 0.75,
                "metadata": {"indicator": "rsi_level", "incident_id": "inc_lowconf_002"}
            },
            {
                "signal_id": "sig_technical_002",
                "signal_type": "technical",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(hours=1, minutes=20)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=20)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.4,
                "source": "technical_analysis",
                "source_trust": 0.75,
                "metadata": {"indicator": "macd_signal", "incident_id": "inc_lowconf_002"}
            },
            {
                "signal_id": "sig_sentiment_001",
                "signal_type": "sentiment",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(hours=1, minutes=10)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(hours=1, minutes=10)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.35,
                "source": "sentiment_engine",
                "source_trust": 0.6,
                "metadata": {"sentiment_score": 0.35, "incident_id": "inc_lowconf_002"}
            },
            {
                "signal_id": "sig_sentiment_002",
                "signal_type": "sentiment",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(hours=1)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.32,
                "source": "sentiment_engine",
                "source_trust": 0.6,
                "metadata": {"sentiment_score": 0.32, "incident_id": "inc_lowconf_002"}
            },
            {
                "signal_id": "sig_financial_001",
                "signal_type": "financial",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=50)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=50)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.38,
                "source": "financial_data",
                "source_trust": 0.8,
                "metadata": {"financial_indicator": "liquidity_ratio", "incident_id": "inc_lowconf_002"}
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
        "confidence": 0.7,
<<<<<<< HEAD
        "location": {
            "latitude": 45.4458,
            "longitude": -75.6850,
            "label": "East Ottawa"
        },
        "severity": "high",
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        "signals": [
            {
                "signal_id": "sig_security_004",
                "signal_type": "security",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=15)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=15)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.85,
                "source": "fraud_detection",
                "source_trust": 0.9,
                "metadata": {"alert_type": "suspicious_transaction", "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU", "incident_id": "inc_scam_003"}
            },
            {
                "signal_id": "sig_security_005",
                "signal_type": "security",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=14)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=14)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.8,
                "source": "fraud_detection",
                "source_trust": 0.9,
                "metadata": {"alert_type": "known_scam_wallet", "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU", "incident_id": "inc_scam_003"}
            },
            {
                "signal_id": "sig_security_006",
                "signal_type": "security",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=13)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=13)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.75,
                "source": "wallet_analysis",
                "source_trust": 0.85,
                "metadata": {"alert_type": "wallet_reputation_low", "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU", "reputation_score": 0.15, "incident_id": "inc_scam_003"}
            },
            {
                "signal_id": "sig_financial_002",
                "signal_type": "financial",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=12)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=12)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.7,
                "source": "transaction_monitor",
                "source_trust": 0.8,
                "metadata": {"transaction_type": "donation_attempt", "amount": 1000.0, "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU", "incident_id": "inc_scam_003"}
            },
            {
                "signal_id": "sig_financial_003",
                "signal_type": "financial",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=11)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=11)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.65,
                "source": "transaction_monitor",
                "source_trust": 0.8,
                "metadata": {"transaction_type": "suspicious_pattern", "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU", "incident_id": "inc_scam_003"}
            },
            {
                "signal_id": "sig_custom_001",
                "signal_type": "custom",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=10)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.8,
                "source": "source_reputation_db",
                "source_trust": 0.4,
                "metadata": {"source_type": "external_api", "source_id": "suspicious_api_001", "reputation": 0.2, "incident_id": "inc_scam_003"}
            },
            {
                "signal_id": "sig_custom_002",
                "signal_type": "custom",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=9)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=9)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.75,
                "source": "source_reputation_db",
                "source_trust": 0.4,
                "metadata": {"source_type": "external_api", "source_id": "suspicious_api_001", "reputation": 0.2, "incident_id": "inc_scam_003"}
            },
            {
                "signal_id": "sig_regulatory_001",
                "signal_type": "regulatory",
<<<<<<< HEAD
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=8)).isoformat() + "Z",
=======
                "timestamp": (datetime.utcnow() - timedelta(minutes=8)).isoformat() + "Z",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                "value": 0.7,
                "source": "compliance_monitor",
                "source_trust": 0.9,
                "metadata": {"compliance_check": "sanctions_list", "wallet_address": "7xKXtg2CW87d97TXJSDpbD5jBkheTqA83TZRuJosgAsU", "status": "flagged", "incident_id": "inc_scam_003"}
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
<<<<<<< HEAD
    },
    {
        "incident_id": "inc_critical_001",
        "title": "Critical Security Breach Detected",
        "description": "Multiple unauthorized access attempts detected from suspicious IP addresses. High confidence security breach requiring immediate response.",
        "priority_score": 0.95,
        "conflict_score": 0.1,
        "confidence": 0.92,
        "location": {
            "latitude": 45.4215,
            "longitude": -75.6972,
            "label": "Downtown Ottawa"
        },
        "severity": "critical",
        "signals": [
            {
                "signal_id": "sig_security_critical_001",
                "signal_type": "security",
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=15)).isoformat() + "Z",
                "value": 0.95,
                "source": "intrusion_detection",
                "source_trust": 0.95,
                "metadata": {"alert_type": "unauthorized_access", "failed_logins": 47, "suspicious_ips": 3, "incident_id": "inc_critical_001"}
            },
            {
                "signal_id": "sig_security_critical_002",
                "signal_type": "security",
                "timestamp": (datetime.now(timezone.utc) - timedelta(minutes=14)).isoformat() + "Z",
                "value": 0.92,
                "source": "security_monitor",
                "source_trust": 0.95,
                "metadata": {"alert_type": "brute_force_attack", "access_attempts": 12, "incident_id": "inc_critical_001"}
            }
        ],
        "missing_evidence": [
            {
                "evidence_type": "correlation",
                "description": "Correlation analysis of security logs to determine attack pattern and source",
                "impact": "critical",
                "suggested_sources": ["security_correlation_engine", "threat_intelligence"]
            }
        ]
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
    }
]


@router.post("/incidents")
async def seed_incidents():
    """
<<<<<<< HEAD
    Seed database with incidents and their signals
    Works with both MongoDB and mock data mode
    """
    try:
        # Get the same mongodb_service instance used by incidents router
        service = get_mongodb_service()
        
        # Try to connect to MongoDB (non-blocking)
        try:
            if service.db is None:
                await asyncio.wait_for(service.connect(), timeout=2.0)
                await service.initialize_collections()
        except (asyncio.TimeoutError, Exception) as e:
            print(f"[WARN] MongoDB connection failed, using mock data: {e}")
            # Continue with mock mode
=======
    Seed database with 3 incidents and their signals
    """
    try:
        await mongodb_service.connect()
        await mongodb_service.initialize_collections()
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        results = []
        
        for incident_data in SEED_INCIDENTS:
            incident_id = incident_data["incident_id"]
            signals = incident_data["signals"]
            
<<<<<<< HEAD
            # Insert signals (works with both mock and real DB)
            signal_ids = []
            for signal in signals:
                try:
                    signal_id = await service.insert_signal(signal)
                    signal_ids.append(signal_id)
                except Exception as e:
                    print(f"Failed to insert signal {signal['signal_id']}: {e}")
                    # Use signal_id from data if insert fails
                    signal_ids.append(signal.get('signal_id', f"sig_{len(signal_ids)}"))
=======
            # Insert signals
            signal_ids = []
            for signal in signals:
                try:
                    signal_id = await mongodb_service.insert_signal(signal)
                    signal_ids.append(signal_id)
                except Exception as e:
                    print(f"Failed to insert signal {signal['signal_id']}: {e}")
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            
            # Create incident
            incident = {
                "incident_id": incident_id,
                "title": incident_data["title"],
                "description": incident_data["description"],
                "priority_score": incident_data["priority_score"],
                "conflict_score": incident_data["conflict_score"],
                "confidence": incident_data["confidence"],
<<<<<<< HEAD
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "status": "open",
                "severity": incident_data.get("severity", "high" if incident_data["priority_score"] > 0.7 else "medium"),
                "signals": signal_ids,
                "missing_evidence": incident_data.get("missing_evidence", []),
                "key_signals": signals[:5],  # Include key signals for display
                "hypotheses": [],  # Empty hypotheses initially
                "location": incident_data.get("location")  # Include location data for map
            }
            
            # Generate embedding
            try:
                hypotheses_text = f"Incident: {incident_data['title']}. Description: {incident_data['description']}. Signals: {', '.join([s['signal_id'] for s in signals[:5]])}"
                embedding = await embedding_service.generate_embedding(hypotheses_text)
                incident["embedding"] = embedding
                incident["embedding_text"] = hypotheses_text
            except Exception as e:
                print(f"Failed to generate embedding for {incident_id}: {e}")
                # Continue without embedding
            
            # Insert incident (works with both mock and real DB)
            try:
                # Use repository pattern to ensure consistency with list endpoint
                from core.repositories.factory import get_incident_repository
                from core.http import with_timeout
                
                # Use the same service instance
                repo = get_incident_repository(service)
                
                # Create incident using repository
                incident_id_created = await with_timeout(
                    repo.create(incident),
                    timeout=3.0
                )
                
                if incident_id_created != incident_id:
                    print(f"[WARN] Created incident ID mismatch: expected {incident_id}, got {incident_id_created}")
                
                # Generate audio announcement
                from utils.audio_announcement import generate_incident_audio
                audio_info = await generate_incident_audio(incident_id, incident)
                
                # Broadcast real-time update via WebSocket
                if ws_manager:
                    try:
                        broadcast_data = {
                            "event_type": "incident_created",
                            "incident_id": incident_id,
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                            "data": {k: v for k, v in incident.items() if k != "embedding"}
                        }
                        
                        # Add audio information if available
                        if audio_info:
                            broadcast_data["audio"] = audio_info
                        
                        await ws_manager.broadcast(broadcast_data)
                    except Exception as e:
                        print(f"[WARN] Failed to broadcast incident_created for {incident_id}: {e}")
                
=======
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
                "status": "open",
                "signals": signal_ids,
                "missing_evidence": incident_data.get("missing_evidence", [])
            }
            
            # Generate embedding
            hypotheses_text = f"Incident: {incident_data['title']}. Description: {incident_data['description']}. Signals: {', '.join([s['signal_id'] for s in signals[:5]])}"
            embedding = await embedding_service.generate_embedding(hypotheses_text)
            
            incident["embedding"] = embedding
            incident["embedding_text"] = hypotheses_text
            
            # Insert incident
            try:
                await mongodb_service.insert_incident(incident)
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                results.append({
                    "incident_id": incident_id,
                    "signals_inserted": len(signal_ids),
                    "status": "success"
                })
            except Exception as e:
<<<<<<< HEAD
                print(f"Failed to insert incident {incident_id}: {e}")
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
                results.append({
                    "incident_id": incident_id,
                    "status": "error",
                    "error": str(e)
                })
        
        return {
            "success": True,
            "incidents_seeded": len(results),
<<<<<<< HEAD
            "results": results,
            "mode": "mock" if service.db is None else "database"
        }
    except Exception as e:
        import traceback
        error_msg = str(e)
        error_trace = traceback.format_exc()
        print(f"Error seeding incidents: {error_msg}")
        print(f"Traceback: {error_trace[:500]}")
        raise HTTPException(status_code=500, detail=f"Error seeding incidents: {error_msg}")
=======
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

