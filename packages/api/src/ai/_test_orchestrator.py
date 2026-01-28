"""
Manual test script for AI Orchestrator
Run with: python -m src.ai._test_orchestrator
Or: cd packages/api && python src/ai/_test_orchestrator.py
"""
import asyncio
import sys
import os
from pathlib import Path

# Add packages/api directory to path
api_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(api_dir))
os.chdir(api_dir)

from src.ai.orchestrator import (
    AIOrchestrator,
    OrchestratorError,
    generate_decision_bundle,
    demo_generate_decision_bundle
)
from config import config


async def test_basic_generation():
    """Test basic DecisionBundle generation"""
    print("=" * 60)
    print("Test 1: Basic DecisionBundle Generation")
    print("=" * 60)
    
    try:
        signals = [
            {
                "signal_id": "sig_001",
                "signal_type": "transaction",
                "timestamp": "2024-01-24T10:30:00Z",
                "value": 0.8,
                "metadata": {"amount": 1000.0}
            }
        ]
        
        bundle = await generate_decision_bundle(
            incident_id="inc_test_001",
            signals=signals
        )
        
        print(f"✅ Success!")
        print(f"Bundle ID: {bundle['bundle_id']}")
        print(f"Recommended Action: {bundle['recommendedAction']}")
        print(f"Incident Type: {bundle['incidentAnalysis']['incident_type']}")
        print(f"Severity: {bundle['incidentAnalysis']['severity']}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_with_image():
    """Test with image input (multimodal)"""
    print("\n" + "=" * 60)
    print("Test 2: DecisionBundle with Image (Multimodal)")
    print("=" * 60)
    
    try:
        import base64
        # Minimal test image (1x1 red pixel PNG)
        test_image = base64.b64encode(
            base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
        ).decode('utf-8')
        
        signals = [
            {
                "signal_id": "sig_002",
                "signal_type": "security",
                "timestamp": "2024-01-24T10:30:00Z",
                "value": 0.9
            }
        ]
        
        bundle = await generate_decision_bundle(
            incident_id="inc_test_002",
            signals=signals,
            image_base64=test_image,
            sensor={"motion_detected": True},
            location={"lat": 37.7749, "lng": -122.4194, "label": "SF"}
        )
        
        print(f"✅ Success!")
        print(f"Bundle ID: {bundle['bundle_id']}")
        print(f"Models Used: {', '.join(bundle['meta']['models_used'])}")
        print(f"Has Image: Yes")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_consensus_freeze():
    """Test consensus for freeze_donation_flow"""
    print("\n" + "=" * 60)
    print("Test 3: Consensus for Freeze Action")
    print("=" * 60)
    
    try:
        # Create signals that should trigger freeze
        signals = [
            {
                "signal_id": "sig_003",
                "signal_type": "transaction",
                "timestamp": "2024-01-24T10:30:00Z",
                "value": 0.95,
                "metadata": {
                    "amount": 100000.0,
                    "fraud_indicators": ["unusual_amount", "new_device", "unusual_time"]
                }
            }
        ]
        
        bundle = await generate_decision_bundle(
            incident_id="inc_test_003",
            signals=signals
        )
        
        print(f"✅ Success!")
        print(f"Recommended Action: {bundle['recommendedAction']}")
        print(f"Consensus Required: {bundle['consensus']['required']}")
        print(f"Models Agree: {bundle['consensus']['modelsAgree']}")
        print(f"Votes: {len(bundle['consensus']['votes'])}")
        for vote in bundle['consensus']['votes']:
            print(f"  - {vote['model']}: {vote['vote']} (confidence: {vote['confidence']})")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_schema_validation():
    """Test that output passes schema validation"""
    print("\n" + "=" * 60)
    print("Test 4: Schema Validation")
    print("=" * 60)
    
    try:
        from schemas.validator import validate_and_raise
        
        signals = [{"signal_id": "sig_004", "signal_type": "market", "timestamp": "2024-01-24T10:30:00Z", "value": 0.5}]
        bundle = await generate_decision_bundle(
            incident_id="inc_test_004",
            signals=signals
        )
        
        # Validate explicitly
        validate_and_raise(bundle, "DecisionBundleV2")
        
        print(f"✅ Schema validation passed!")
        print(f"All required fields present:")
        required = ["bundle_id", "incident_id", "timestamp", "incidentAnalysis", 
                   "recommendedAction", "consensus", "voice", "meta"]
        for field in required:
            if field in bundle:
                print(f"  ✓ {field}")
            else:
                print(f"  ✗ {field} MISSING")
                return False
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_demo_function():
    """Test the demo function"""
    print("\n" + "=" * 60)
    print("Test 5: Demo Function")
    print("=" * 60)
    
    try:
        bundle = await demo_generate_decision_bundle()
        if bundle:
            print(f"✅ Demo completed successfully!")
            return True
        else:
            print(f"❌ Demo returned None")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("AI Orchestrator Test Suite")
    print("=" * 60)
    print(f"Gemini API Key: {'Set' if config.GEMINI_API_KEY else 'NOT SET (will use mock)'}")
    print(f"OpenRouter API Key: {'Set' if config.OPENROUTER_API_KEY else 'NOT SET (will use mock)'}")
    print("=" * 60 + "\n")
    
    if not config.GEMINI_API_KEY:
        print("⚠️  WARNING: GEMINI_API_KEY not set. Multimodal tests will use mock mode.")
    if not config.OPENROUTER_API_KEY:
        print("⚠️  WARNING: OPENROUTER_API_KEY not set. Text tasks will use mock mode.")
    print()
    
    tests = [
        ("Basic Generation", test_basic_generation),
        ("With Image (Multimodal)", test_with_image),
        ("Consensus for Freeze", test_consensus_freeze),
        ("Schema Validation", test_schema_validation),
        ("Demo Function", test_demo_function),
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

