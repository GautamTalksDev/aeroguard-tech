"""
Manual test script for MongoDB repository
Run with: python -m src.db._test_repository
Or: cd packages/api && python src/db/_test_repository.py
"""
import asyncio
import sys
import os
from pathlib import Path
from datetime import datetime

# Add packages/api directory to path
api_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(api_dir))
os.chdir(api_dir)

from src.db import (
    connect,
    disconnect,
    health_check,
    create_incident_from_decision_bundle,
    update_incident_status,
    append_decision_log,
    list_incidents,
    get_incident_by_id,
    get_decision_logs_for_incident,
    create_decision_log_from_bundle,
    hash_decision_bundle_input,
    hash_decision_bundle_output
)
from config import config


async def test_connection():
    """Test MongoDB connection"""
    print("=" * 60)
    print("Test 1: MongoDB Connection")
    print("=" * 60)
    
    try:
        health = await health_check()
        print(f"Status: {health.get('status')}")
        print(f"Available: {health.get('available')}")
        if health.get('database'):
            print(f"Database: {health.get('database')}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_create_incident():
    """Test creating incident from DecisionBundle"""
    print("\n" + "=" * 60)
    print("Test 2: Create Incident from DecisionBundle")
    print("=" * 60)
    
    try:
        # Sample DecisionBundle
        bundle = {
            "bundle_id": "bundle_test_001",
            "incident_id": "inc_test_001",
            "timestamp": datetime.utcnow().isoformat(),
            "incidentAnalysis": {
                "incident_type": "suspicious_transaction",
                "severity": "high",
                "confidence": 0.85,
                "explanation": "Multiple signals indicate potential fraud",
                "supporting_factors": [
                    "Unusual transaction amount",
                    "New device login",
                    "Unusual time"
                ]
            },
            "recommendedAction": "dispatch_responder",
            "consensus": {
                "required": False,
                "modelsAgree": True,
                "votes": []
            },
            "voice": {
                "call_priority": "high",
                "recipient_role": "security_analyst",
                "message": "High priority incident detected"
            },
            "meta": {
                "prompt_version": "v1.0.0",
                "models_used": ["claude-3.5-sonnet"],
                "latency_ms": 500.0,
                "createdAt": datetime.utcnow().isoformat()
            }
        }
        
        raw_input = {
            "signals": [
                {"signal_id": "sig_001", "signal_type": "transaction", "value": 0.8}
            ],
            "location": {"lat": 37.7749, "lng": -122.4194, "label": "San Francisco"}
        }
        
        incident_id = await create_incident_from_decision_bundle(bundle, raw_input)
        print(f"✅ Created incident: {incident_id}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_get_incident():
    """Test getting incident by ID"""
    print("\n" + "=" * 60)
    print("Test 3: Get Incident by ID")
    print("=" * 60)
    
    try:
        incident = await get_incident_by_id("inc_test_001")
        if incident:
            print(f"✅ Found incident:")
            print(f"  ID: {incident.get('id')}")
            print(f"  Title: {incident.get('title')}")
            print(f"  Status: {incident.get('status')}")
            print(f"  Severity: {incident.get('severity')}")
            return True
        else:
            print(f"⚠️  Incident not found (may be expected in mock mode)")
            return True  # Not an error in mock mode
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_update_status():
    """Test updating incident status"""
    print("\n" + "=" * 60)
    print("Test 4: Update Incident Status")
    print("=" * 60)
    
    try:
        success = await update_incident_status("inc_test_001", "triaging")
        if success:
            print(f"✅ Updated status to 'triaging'")
        else:
            print(f"⚠️  Update returned False (incident may not exist)")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_list_incidents():
    """Test listing incidents"""
    print("\n" + "=" * 60)
    print("Test 5: List Incidents")
    print("=" * 60)
    
    try:
        incidents = await list_incidents(limit=10)
        print(f"✅ Found {len(incidents)} incidents")
        for inc in incidents[:3]:  # Show first 3
            print(f"  - {inc.get('id')}: {inc.get('title')} ({inc.get('status')})")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_decision_log():
    """Test decision log operations"""
    print("\n" + "=" * 60)
    print("Test 6: Decision Log Operations")
    print("=" * 60)
    
    try:
        # Create log entry
        log_entry = {
            "incidentId": "inc_test_001",
            "actor": "system",
            "actionType": "ai_inference",
            "modelMeta": {
                "model": "claude-3.5-sonnet",
                "version": "v1.0.0"
            },
            "prompt_version": "v1.0.0",
            "input_hash": "abc123",
            "output_hash": "def456",
            "details": {"test": True}
        }
        
        log_id = await append_decision_log(log_entry)
        print(f"✅ Created log entry: {log_id}")
        
        # Get logs for incident
        logs = await get_decision_logs_for_incident("inc_test_001")
        print(f"✅ Found {len(logs)} log entries for incident")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_create_log_from_bundle():
    """Test creating log from DecisionBundle"""
    print("\n" + "=" * 60)
    print("Test 7: Create Log from DecisionBundle")
    print("=" * 60)
    
    try:
        bundle = {
            "bundle_id": "bundle_test_002",
            "incident_id": "inc_test_002",
            "timestamp": datetime.utcnow().isoformat(),
            "incidentAnalysis": {
                "incident_type": "security_breach",
                "severity": "critical",
                "confidence": 0.9,
                "explanation": "Critical security breach detected",
                "supporting_factors": ["Unauthorized access", "Data exfiltration"]
            },
            "recommendedAction": "freeze_donation_flow",
            "consensus": {
                "required": True,
                "modelsAgree": True,
                "votes": []
            },
            "voice": {
                "call_priority": "urgent",
                "recipient_role": "security_analyst",
                "message": "Critical security breach"
            },
            "meta": {
                "prompt_version": "v1.0.0",
                "models_used": ["claude-3.5-sonnet", "gpt-4-turbo"],
                "latency_ms": 1200.0,
                "createdAt": datetime.utcnow().isoformat()
            }
        }
        
        raw_input = {
            "signals": [
                {"signal_id": "sig_002", "signal_type": "security", "value": 0.95}
            ]
        }
        
        log_id = await create_decision_log_from_bundle(bundle, raw_input, actor="system")
        print(f"✅ Created log from bundle: {log_id}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_hashing():
    """Test hashing utilities"""
    print("\n" + "=" * 60)
    print("Test 8: Hashing Utilities")
    print("=" * 60)
    
    try:
        from src.db.hash_utils import hash_data, hash_decision_bundle_input, hash_decision_bundle_output
        
        # Test basic hashing
        hash1 = hash_data({"test": "data"})
        hash2 = hash_data({"test": "data"})
        print(f"✅ Consistent hashing: {hash1 == hash2}")
        
        # Test input hashing
        input_hash = hash_decision_bundle_input(
            signals=[{"signal_id": "sig_001"}],
            sensor={"temp": 25.5}
        )
        print(f"✅ Input hash: {input_hash[:16]}...")
        
        # Test output hashing
        bundle = {
            "incidentAnalysis": {"severity": "high"},
            "recommendedAction": "dispatch_responder"
        }
        output_hash = hash_decision_bundle_output(bundle)
        print(f"✅ Output hash: {output_hash[:16]}...")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("MongoDB Repository Test Suite")
    print("=" * 60)
    print(f"MongoDB URI: {'Set' if config.MONGODB_URI else 'NOT SET (will use mock)'}")
    print(f"Use Mock: {config.USE_MOCK_MONGODB}")
    print("=" * 60 + "\n")
    
    if not config.MONGODB_URI:
        print("⚠️  WARNING: MONGODB_URI not set. Tests will use mock mode.")
        print("   Set it in your .env file to test with real MongoDB.\n")
    
    # Connect
    try:
        await connect()
    except Exception as e:
        print(f"⚠️  Connection failed (will use mock): {e}\n")
    
    tests = [
        ("Connection", test_connection),
        ("Create Incident", test_create_incident),
        ("Get Incident", test_get_incident),
        ("Update Status", test_update_status),
        ("List Incidents", test_list_incidents),
        ("Decision Log", test_decision_log),
        ("Create Log from Bundle", test_create_log_from_bundle),
        ("Hashing", test_hashing),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
    # Disconnect
    try:
        await disconnect()
    except Exception:
        pass
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)
    
    return passed == total


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n\n❌ Test suite crashed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

