"""
Quick verification script to check all test suites
"""
import subprocess
import sys
import time

def run_test_suite(name, test_file):
    """Run a test suite and return results"""
    print(f"\n{'='*60}")
    print(f"Running {name}...")
    print(f"{'='*60}")
    
    start_time = time.time()
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", test_file, "-v", "--tb=line", "-p", "no:anchorpy"],
            capture_output=True,
            text=True,
            timeout=120  # 2 minute timeout per suite
        )
        elapsed = time.time() - start_time
        
        # Extract pass/fail count
        output = result.stdout + result.stderr
        passed = output.count(" PASSED")
        failed = output.count(" FAILED")
        error = output.count(" ERROR")
        
        print(f"[OK] Completed in {elapsed:.1f}s")
        print(f"  Passed: {passed}, Failed: {failed}, Errors: {error}")
        
        if result.returncode == 0:
            print(f"[PASS] {name}: ALL TESTS PASSED")
            return True, passed, failed
        else:
            print(f"[FAIL] {name}: SOME TESTS FAILED")
            return False, passed, failed
    except subprocess.TimeoutExpired:
        print(f"[FAIL] {name}: TIMEOUT (took > 2 minutes)")
        return False, 0, 0
    except Exception as e:
        print(f"[ERROR] {name}: ERROR - {e}")
        return False, 0, 0

def main():
    print("\n" + "="*60)
    print("AeroGuard API - Comprehensive Test Verification")
    print("="*60)
    
    test_suites = [
        ("Simple API Tests", "test_api_simple.py"),
        ("Service Layer Tests", "test_services.py"),
        ("Comprehensive API Tests", "test_comprehensive.py"),
        ("Incidents API Tests", "test_incidents_api.py"),
    ]
    
    results = []
    total_passed = 0
    total_failed = 0
    
    for name, test_file in test_suites:
        success, passed, failed = run_test_suite(name, test_file)
        results.append((name, success, passed, failed))
        total_passed += passed
        total_failed += failed
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    for name, success, passed, failed in results:
        status = "[PASS]" if success else "[FAIL]"
        print(f"{status}: {name} ({passed} passed, {failed} failed)")
    
    print(f"\nTotal: {total_passed} passed, {total_failed} failed")
    
    if total_failed == 0:
        print("\n[SUCCESS] ALL TESTS PASSING! Everything is working correctly.")
        return 0
    else:
        print(f"\n[WARNING] {total_failed} test(s) failed. Please review above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

