"""
Simple API tests without pytest dependencies
"""
import sys
import json
from fastapi.testclient import TestClient

try:
    from main import app
    client = TestClient(app)
except Exception as e:
    print(f"Error importing app: {e}")
    sys.exit(1)

def test_list_incidents():
    """Test listing incidents"""
    print("Testing GET /api/v1/incidents...")
    response = client.get("/api/v1/incidents?limit=5")
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  [OK] Response has 'incidents': {'incidents' in data}")
        print(f"  [OK] Response has 'count': {'count' in data}")
        print(f"  [OK] Incidents returned: {len(data.get('incidents', []))}")
        return True
    else:
        print(f"  [ERROR] Error: {response.text}")
        return False

def test_list_with_filters():
    """Test listing with filters"""
    print("\nTesting GET /api/v1/incidents with filters...")
    response = client.get("/api/v1/incidents?severity=high&status=new&limit=10")
    print(f"  Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  [OK] Filtered incidents: {len(data.get('incidents', []))}")
        return True
    else:
        print(f"  [ERROR] Error: {response.text}")
        return False

def test_update_status_invalid():
    """Test updating status with invalid value"""
    print("\nTesting PATCH /api/v1/incidents/{id}/status with invalid status...")
    response = client.patch(
        "/api/v1/incidents/test_123/status",
        json={"status": "invalid_status"}
    )
    print(f"  Status: {response.status_code}")
    if response.status_code == 400:
        print("  [OK] Correctly rejected invalid status")
        return True
    else:
        print(f"  [ERROR] Unexpected response: {response.text}")
        return False

def test_update_status_not_found():
    """Test updating status of non-existent incident"""
    print("\nTesting PATCH /api/v1/incidents/{id}/status with non-existent ID...")
    response = client.patch(
        "/api/v1/incidents/nonexistent_12345/status",
        json={"status": "resolved"}
    )
    print(f"  Status: {response.status_code}")
    if response.status_code == 404:
        print("  [OK] Correctly returned 404 for non-existent incident")
        return True
    else:
        print(f"  [ERROR] Unexpected response: {response.text}")
        return False

def test_get_incident_not_found():
    """Test getting non-existent incident"""
    print("\nTesting GET /api/v1/incidents/{id} with non-existent ID...")
    response = client.get("/api/v1/incidents/nonexistent_12345")
    print(f"  Status: {response.status_code}")
    if response.status_code == 404:
        print("  [OK] Correctly returned 404")
        return True
    else:
        print(f"  [ERROR] Unexpected response: {response.text}")
        return False

def test_response_formats():
    """Test response format consistency"""
    print("\nTesting response formats...")
    response = client.get("/api/v1/incidents?limit=1")
    if response.status_code == 200:
        data = response.json()
        required_keys = ["incidents", "count", "limit", "sort_by", "order"]
        all_present = all(key in data for key in required_keys)
        print(f"  [OK] All required keys present: {all_present}")
        if not all_present:
            print(f"  Missing keys: {[k for k in required_keys if k not in data]}")
        return all_present
    return False

if __name__ == "__main__":
    print("=" * 60)
    print("API Endpoint Tests")
    print("=" * 60)
    
    results = []
    results.append(("List Incidents", test_list_incidents()))
    results.append(("List with Filters", test_list_with_filters()))
    results.append(("Invalid Status", test_update_status_invalid()))
    results.append(("Not Found (Update)", test_update_status_not_found()))
    results.append(("Not Found (Get)", test_get_incident_not_found()))
    results.append(("Response Formats", test_response_formats()))
    
    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status}: {name}")
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed!")
        sys.exit(0)
    else:
        print(f"\n[ERROR] {total - passed} test(s) failed")
        sys.exit(1)

