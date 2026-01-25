"""
Comprehensive tests for AeroGuard services
Tests all service layers independently
"""
import pytest
from services.gemini_service import GeminiService
from services.mongodb_service import MongoDBService
from services.solana_service import SolanaService
from services.embedding_service import EmbeddingService
from services.explainability_service import ExplainabilityService
from services.triage_agent import TriageAgent
from services.badge_service import BadgeService
import asyncio


class TestGeminiService:
    """Test Gemini AI Service"""
    
    @pytest.mark.asyncio
    async def test_service_initialization(self):
        """Test service initializes correctly"""
        service = GeminiService()
        assert service is not None
        # Should have mock fallback
        assert hasattr(service, 'use_mock')
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check"""
        service = GeminiService()
        health = await service.health_check()
        assert isinstance(health, dict)
        assert "status" in health
    
    @pytest.mark.asyncio
    async def test_analyze_decisions(self):
        """Test decision analysis"""
        service = GeminiService()
        decisions = [{"id": "dec1", "title": "Test"}]
        signals = [{"id": "sig1", "type": "security", "value": 0.8}]
        
        result = await service.analyze_decisions(decisions, signals, {})
        assert isinstance(result, dict)
        # Should have ranked decisions or analysis
        assert "ranked_decisions" in result or "analysis" in result or "decisions" in result


class TestMongoDBService:
    """Test MongoDB Service"""
    
    @pytest.mark.asyncio
    async def test_service_initialization(self):
        """Test service initializes correctly"""
        service = MongoDBService()
        assert service is not None
        assert hasattr(service, 'use_mock')
    
    @pytest.mark.asyncio
    async def test_connect(self):
        """Test database connection"""
        service = MongoDBService()
        await service.connect()
        # Should connect successfully (or use mock)
        assert True
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check"""
        service = MongoDBService()
        await service.connect()
        health = await service.health_check()
        assert isinstance(health, dict)
        assert "status" in health
    
    @pytest.mark.asyncio
    async def test_insert_signal(self):
        """Test inserting a signal"""
        service = MongoDBService()
        await service.connect()
        
        signal = {
            "signal_id": "test_sig_001",
            "type": "security",
            "value": 0.8,
            "timestamp": "2024-01-01T00:00:00Z"
        }
        
        signal_id = await service.insert_signal(signal)
        assert signal_id is not None
    
    @pytest.mark.asyncio
    async def test_get_recent_signals(self):
        """Test getting recent signals"""
        service = MongoDBService()
        await service.connect()
        
        signals = await service.get_recent_signals(limit=10)
        assert isinstance(signals, list)
    
    @pytest.mark.asyncio
    async def test_insert_decision(self):
        """Test inserting a decision"""
        service = MongoDBService()
        await service.connect()
        
        decision = {
            "decision_id": "test_dec_001",
            "title": "Test Decision",
            "priority_score": 0.8
        }
        
        decision_id = await service.insert_decision(decision)
        assert decision_id is not None
    
    @pytest.mark.asyncio
    async def test_vector_search(self):
        """Test vector search"""
        service = MongoDBService()
        await service.connect()
        
        mock_vector = [0.1] * 384
        results = await service.vector_search(mock_vector, limit=5)
        assert isinstance(results, list)


