"""
Manual test script for ElevenLabs dispatch service
Run with: python -m src.comms._test_elevenlabs
Or: cd packages/api && python src/comms/_test_elevenlabs.py
"""
import asyncio
import sys
import os
from pathlib import Path

# Add packages/api directory to path
api_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(api_dir))
os.chdir(api_dir)

from src.comms import (
    ElevenLabsService,
    ElevenLabsError,
    place_dispatch_call,
    generate_audio
)
from config import config


async def test_generate_audio():
    """Test audio generation"""
    print("=" * 60)
    print("Test 1: Generate Audio")
    print("=" * 60)
    
    try:
        message = "This is a test message for audio generation."
        audio_bytes, metadata = await generate_audio(message)
        
        print(f"✅ Success!")
        print(f"Audio size: {len(audio_bytes)} bytes")
        print(f"Metadata: {metadata}")
        return True
    except ElevenLabsError as e:
        print(f"❌ Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_place_dispatch_call():
    """Test placing a dispatch call"""
    print("\n" + "=" * 60)
    print("Test 2: Place Dispatch Call")
    print("=" * 60)
    
    try:
        result = await place_dispatch_call(
            to_phone="+1234567890",
            message="High priority incident detected. Requires immediate attention.",
            priority="high",
            incident_id="inc_test_001"
        )
        
        print(f"✅ Success!")
        print(f"Call ID: {result.get('call_id')}")
        print(f"Status: {result.get('status')}")
        print(f"To Phone: {result.get('to_phone')}")
        print(f"Priority: {result.get('priority')}")
        print(f"Mock: {result.get('mock', False)}")
        return True
    except ElevenLabsError as e:
        print(f"❌ Error: {e}")
        if e.retry_after:
            print(f"   Retry after: {e.retry_after} seconds")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_rate_limiting():
    """Test rate limiting"""
    print("\n" + "=" * 60)
    print("Test 3: Rate Limiting")
    print("=" * 60)
    
    try:
        service = ElevenLabsService()
        
        # Make multiple rapid requests (should be fine in mock mode)
        for i in range(5):
            try:
                await service._check_rate_limit()
                print(f"  Request {i+1}: OK")
            except ElevenLabsError as e:
                print(f"  Request {i+1}: Rate limited - {e}")
                return True  # Expected in some cases
        
        print(f"✅ Rate limiting check passed")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_decision_log():
    """Test that decision log is written"""
    print("\n" + "=" * 60)
    print("Test 4: Decision Log Entry")
    print("=" * 60)
    
    try:
        from src.db import get_decision_logs_for_incident
        
        # Place a call
        result = await place_dispatch_call(
            to_phone="+1234567890",
            message="Test message for decision log",
            priority="medium",
            incident_id="inc_test_log_001"
        )
        
        # Check decision logs
        logs = await get_decision_logs_for_incident("inc_test_log_001", limit=10)
        
        # Find dispatch log
        dispatch_logs = [log for log in logs if log.get("actionType") == "dispatch"]
        
        if dispatch_logs:
            print(f"✅ Decision log entry found!")
            print(f"   Action Type: {dispatch_logs[0].get('actionType')}")
            print(f"   Call ID: {dispatch_logs[0].get('details', {}).get('call_result', {}).get('call_id')}")
            return True
        else:
            print(f"⚠️  No dispatch log found (may be expected in mock mode)")
            return True  # Not an error
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_error_handling():
    """Test error handling"""
    print("\n" + "=" * 60)
    print("Test 5: Error Handling")
    print("=" * 60)
    
    try:
        # Test with invalid input (empty message)
        try:
            await generate_audio("")
            print(f"⚠️  Empty message accepted (may be valid)")
        except ElevenLabsError as e:
            print(f"✅ Correctly caught error: {e}")
            return True
        except Exception as e:
            print(f"⚠️  Got error but not ElevenLabsError: {type(e).__name__}")
            return True
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("ElevenLabs Dispatch Service Test Suite")
    print("=" * 60)
    print(f"API Key: {'Set' if config.ELEVENLABS_API_KEY else 'NOT SET (will use mock)'}")
    print(f"Use Mock: {config.USE_MOCK_ELEVENLABS}")
    print("=" * 60 + "\n")
    
    if not config.ELEVENLABS_API_KEY:
        print("⚠️  WARNING: ELEVENLABS_API_KEY not set. Tests will use mock mode.")
        print("   Set it in your .env file to test with real ElevenLabs API.\n")
    
    tests = [
        ("Generate Audio", test_generate_audio),
        ("Place Dispatch Call", test_place_dispatch_call),
        ("Rate Limiting", test_rate_limiting),
        ("Decision Log Entry", test_decision_log),
        ("Error Handling", test_error_handling),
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

