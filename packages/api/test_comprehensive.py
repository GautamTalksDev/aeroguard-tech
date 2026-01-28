"""
Comprehensive test suite for all AeroGuard API endpoints
Tests all routers, services, and edge cases
"""
import pytest
from fastapi.testclient import TestClient
from main import app
import json
from typing import Dict, Any
import time

client = TestClient(app)

# Test data fixtures
TEST_DECISION = {
    "id": "test_decision_001",
    "title": "Test Decision",
    "description": "Test decision for comprehensive testing"
}

TEST_SIGNAL = {
    "signal_id": "test_signal_001",
    "signal_type": "security",
    "value": 0.75,
    "timestamp": "2024-01-01T00:00:00Z",
    "source": "test_source"
}

TEST_INCIDENT = {
    "incident_id": "test_inc_001",
    "title": "Test Security Incident",
    "description": "Test incident for comprehensive testing",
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
    "signals": [TEST_SIGNAL],
    "hypotheses": [{"description": "Potential security breach"}],
    "key_signals": ["test_signal_001"]
}

TEST_SIGNAL_INGEST = {
    "signal_id": "test_signal_ingest_001",
    "timestamp": "2024-01-01T00:00:00Z",
    "signal_type": "security",
    "value": 0.8,
    "source": "test_source",
    "metadata": {"source": "test"}
}

TEST_TRIAGE_REQUEST = {
    "request_id": "test_triage_001",
    "signals": [TEST_SIGNAL],
    "context": {
        "timeframe": "intraday",
        "domain": "security"
    },
    "options": {
        "include_counterfactuals": True
    }
}

TEST_WHATIF_REQUEST = {
    "base_decisions": [TEST_DECISION],
    "base_signals": [TEST_SIGNAL],
    "scenario_changes": {
        "signal_modifications": [
            {
                "signal_id": "test_signal_001",
                "updates": {"value": 0.9}
            }
        ]
    }
}

TEST_BADGE_REQUEST = {
    "recipient_address": "test_wallet_123",
    "badge_metadata": {
        "name": "Test Badge",
        "description": "Test badge for comprehensive testing"
    }
}

TEST_BLINK_REQUEST = {
    "action_data": {
        "type": "approve_freeze",
        "metadata": {"test": True}
    },
    "recipient": "test_wallet_123"
}


