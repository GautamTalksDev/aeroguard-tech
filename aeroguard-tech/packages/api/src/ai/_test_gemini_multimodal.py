"""
Manual test script for Gemini multimodal triage client
Run with: python -m src.ai._test_gemini_multimodal
Or: cd packages/api && python src/ai/_test_gemini_multimodal.py
"""
import asyncio
import sys
import os
import base64
from pathlib import Path

# Add packages/api directory to path
api_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(api_dir))
os.chdir(api_dir)

from src.ai.gemini_client import (
    GeminiMultimodalClient,
    GeminiMultimodalError,
    analyze_multimodal
)
from config import config


def create_test_image_base64() -> str:
    """Create a simple test image in base64 (1x1 red pixel PNG)"""
    # Minimal PNG: 1x1 red pixel
    # This is a valid PNG that can be decoded
    png_data = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    )
    return base64.b64encode(png_data).decode('utf-8')


async def test_basic_multimodal():
    """Test basic multimodal analysis"""
    print("=" * 60)
    print("Test 1: Basic Multimodal Analysis")
    print("=" * 60)
    
    try:
        image_b64 = create_test_image_base64()
        
        result = await analyze_multimodal(
            image_base64=image_b64,
            sensor={"temperature": 25.5, "pressure": 1013.25},
            location={"lat": 37.7749, "lng": -122.4194, "label": "San Francisco"},
            timestamp="2024-01-24T10:30:00Z"
        )
        
        print(f"✅ Success!")
        print(f"Analysis:")
        print(f"  - Incident Type: {result['analysis']['incident_type']}")
        print(f"  - Severity: {result['analysis']['severity']}")
        print(f"  - Confidence: {result['analysis']['confidence']}")
        print(f"  - Explanation: {result['analysis']['explanation'][:100]}...")
        print(f"  - Supporting Factors: {len(result['analysis']['supporting_factors'])}")
        print(f"\nMetadata:")
        print(f"  - Model: {result['meta']['model']}")
        print(f"  - Prompt Version: {result['meta']['prompt_version']}")
        print(f"  - Latency: {result['meta']['latency_ms']}ms")
        return True
    except GeminiMultimodalError as e:
        print(f"❌ Error: {e}")
        if e.parse_errors:
            print(f"   Parse errors: {e.parse_errors}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_with_client():
    """Test using client directly"""
    print("\n" + "=" * 60)
    print("Test 2: Using Client Directly")
    print("=" * 60)
    
    try:
        client = GeminiMultimodalClient()
        image_b64 = create_test_image_base64()
        
        result = await client.analyze_multimodal(
            image_base64=image_b64,
            sensor={"motion_detected": True, "sound_level": 65.5},
            location={"lat": 40.7128, "lng": -74.0060, "label": "New York"},
            timestamp="2024-01-24T11:00:00Z"
        )
        
        print(f"✅ Success!")
        print(f"Incident Type: {result['analysis']['incident_type']}")
        print(f"Severity: {result['analysis']['severity']}")
        print(f"Confidence: {result['analysis']['confidence']}")
        return True
    except GeminiMultimodalError as e:
        print(f"❌ Error: {e}")
        return False


async def test_validation():
    """Test that returned analysis matches schema"""
    print("\n" + "=" * 60)
    print("Test 3: Schema Validation")
    print("=" * 60)
    
    try:
        image_b64 = create_test_image_base64()
        result = await analyze_multimodal(
            image_base64=image_b64,
            sensor={"value": 0.8},
            timestamp="2024-01-24T12:00:00Z"
        )
        
        analysis = result['analysis']
        
        # Check required fields
        required = ["incident_type", "severity", "confidence", "explanation", "supporting_factors"]
        missing = [field for field in required if field not in analysis]
        
        if missing:
            print(f"❌ Missing required fields: {missing}")
            return False
        
        # Check types and constraints
        if analysis["severity"] not in ["low", "medium", "high", "critical"]:
            print(f"❌ Invalid severity: {analysis['severity']}")
            return False
        
        if not (0 <= analysis["confidence"] <= 1):
            print(f"❌ Invalid confidence: {analysis['confidence']}")
            return False
        
        if len(analysis["explanation"]) < 10:
            print(f"❌ Explanation too short: {len(analysis['explanation'])} chars")
            return False
        
        if len(analysis["supporting_factors"]) < 1:
            print(f"❌ No supporting factors")
            return False
        
        print(f"✅ All validation checks passed!")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_minimal_input():
    """Test with minimal input (only image)"""
    print("\n" + "=" * 60)
    print("Test 4: Minimal Input (Image Only)")
    print("=" * 60)
    
    try:
        image_b64 = create_test_image_base64()
        result = await analyze_multimodal(image_base64=image_b64)
        
        print(f"✅ Success with minimal input!")
        print(f"Analysis returned: {result['analysis']['incident_type']}")
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def test_error_handling():
    """Test error handling with invalid image"""
    print("\n" + "=" * 60)
    print("Test 5: Error Handling (Invalid Image)")
    print("=" * 60)
    
    try:
        # Invalid base64
        result = await analyze_multimodal(image_base64="invalid_base64!!!")
        print(f"❌ Should have failed with invalid image")
        return False
    except GeminiMultimodalError as e:
        print(f"✅ Correctly caught error: {e}")
        return True
    except Exception as e:
        print(f"⚠️  Got error but not GeminiMultimodalError: {type(e).__name__}: {e}")
        return True  # Still counts as error handling


async def test_metadata():
    """Test that metadata is properly returned"""
    print("\n" + "=" * 60)
    print("Test 6: Metadata Extraction")
    print("=" * 60)
    
    try:
        image_b64 = create_test_image_base64()
        result = await analyze_multimodal(image_base64=image_b64)
        
        meta = result.get('meta', {})
        required_fields = ['model', 'prompt_version', 'latency_ms']
        missing = [field for field in required_fields if field not in meta]
        
        if missing:
            print(f"❌ Missing metadata fields: {missing}")
            return False
        
        print(f"✅ All metadata fields present:")
        for field in required_fields:
            print(f"  - {field}: {meta[field]}")
        
        return True
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


async def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("Gemini Multimodal Triage Client Test Suite")
    print("=" * 60)
    print(f"Model: {config.GEMINI_MODEL or 'gemini-pro-vision'}")
    print(f"API Key: {'Set' if config.GEMINI_API_KEY else 'NOT SET (will use mock)'}")
    print("=" * 60 + "\n")
    
    if not config.GEMINI_API_KEY:
        print("⚠️  WARNING: GEMINI_API_KEY not set. Tests will use mock mode.")
        print("   Set it in your .env file to test with real Gemini API.\n")
    
    tests = [
        ("Basic Multimodal", test_basic_multimodal),
        ("Using Client Directly", test_with_client),
        ("Schema Validation", test_validation),
        ("Minimal Input", test_minimal_input),
        ("Error Handling", test_error_handling),
        ("Metadata Extraction", test_metadata),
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