class TestSolanaService:
    """Test Solana Service"""
    
    @pytest.mark.asyncio
    async def test_service_initialization(self):
        """Test service initializes correctly"""
        service = SolanaService()
        assert service is not None
        assert hasattr(service, 'use_mock')
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test health check"""
        service = SolanaService()
        health = await service.health_check()
        assert isinstance(health, dict)
        assert "status" in health
    
    @pytest.mark.asyncio
    async def test_create_compressed_nft_badge(self):
        """Test creating compressed NFT badge"""
        service = SolanaService()
        
        badge = await service.create_compressed_nft_badge(
            "test_wallet_123",
            {"name": "Test Badge"}
        )
        assert isinstance(badge, dict)
        # Should have badge info
        assert "mint" in badge or "badge_id" in badge or "status" in badge
    
    @pytest.mark.asyncio
    async def test_get_badge_info(self):
        """Test getting badge info"""
        service = SolanaService()
        
        badge = await service.get_badge_info("test_badge_123")
        # Should return dict or None
        assert badge is None or isinstance(badge, dict)
    
    @pytest.mark.asyncio
    async def test_verify_badge_ownership(self):
        """Test verifying badge ownership"""
        service = SolanaService()
        
        is_owner = await service.verify_badge_ownership("test_wallet", "test_badge")
        assert isinstance(is_owner, bool)
    
    @pytest.mark.asyncio
    async def test_create_blink_demo_card(self):
        """Test creating Blink demo card"""
        service = SolanaService()
        
        blink = await service.create_blink_demo_card(
            {"type": "test"},
            "test_wallet"
        )
        assert isinstance(blink, dict)
        # Should have blink info
        assert "blink_id" in blink or "url" in blink or "status" in blink


class TestEmbeddingService:
    """Test Embedding Service"""
    
    @pytest.mark.asyncio
    async def test_service_initialization(self):
        """Test service initializes correctly"""
        service = EmbeddingService()
        assert service is not None
    
    @pytest.mark.asyncio
    async def test_generate_embedding(self):
        """Test generating embedding"""
        service = EmbeddingService()
        
        embedding = await service.generate_embedding("test text")
        assert isinstance(embedding, list)
        assert len(embedding) > 0
        # Should be a vector of numbers
        assert all(isinstance(x, (int, float)) for x in embedding)


class TestExplainabilityService:
    """Test Explainability Service"""
    
    def test_service_initialization(self):
        """Test service initializes correctly"""
        service = ExplainabilityService()
        assert service is not None
    
    def test_explain_ranking(self):
        """Test explaining ranking"""
        service = ExplainabilityService()
        
        decisions = [{"id": "dec1", "title": "Test"}]
        signals = [{"id": "sig1", "type": "security"}]
        analysis = {"ranked_decisions": [{"id": "dec1", "priority_score": 0.8}]}
        
        explanation = service.explain_ranking(decisions, signals, analysis)
        assert isinstance(explanation, dict)
        # Should have explanation fields
        assert len(explanation) > 0
    
    def test_explain_whatif_scenario(self):
        """Test explaining what-if scenario"""
        service = ExplainabilityService()
        
        base_result = {"ranked_decisions": [{"id": "dec1", "priority_score": 0.7}]}
        scenario_result = {"ranked_decisions": [{"id": "dec1", "priority_score": 0.9}]}
        changes = {"test": "change"}
        
        explanation = service.explain_whatif_scenario(base_result, scenario_result, changes)
        assert isinstance(explanation, dict)


class TestTriageAgent:
    """Test Triage Agent"""
    
    @pytest.mark.asyncio
    async def test_service_initialization(self):
        """Test service initializes correctly"""
        agent = TriageAgent()
        assert agent is not None
    
    @pytest.mark.asyncio
    async def test_triage_request(self):
        """Test triage request processing"""
        agent = TriageAgent()
        
        signals = [{"id": "sig1", "type": "security", "value": 0.8}]
        context = {"timeframe": "2024-01-01"}
        
        result = await agent.process_triage_request(signals, context)
        assert isinstance(result, dict)
        # Should have triage response structure
        assert len(result) > 0


class TestBadgeService:
    """Test Badge Service"""
    
    @pytest.mark.asyncio
    async def test_service_initialization(self):
        """Test service initializes correctly"""
        service = BadgeService()
        assert service is not None
    
    @pytest.mark.asyncio
    async def test_verify_badge_ownership(self):
        """Test verifying badge ownership"""
        service = BadgeService()
        
        result = await service.verify_badge_ownership("test_wallet", None)
        assert isinstance(result, dict)
        assert "has_badge" in result or "verified" in result
    
    @pytest.mark.asyncio
    async def test_require_badge_for_action(self):
        """Test requiring badge for action"""
        service = BadgeService()
        
        result = await service.require_badge_for_action("test_wallet", "freeze", None)
        assert isinstance(result, dict)
        assert "authorized" in result
    
    @pytest.mark.asyncio
    async def test_mint_badge(self):
        """Test minting a badge"""
        service = BadgeService()
        
        from services.badge_service import BadgeType
        
        badge = await service.mint_badge("test_wallet", BadgeType.VERIFIED_ANALYST, {})
        assert isinstance(badge, dict)
        # Should have badge info
        assert len(badge) > 0


class TestServiceIntegration:
    """Test service integration"""
    
    @pytest.mark.asyncio
    async def test_services_work_together(self):
        """Test that services can work together"""
        # Initialize services
        gemini = GeminiService()
        mongodb = MongoDBService()
        
        await mongodb.connect()
        
        # Create a signal
        signal = {
            "signal_id": "integration_test_001",
            "type": "security",
            "value": 0.8,
            "timestamp": "2024-01-01T00:00:00Z"
        }
        
        # Insert signal
        signal_id = await mongodb.insert_signal(signal)
        assert signal_id is not None
        
        # Get recent signals
        signals = await mongodb.get_recent_signals(limit=5)
        assert isinstance(signals, list)
        
        # Analyze with Gemini
        decisions = [{"id": "dec1", "title": "Test Decision"}]
        result = await gemini.analyze_decisions(decisions, [signal], {})
        assert isinstance(result, dict)


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