class TestHealthEndpoints:
    """Test health and root endpoints"""
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "status" in data
        assert "features" in data
    
    def test_health_endpoint(self):
        """Test health endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "services" in data
    
    def test_database_health_endpoint(self):
        """Test database health endpoint"""
        response = client.get("/health/db")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)


class TestDecisionsAPI:
    """Test Decisions API endpoints"""
    
    def test_analyze_decisions(self):
        """Test decision analysis"""
        request = {
            "decisions": [TEST_DECISION],
            "signals": [TEST_SIGNAL],
            "context": {"test": True}
        }
        response = client.post("/api/v1/decisions/analyze", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "ranked_decisions" in data or "analysis" in data
    
    def test_analyze_decisions_empty(self):
        """Test decision analysis with empty decisions"""
        request = {
            "decisions": [],
            "signals": [TEST_SIGNAL]
        }
        response = client.post("/api/v1/decisions/analyze", json=request)
        # Should handle gracefully
        assert response.status_code in [200, 400, 422]
    
    def test_get_recent_decisions(self):
        """Test getting recent decisions"""
        response = client.get("/api/v1/decisions/recent")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
    
    def test_get_decision_explanation(self):
        """Test getting decision explanation"""
        # First create a decision
        request = {
            "decisions": [TEST_DECISION],
            "signals": [TEST_SIGNAL]
        }
        analyze_response = client.post("/api/v1/decisions/analyze", json=request)
        if analyze_response.status_code == 200:
            decision_id = "test_decision_001"
            response = client.get(f"/api/v1/decisions/{decision_id}/explanation")
            # Should return 200 or 404
            assert response.status_code in [200, 404]


class TestSignalsAPI:
    """Test Signals API endpoints"""
    
    def test_create_signals(self):
        """Test creating signals"""
        request = {"signals": [TEST_SIGNAL]}
        response = client.post("/api/v1/signals/", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "signal_ids" in data or "count" in data
    
    def test_get_recent_signals(self):
        """Test getting recent signals"""
        response = client.get("/api/v1/signals/recent?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
    
    def test_vector_search_signals(self):
        """Test vector search for signals"""
        response = client.post(
            "/api/v1/signals/vector-search",
            json={"query": "security threat", "limit": 5}
        )
        assert response.status_code == 200
        data = response.json()
        assert "results" in data or "count" in data


class TestTriageAPI:
    """Test Triage API endpoints"""
    
    def test_ingest_signal(self):
        """Test signal ingestion"""
        response = client.post("/api/v1/triage/signal/ingest", json=TEST_SIGNAL_INGEST)
        assert response.status_code == 200
        data = response.json()
        assert "signal_id" in data or "status" in data
    
    def test_ingest_signal_invalid(self):
        """Test signal ingestion with invalid data"""
        invalid_signal = {"invalid": "data"}
        response = client.post("/api/v1/triage/signal/ingest", json=invalid_signal)
        # Should return validation error
        assert response.status_code in [400, 422]
    
    def test_triage_request(self):
        """Test triage request"""
        response = client.post("/api/v1/triage/triage/request", json=TEST_TRIAGE_REQUEST)
        assert response.status_code == 200
        data = response.json()
        # Should have triage response structure
        assert isinstance(data, dict)
    
    def test_triage_request_empty_signals(self):
        """Test triage request with empty signals"""
        request = {
            "signals": [],
            "context": {"timeframe": "2024-01-01"}
        }
        response = client.post("/api/v1/triage/triage/request", json=request)
        # Should handle gracefully
        assert response.status_code in [200, 400, 422]


class TestWhatIfAPI:
    """Test What-If API endpoints"""
    
    def test_analyze_whatif(self):
        """Test what-if scenario analysis"""
        response = client.post("/api/v1/whatif/analyze", json=TEST_WHATIF_REQUEST)
        assert response.status_code == 200
        data = response.json()
        assert "base_analysis" in data or "scenario_analysis" in data
    
    def test_reprioritize_decisions(self):
        """Test reprioritizing decisions"""
        request = {
            "decisions": [
                {"id": "dec1", "priority_score": 50},
                {"id": "dec2", "priority_score": 75}
            ],
            "new_weights": {
                "dec1": 1.5,
                "dec2": 0.8
            }
        }
        response = client.post("/api/v1/whatif/reprioritize", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "reprioritized_decisions" in data


class TestSolanaAPI:
    """Test Solana API endpoints"""
    
    def test_create_badge(self):
        """Test creating a badge"""
        response = client.post("/api/v1/solana/badges/create", json=TEST_BADGE_REQUEST)
        assert response.status_code == 200
        data = response.json()
        assert "badge" in data or "status" in data
    
    def test_get_badge(self):
        """Test getting a badge"""
        badge_id = "test_badge_123"
        response = client.get(f"/api/v1/solana/badges/{badge_id}")
        # Should return 200 or 404
        assert response.status_code in [200, 404]
    
    def test_verify_badge_ownership(self):
        """Test verifying badge ownership"""
        request = {
            "wallet_address": "test_wallet_123",
            "badge_id": "test_badge_123"
        }
        response = client.post("/api/v1/solana/badges/verify", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "is_owner" in data
    
    def test_create_blink(self):
        """Test creating a Blink"""
        response = client.post("/api/v1/solana/blinks/create", json=TEST_BLINK_REQUEST)
        assert response.status_code == 200
        data = response.json()
        assert "blink" in data or "status" in data
    
    def test_setup_transfer_hook(self):
        """Test setting up transfer hook"""
        request = {
            "mint_address": "test_mint_123",
            "hook_program_id": "test_program_123",
            "hook_data": {"test": True}
        }
        response = client.post("/api/v1/solana/transfer-hook/setup", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "hook" in data or "status" in data


class TestAuthAPI:
    """Test Auth API endpoints"""
    
    def test_verify_badge(self):
        """Test verifying badge"""
        request = {
            "wallet_address": "test_wallet_123"
        }
        response = client.post("/api/v1/auth/verify-badge", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "has_badge" in data or "verified" in data
    
    def test_check_action_auth(self):
        """Test checking action authorization"""
        request = {
            "wallet_address": "test_wallet_123",
            "action": "freeze"
        }
        response = client.post("/api/v1/auth/check-action-auth", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "authorized" in data or isinstance(data, dict)
    
    def test_mint_badge(self):
        """Test minting a badge"""
        request = {
            "recipient_address": "test_wallet_123",
            "badge_type": "Verified Analyst"
        }
        response = client.post("/api/v1/auth/mint-badge", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "badge" in data or "status" in data
    
    def test_get_wallet_badges(self):
        """Test getting wallet badges"""
        wallet_address = "test_wallet_123"
        response = client.get(f"/api/v1/auth/badges/{wallet_address}")
        assert response.status_code == 200
        data = response.json()
        assert "badges" in data or "badge_count" in data


class TestBlinkAPI:
    """Test Blink API endpoints"""
    
    def test_generate_blink(self):
        """Test generating a Blink"""
        request = {
            "action_type": "approve_freeze",
            "recipient": "test_wallet_123"
        }
        response = client.post("/api/v1/blink/generate", json=request)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
    
    def test_get_blink_demo(self):
        """Test getting Blink demo"""
        action_type = "approve_freeze"
        response = client.get(f"/api/v1/blink/demo/{action_type}")
        # Should return 200 or 404
        assert response.status_code in [200, 404]


class TestAnalystAPI:
    """Test Analyst API endpoints"""
    
    def test_analyst_decide(self):
        """Test analyst decision"""
        request = {
            "action": "investigate",
            "incident_id": "test_inc_001",
            "wallet_address": "test_wallet_123",
            "rationale": "Test rationale"
        }
        response = client.post("/api/v1/analyst/decide", json=request)
        assert response.status_code == 200
        data = response.json()
        assert "success" in data or "decision" in data
    
    def test_analyst_decide_invalid_action(self):
        """Test analyst decision with invalid action"""
        request = {
            "action": "invalid_action",
            "incident_id": "test_inc_001",
            "wallet_address": "test_wallet_123"
        }
        response = client.post("/api/v1/analyst/decide", json=request)
        assert response.status_code == 400
    
    def test_freeze_flow(self):
        """Test freeze flow"""
        request = {
            "action": "freeze",
            "wallet_address": "test_wallet_123",
            "reason": "Test freeze reason",
            "incident_id": "test_inc_001"
        }
        response = client.post("/api/v1/analyst/freeze-flow", json=request)
        # May require badge, so could be 200 or 403
        assert response.status_code in [200, 403]


class TestAuditAPI:
    """Test Audit API endpoints"""
    
    def test_get_audit_records(self):
        """Test getting audit records"""
        response = client.get("/api/v1/audit/records?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "records" in data
        assert "count" in data
    
    def test_get_audit_records_with_filters(self):
        """Test getting audit records with filters"""
        response = client.get(
            "/api/v1/audit/records?limit=10&action_type=signal_ingest&wallet_address=test_wallet"
        )
        assert response.status_code == 200
        data = response.json()
        assert "records" in data
    
    def test_get_audit_record_by_id(self):
        """Test getting audit record by ID"""
        audit_id = "test_audit_123"
        response = client.get(f"/api/v1/audit/records/{audit_id}")
        # Should return 200 or 404
        assert response.status_code in [200, 404]


class TestIncidentsAPI:
    """Test Incidents API endpoints (comprehensive)"""
    
    def test_list_incidents(self):
        """Test listing incidents"""
        response = client.get("/api/v1/incidents?limit=10")
        assert response.status_code == 200
        data = response.json()
        assert "incidents" in data
        assert "count" in data
    
    def test_list_incidents_with_filters(self):
        """Test listing incidents with filters"""
        response = client.get("/api/v1/incidents?severity=high&status=new&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert "incidents" in data
    
    def test_get_incident(self):
        """Test getting a specific incident"""
        incident_id = "test_inc_001"
        response = client.get(f"/api/v1/incidents/{incident_id}")
        # Should return 200 or 404
        assert response.status_code in [200, 404]
    
    def test_update_incident_status(self):
        """Test updating incident status"""
        incident_id = "test_inc_001"
        response = client.patch(
            f"/api/v1/incidents/{incident_id}/status",
            json={"status": "triaging"}
        )
        # Should return 200 or 404
        assert response.status_code in [200, 404]
    
    def test_update_incident_status_invalid(self):
        """Test updating incident status with invalid value"""
        incident_id = "test_inc_001"
        response = client.patch(
            f"/api/v1/incidents/{incident_id}/status",
            json={"status": "invalid_status"}
        )
        assert response.status_code == 400
    
    def test_get_similar_incidents(self):
        """Test getting similar incidents"""
        incident_id = "test_inc_001"
        response = client.get(f"/api/v1/incidents/{incident_id}/similar?k=5")
        # Should return 200 or 404
        assert response.status_code in [200, 404]


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_invalid_json(self):
        """Test with invalid JSON"""
        response = client.post(
            "/api/v1/decisions/analyze",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_missing_required_fields(self):
        """Test with missing required fields"""
        response = client.post("/api/v1/decisions/analyze", json={})
        assert response.status_code == 422
    
    def test_invalid_limit_values(self):
        """Test with invalid limit values"""
        # Negative limit
        response = client.get("/api/v1/incidents?limit=-1")
        assert response.status_code == 422
        
        # Zero limit
        response = client.get("/api/v1/incidents?limit=0")
        assert response.status_code == 422
        
        # Too large limit
        response = client.get("/api/v1/incidents?limit=10000")
        assert response.status_code == 422
    
    def test_invalid_status_values(self):
        """Test with invalid status values"""
        response = client.patch(
            "/api/v1/incidents/test_123/status",
            json={"status": "completely_invalid_status"}
        )
        assert response.status_code == 400
    
    def test_nonexistent_endpoints(self):
        """Test nonexistent endpoints"""
        response = client.get("/api/v1/nonexistent")
        assert response.status_code == 404
        
        response = client.post("/api/v1/invalid/endpoint", json={})
        assert response.status_code == 404


class TestSeedAPI:
    """Test Seed API endpoints"""
    
    def test_seed_incidents(self):
        """Test seeding incidents"""
        response = client.post("/api/v1/seed/incidents")
        assert response.status_code == 200
        data = response.json()
        assert "success" in data
        assert "incidents_seeded" in data


class TestConcurrency:
    """Test concurrent requests"""
    
    def test_concurrent_requests(self):
        """Test handling multiple concurrent requests"""
        import concurrent.futures
        
        def make_request():
            return client.get("/api/v1/incidents?limit=5")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]
        
        # All requests should succeed
        assert all(r.status_code == 200 for r in results)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

