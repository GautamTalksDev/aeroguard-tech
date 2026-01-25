"""
Badge Service - Handles compressed NFT badge minting and verification
"""
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from enum import Enum

class BadgeType(str, Enum):
    VERIFIED_ANALYST = "Verified Analyst"
    VERIFIED_RESPONDER = "Verified Responder"

class BadgeService:
    def __init__(self):
        self.use_mock = os.getenv("SOLANA_MOCK", "true").lower() == "true"
        self.use_mock_solana = os.getenv("USE_MOCK_SOLANA", "true").lower() == "true"
        
        # Mock badge storage (in real implementation, this would be on-chain)
        self._mock_badges: Dict[str, Dict[str, Any]] = {}
        self._mock_ownership: Dict[str, List[str]] = {}  # wallet -> [badge_ids]
        
        # Initialize with some demo badges if in mock mode
        if self.use_mock:
            self._initialize_mock_badges()
    
    def _initialize_mock_badges(self):
        """Initialize mock badges for demo"""
        # Create some demo badges
        demo_badges = [
            {
                "badge_id": "badge_analyst_001",
                "badge_type": BadgeType.VERIFIED_ANALYST.value,
                "recipient": "DemoAnalyst1111111111111111111111111",
                "mint": "MockMintAnalyst1111111111111111111111111",
                "created_at": datetime.utcnow().isoformat()
            },
            {
                "badge_id": "badge_responder_001",
                "badge_type": BadgeType.VERIFIED_RESPONDER.value,
                "recipient": "DemoResponder1111111111111111111111111",
                "mint": "MockMintResponder1111111111111111111111111",
                "created_at": datetime.utcnow().isoformat()
            }
        ]
        
        for badge in demo_badges:
            self._mock_badges[badge["badge_id"]] = badge
            wallet = badge["recipient"]
            if wallet not in self._mock_ownership:
                self._mock_ownership[wallet] = []
            self._mock_ownership[wallet].append(badge["badge_id"])
    
    async def mint_badge(
        self,
        recipient_address: str,
        badge_type: BadgeType,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Mint a compressed NFT badge
        
        Args:
            recipient_address: Solana wallet address
            badge_type: BadgeType enum value
            metadata: Optional additional metadata
        
        Returns:
            Badge information dictionary
        """
        if badge_type not in [BadgeType.VERIFIED_ANALYST, BadgeType.VERIFIED_RESPONDER]:
            raise ValueError(f"Invalid badge type: {badge_type}")
        
        if self.use_mock or self.use_mock_solana:
            return self._mint_badge_mock(recipient_address, badge_type, metadata)
        
        # Real implementation would use:
        # - Metaplex Bubblegum for compressed NFTs
        # - Token Extensions
        # - SPL Token program
        return self._mint_badge_mock(recipient_address, badge_type, metadata)
    
    def _mint_badge_mock(
        self,
        recipient_address: str,
        badge_type: BadgeType,
        metadata: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Mock badge minting"""
        badge_id = f"badge_{badge_type.value.lower().replace(' ', '_')}_{int(datetime.utcnow().timestamp())}"
        
        badge = {
            "badge_id": badge_id,
            "badge_type": badge_type.value,
            "recipient": recipient_address,
            "mint": f"MockMint_{badge_id}",
            "compressed": True,
            "metadata": metadata or {},
            "created_at": datetime.utcnow().isoformat(),
            "status": "minted",
            "transaction_signature": f"mock_tx_{badge_id}",
            "tree_address": f"mock_tree_{badge_id}",
            "mock": True
        }
        
        # Store badge
        self._mock_badges[badge_id] = badge
        
        # Update ownership
        if recipient_address not in self._mock_ownership:
            self._mock_ownership[recipient_address] = []
        self._mock_ownership[recipient_address].append(badge_id)
        
        return badge
    
    async def verify_badge_ownership(
        self,
        wallet_address: str,
        badge_type: Optional[BadgeType] = None
    ) -> Dict[str, Any]:
        """
        Verify if wallet owns a badge
        
        Args:
            wallet_address: Solana wallet address to check
            badge_type: Optional specific badge type to check
        
        Returns:
            Verification result dictionary
        """
        if self.use_mock or self.use_mock_solana:
            return self._verify_badge_mock(wallet_address, badge_type)
        
        # Real implementation would query on-chain data
        return self._verify_badge_mock(wallet_address, badge_type)
    
    def _verify_badge_mock(
        self,
        wallet_address: str,
        badge_type: Optional[BadgeType]
    ) -> Dict[str, Any]:
        """Mock badge verification"""
        owned_badge_ids = self._mock_ownership.get(wallet_address, [])
        owned_badges = [self._mock_badges[bid] for bid in owned_badge_ids if bid in self._mock_badges]
        
        # Filter by badge type if specified
        if badge_type:
            owned_badges = [b for b in owned_badges if b["badge_type"] == badge_type.value]
        
        has_badge = len(owned_badges) > 0
        badge_types_owned = list(set(b["badge_type"] for b in owned_badges))
        
        result = {
            "wallet_address": wallet_address,
            "has_badge": has_badge,
            "badge_type_required": badge_type.value if badge_type else None,
            "badge_types_owned": badge_types_owned,
            "badges": owned_badges,
            "verified": has_badge and (badge_type is None or badge_type.value in badge_types_owned),
            "mock": True,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return result
    
    async def require_badge_for_action(
        self,
        wallet_address: str,
        action: str,
        badge_type: Optional[BadgeType] = None
    ) -> Dict[str, Any]:
        """
        Check if wallet has required badge for an action
        
        Args:
            wallet_address: Wallet to check
            action: Action name (e.g., "freeze", "escalate")
            badge_type: Required badge type (None = any badge)
        
        Returns:
            Authorization result
        """
        # Map actions to required badge types
        action_badge_map = {
            "freeze": BadgeType.VERIFIED_ANALYST,
            "escalate": BadgeType.VERIFIED_ANALYST,
            "respond": BadgeType.VERIFIED_RESPONDER,
            "analyze": BadgeType.VERIFIED_ANALYST
        }
        
        required_badge = badge_type or action_badge_map.get(action)
        
        if not required_badge:
            # Action doesn't require a badge
            return {
                "authorized": True,
                "action": action,
                "wallet": wallet_address,
                "reason": "Action does not require badge",
                "timestamp": datetime.utcnow().isoformat()
            }
        
        verification = await self.verify_badge_ownership(wallet_address, required_badge)
        
        return {
            "authorized": verification["verified"],
            "action": action,
            "wallet": wallet_address,
            "required_badge": required_badge.value,
            "has_badge": verification["has_badge"],
            "badge_types_owned": verification["badge_types_owned"],
            "reason": "Badge verified" if verification["verified"] else f"Missing required badge: {required_badge.value}",
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def get_badge_info(self, badge_id: str) -> Optional[Dict[str, Any]]:
        """Get badge information by ID"""
        return self._mock_badges.get(badge_id)
    
    def list_badges_by_wallet(self, wallet_address: str) -> List[Dict[str, Any]]:
        """List all badges owned by a wallet"""
        owned_badge_ids = self._mock_ownership.get(wallet_address, [])
        return [self._mock_badges[bid] for bid in owned_badge_ids if bid in self._mock_badges]

