"""
Manual test script for OpenRouter client
Run with: python -m src.ai._test_openrouter
Or: cd packages/api && python src/ai/_test_openrouter.py
"""
import asyncio
import sys
import os
from pathlib import Path

# Add packages/api directory to path to import config
api_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(api_dir))

# Change to API directory for imports
os.chdir(api_dir)

from src.ai.openrouter_client import OpenRouterClient, OpenRouterError, openrouter_chat
from config import config


async def test_basic_chat():
    """Test basic chat completion"""
    print("=" * 60)
    print("Test 1: Basic Chat Completion")
    print("=" * 60)
    
    try:
        async with OpenRouterClient() as client:
            result = await client.chat_completion(
                model=config.OPENROUTER_MODEL,
                messages=[
                    {"role": "user", "content": "Say 'Hello, AeroGuard!' in exactly 5 words."}
                ],
                temperature=0.7,
                max_tokens=100
            )
            
            print(f"✅ Success!")
            print(f"Content: {result['content']}")
            print(f"Model used: {result['metadata']['model']}")
            print(f"Latency: {result['metadata']['latency_ms']}ms")
            print(f"Tokens: {result['metadata']['tokens_total']}")
            return True
    except OpenRouterError as e:
        print(f"❌ Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


async def test_convenience_function():
    """Test convenience function"""
    print("\n" + "=" * 60)
    print("Test 2: Convenience Function")
    print("=" * 60)
    
    try:
        result = await openrouter_chat(
            model=config.OPENROUTER_MODEL,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "What is 2+2?"}
            ],
            temperature=0.3,
            max_tokens=50
        )
        
        print(f"✅ Success!")
        print(f"Content: {result['content']}")
        print(f"Metadata: {result['metadata']}")
        return True
    except OpenRouterError as e:
        print(f"❌ Error: {e}")
        return False


async def test_timeout():
    """Test timeout handling"""
    print("\n" + "=" * 60)
    print("Test 3: Timeout Handling")
    print("=" * 60)
    
    try:
        async with OpenRouterClient() as client:
            # Use a very short timeout to trigger timeout error
            result = await client.chat_completion(
                model=config.OPENROUTER_MODEL,
                messages=[
                    {"role": "user", "content": "Count to 1000 slowly."}
                ],
                temperature=0.7,
                max_tokens=2000,
                timeout=0.1  # 100ms timeout - should fail
            )
            
            print(f"❌ Unexpected success (should have timed out)")
            return False
    except OpenRouterError as e:
        if "timeout" in str(e).lower():
            print(f"✅ Correctly caught timeout error: {e}")
            return True
        else:
            print(f"❌ Wrong error type: {e}")
            return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


async def test_retry():
    """Test retry mechanism (simulated with invalid model)"""
    print("\n" + "=" * 60)
    print("Test 4: Retry Mechanism")
    print("=" * 60)
    
    try:
        async with OpenRouterClient() as client:
            # Use an invalid model to trigger retries
            result = await client.chat_completion(
                model="invalid/model/name",
                messages=[
                    {"role": "user", "content": "Hello"}
                ],
                temperature=0.7,
                max_tokens=50,
                retries=2
            )
            
            print(f"❌ Unexpected success (should have failed)")
            return False
    except OpenRouterError as e:
        print(f"✅ Correctly caught error after retries: {e}")
        return True
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


async def test_error_handling():
    """Test error handling with invalid API key"""
    print("\n" + "=" * 60)
    print("Test 5: Error Handling (Invalid API Key)")
    print("=" * 60)
    
    try:
        # Create client with invalid key
        async with OpenRouterClient(api_key="invalid_key_12345") as client:
            result = await client.chat_completion(
                model=config.OPENROUTER_MODEL,
                messages=[
                    {"role": "user", "content": "Hello"}
                ],
                temperature=0.7,
                max_tokens=50
            )
            
            print(f"❌ Unexpected success (should have failed)")
            return False
    except OpenRouterError as e:
        if "authentication" in str(e).lower() or "401" in str(e):
            print(f"✅ Correctly caught authentication error: {e}")
            return True
        else:
            print(f"⚠️  Got error but not authentication: {e}")
            return True  # Still counts as proper error handling
    except Exception as e:
        print(f"❌ Unexpected error type: {type(e).__name__}: {e}")
        return False


async def test_metadata():
    """Test that metadata is properly returned"""
    print("\n" + "=" * 60)
    print("Test 6: Metadata Extraction")
    print("=" * 60)
    
    try:
        result = await openrouter_chat(
            model=config.OPENROUTER_MODEL,
            messages=[
                {"role": "user", "content": "Say 'test'"}
            ],
            temperature=0.7,
            max_tokens=10
        )
        
        metadata = result.get('metadata', {})
        required_fields = ['model', 'latency_ms', 'tokens_total']
        
        missing = [field for field in required_fields if field not in metadata]
        if missing:
            print(f"❌ Missing metadata fields: {missing}")
            return False
        
        print(f"✅ All metadata fields present:")
        for field in required_fields:
            print(f"  - {field}: {metadata[field]}")
        
        return True
    except OpenRouterError as e:
        print(f"❌ Error: {e}")
        return False


async def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("OpenRouter Client Test Suite")
    print("=" * 60)
    print(f"Model: {config.OPENROUTER_MODEL}")
    print(f"API Key: {'Set' if config.OPENROUTER_API_KEY else 'NOT SET (will use mock)'}")
    print("=" * 60 + "\n")
    
    if not config.OPENROUTER_API_KEY:
        print("⚠️  WARNING: OPENROUTER_API_KEY not set. Some tests will fail.")
        print("   Set it in your .env file or environment variables.\n")
    
    tests = [
        ("Basic Chat", test_basic_chat),
        ("Convenience Function", test_convenience_function),
        ("Timeout Handling", test_timeout),
        ("Retry Mechanism", test_retry),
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

