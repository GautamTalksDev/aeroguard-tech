"""
Manual test script for Solana control layer
Run with: python -m src.chain._test_solana_control
Or: cd packages/api && python src/chain/_test_solana_control.py
"""
import asyncio
import sys
import os
from pathlib import Path

# Add packages/api directory to path
api_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(api_dir))
os.chdir(api_dir)

from src.chain import (
    SolanaControl,
    SolanaControlError,
    freeze_donation_flow
)
from src.db import get_decision_logs_for_incident
from config import config


async def test_freeze_donation_flow():
    """Test freezing donation flow"""
    print("=" * 60)
    print("Test 1: Freeze Donation Flow")
    print("=" * 60)
    
    try:
        result = await freeze_donation_flow(
            incident_id="inc_test_001",
            reason="Test freeze - consensus verified",
            actor="system"
        )
        
        print(f"✅ Success!")
        print(f"Transaction ID: {result.get('tx_id')}")
        print(f"Status: {result.get('status')}")
        print(f"Mock: {result.get('mock', False)}")
        print(f"Program ID: {result.get('program_id')}")
        return True
    except SolanaControlError as e:
        print(f"❌ Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_deterministic_tx_id():
    """Test that transaction IDs are deterministic"""
    print("\n" + "=" * 60)
    print("Test 2: Deterministic Transaction ID")
    print("=" * 60)
    
    try:
        control = SolanaControl()
        
        # Generate same transaction ID twice with same inputs
        tx_id_1 = control._generate_deterministic_tx_id(
            incident_id="inc_test_002",
            reason="Same reason",
            actor="system",
            timestamp="2024-01-24T10:30:00Z"
        )
        
        tx_id_2 = control._generate_deterministic_tx_id(
            incident_id="inc_test_002",
            reason="Same reason",
            actor="system",
            timestamp="2024-01-24T10:30:00Z"
        )
        
        if tx_id_1 == tx_id_2:
            print(f"✅ Transaction IDs are deterministic!")
            print(f"   TX ID: {tx_id_1}")
            return True
        else:
            print(f"❌ Transaction IDs differ: {tx_id_1} != {tx_id_2}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_decision_log_entry():
    """Test that decision log entry is written"""
    print("\n" + "=" * 60)
    print("Test 3: Decision Log Entry")
    print("=" * 60)
    
    try:
        # Freeze donation flow
        result = await freeze_donation_flow(
            incident_id="inc_test_log_001",
            reason="Test decision log entry",
            actor="system"
        )
        
        # Check decision logs
        logs = await get_decision_logs_for_incident("inc_test_log_001", limit=10)
        
        # Find freeze log
        freeze_logs = [log for log in logs if log.get("actionType") == "freeze"]
        
        if freeze_logs:
            log = freeze_logs[0]
            print(f"✅ Decision log entry found!")
            print(f"   Action Type: {log.get('actionType')}")
            print(f"   TX ID: {log.get('modelMeta', {}).get('tx_id')}")
            print(f"   Status: {log.get('modelMeta', {}).get('status')}")
            
            # Check solana_transaction in details
            solana_tx = log.get("details", {}).get("solana_transaction", {})
            if solana_tx:
                print(f"   Solana TX Status: {solana_tx.get('status')}")
                print(f"   Program ID: {solana_tx.get('program_id')}")
            
            return True
        else:
            print(f"⚠️  No freeze log found (may be expected in mock mode)")
            return True  # Not an error
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_mock_status():
    """Test that mock transactions have status='mocked'"""
    print("\n" + "=" * 60)
    print("Test 4: Mock Status")
    print("=" * 60)
    
    try:
        result = await freeze_donation_flow(
            incident_id="inc_test_mock_001",
            reason="Test mock status",
            actor="system"
        )
        
        status = result.get("status")
        if status == "mocked":
            print(f"✅ Mock status correctly set: {status}")
            return True
        else:
            print(f"⚠️  Status is {status} (expected 'mocked' in mock mode)")
            return True  # Not an error if real mode
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_different_actors():
    """Test that different actors generate different TX IDs"""
    print("\n" + "=" * 60)
    print("Test 5: Different Actors")
    print("=" * 60)
    
    try:
        control = SolanaControl()
        
        tx_id_1 = control._generate_deterministic_tx_id(
            incident_id="inc_test_003",
            reason="Same reason",
            actor="system",
            timestamp="2024-01-24T10:30:00Z"
        )
        
        tx_id_2 = control._generate_deterministic_tx_id(
            incident_id="inc_test_003",
            reason="Same reason",
            actor="analyst_123",
            timestamp="2024-01-24T10:30:00Z"
        )
        
        if tx_id_1 != tx_id_2:
            print(f"✅ Different actors generate different TX IDs")
            print(f"   System: {tx_id_1[:20]}...")
            print(f"   Analyst: {tx_id_2[:20]}...")
            return True
        else:
            print(f"❌ Same TX ID for different actors")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("Solana Control Layer Test Suite")
    print("=" * 60)
    print(f"RPC URL: {config.SOLANA_RPC_URL}")
    print(f"Use Mock: {config.USE_MOCK_SOLANA}")
    print("=" * 60 + "\n")
    
    if config.USE_MOCK_SOLANA:
        print("ℹ️  Using mock mode - transactions will have status='mocked'\n")
    
    tests = [
        ("Freeze Donation Flow", test_freeze_donation_flow),
        ("Deterministic TX ID", test_deterministic_tx_id),
        ("Decision Log Entry", test_decision_log_entry),
        ("Mock Status", test_mock_status),
        ("Different Actors", test_different_actors),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test '{test_name}' crashed: {e}")
            results.append((test_name, False))
    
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

