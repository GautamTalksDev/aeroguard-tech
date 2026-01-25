"""
Comprehensive tests for Incidents API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from main import app
import json

client = TestClient(app)

# Test data
TEST_INCIDENT = {
    "incident_id": "test_inc_001",
    "title": "Test Security Breach",
    "description": "Test incident for API testing",
    "priority_score": 0.85,
    "conflict_score": 0.3,
    "confidence": 0.9,
    "severity": "high",
    "status": "new",
    "location": {
        "lat": 37.7749,
        "lng": -122.4194,
        "label": "San Francisco, CA"
    },
    "signals": [
        {"signal_id": "sig_001", "type": "security", "value": 0.8}
    ],
    "hypotheses": [
        {"description": "Potential security breach"}
    ],
    "key_signals": ["sig_001"]
}


class TestIncidentsAPI:
    """Test suite for Incidents API endpoints"""

    def test_list_incidents_basic(self):
        """Test basic incident listing"""
        response = client.get("/api/v1/incidents")
        assert response.status_code == 200
        data = response.json()
        assert "incidents" in data
        assert "count" in data
        assert "limit" in data
        assert isinstance(data["incidents"], list)

    def test_list_incidents_with_limit(self):
        """Test incident listing with limit parameter"""
        response = client.get("/api/v1/incidents?limit=5")
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 5
        assert len(data["incidents"]) <= 5

    def test_list_incidents_with_sorting(self):
        """Test incident listing with sorting"""
        response = client.get("/api/v1/incidents?sort_by=priority_score&order=desc")
        assert response.status_code == 200
        data = response.json()
        assert data["sort_by"] == "priority_score"
        assert data["order"] == "desc"

    def test_list_incidents_with_severity_filter(self):
        """Test incident listing with severity filter"""
        response = client.get("/api/v1/incidents?severity=high")
        assert response.status_code == 200
        data = response.json()
        # All returned incidents should have severity=high (if any exist)
        for incident in data["incidents"]:
            assert incident.get("severity") == "high"

    def test_list_incidents_with_status_filter(self):
        """Test incident listing with status filter"""
        response = client.get("/api/v1/incidents?status=new")
        assert response.status_code == 200
        data = response.json()
        # All returned incidents should have status=new (if any exist)
        for incident in data["incidents"]:
            assert incident.get("status") == "new"

    def test_list_incidents_combined_filters(self):
        """Test incident listing with multiple filters"""
        response = client.get("/api/v1/incidents?severity=high&status=new&limit=10")
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 10
        for incident in data["incidents"]:
            assert incident.get("severity") == "high"
            assert incident.get("status") == "new"

    def test_get_incident_not_found(self):
        """Test getting non-existent incident"""
        response = client.get("/api/v1/incidents/nonexistent_incident_12345")
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    def test_update_incident_status_valid(self):
        """Test updating incident status with valid status"""
        # First, create an incident
        create_response = client.post("/api/v1/incidents", json=TEST_INCIDENT)
        if create_response.status_code == 200:
            incident_id = create_response.json().get("incident_id", TEST_INCIDENT["incident_id"])
            
            # Update status
            response = client.patch(
                f"/api/v1/incidents/{incident_id}/status",
                json={"status": "triaging"}
            )
            assert response.status_code == 200
            data = response.json()
            assert "incident" in data
            assert data["incident"]["status"] == "triaging"

    def test_update_incident_status_invalid(self):
        """Test updating incident status with invalid status"""
        response = client.patch(
            "/api/v1/incidents/test_inc_001/status",
            json={"status": "invalid_status"}
        )
        assert response.status_code == 400
        data = response.json()
        assert "detail" in data
        assert "Invalid status" in data["detail"]

    def test_update_incident_status_not_found(self):
        """Test updating status of non-existent incident"""
        response = client.patch(
            "/api/v1/incidents/nonexistent_incident_12345/status",
            json={"status": "resolved"}
        )
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data

    def test_update_incident_status_all_valid_statuses(self):
        """Test all valid status values"""
        valid_statuses = ["new", "triaging", "dispatched", "resolved", "flagged"]
        
        # Create an incident first
        create_response = client.post("/api/v1/incidents", json=TEST_INCIDENT)
        if create_response.status_code == 200:
            incident_id = create_response.json().get("incident_id", TEST_INCIDENT["incident_id"])
            
            for status in valid_statuses:
                response = client.patch(
                    f"/api/v1/incidents/{incident_id}/status",
                    json={"status": status}
                )
                assert response.status_code == 200, f"Status {status} should be valid"
                data = response.json()
                assert data["incident"]["status"] == status

    def test_get_similar_incidents(self):
        """Test getting similar incidents"""
        # Create an incident first
        create_response = client.post("/api/v1/incidents", json=TEST_INCIDENT)
        if create_response.status_code == 200:
            incident_id = create_response.json().get("incident_id", TEST_INCIDENT["incident_id"])
            
            response = client.get(f"/api/v1/incidents/{incident_id}/similar?k=5")
            assert response.status_code == 200
            data = response.json()
            assert "similar_incidents" in data
            assert isinstance(data["similar_incidents"], list)

    def test_api_response_formats(self):
        """Test that API responses match expected formats"""
        # Test list endpoint format
        list_response = client.get("/api/v1/incidents?limit=1")
        assert list_response.status_code == 200
        list_data = list_response.json()
        assert "incidents" in list_data
        assert "count" in list_data
        assert "limit" in list_data
        assert "sort_by" in list_data
        assert "order" in list_data

    def test_error_handling(self):
        """Test error handling for various edge cases"""
        # Invalid limit
        response = client.get("/api/v1/incidents?limit=0")
        assert response.status_code == 422  # Validation error
        
        # Invalid limit (too high)
        response = client.get("/api/v1/incidents?limit=10000")
        assert response.status_code == 422  # Validation error
        
        # Missing status in update
        response = client.patch(
            "/api/v1/incidents/test_inc_001/status",
            json={}
        )
        assert response.status_code == 422  # Validation error


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

