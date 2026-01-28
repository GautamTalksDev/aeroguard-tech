"""
Solana Service with Token Extensions Transfer Hook, Compressed NFT Badge, and Blink Demo Card
"""
import os
from typing import Dict, List, Any, Optional, TYPE_CHECKING
from datetime import datetime

# Optional imports for real Solana functionality (not needed in mock mode)
if TYPE_CHECKING:
    from solders.keypair import Keypair

try:
    from solana.rpc.async_api import AsyncClient
    SOLANA_AVAILABLE = True
except ImportError:
    SOLANA_AVAILABLE = False
    AsyncClient = None

class SolanaService:
    def __init__(self):
<<<<<<< HEAD
        from core.config import config
        self.rpc_url = config.SOLANA_RPC_URL
        self.network = config.SOLANA_NETWORK
        self.use_mock = not config.should_use_real_solana()
=======
        self.rpc_url = os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
        self.network = os.getenv("SOLANA_NETWORK", "mainnet-beta")
        self.use_mock = os.getenv("USE_MOCK_SOLANA", "true").lower() == "true"
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        if not self.use_mock and SOLANA_AVAILABLE:
            try:
                self.client = AsyncClient(self.rpc_url)
            except Exception as e:
                print(f"Solana client error, using mock: {e}")
                self.use_mock = True
                self.client = None
        else:
            self.use_mock = True  # Default to mock if Solana not available
            self.client = None
        
        # Mock data
        self._mock_badges = {}
        self._mock_transactions = []
    
    async def health_check(self) -> Dict[str, Any]:
<<<<<<< HEAD
        """Health check that never hangs - strict timeout"""
        import asyncio
        
        if self.use_mock:
            return {"status": "mock", "available": True}
        
        if not self.client:
            return {"status": "not_connected", "available": False}
        
        try:
            # Strict 2s timeout for health check
            version = await asyncio.wait_for(
                self.client.get_version(),
                timeout=2.0
            )
            return {"status": "connected", "available": True, "version": str(version)}
        except asyncio.TimeoutError:
            return {"status": "timeout", "available": False, "error": "Connection timeout"}
=======
        if self.use_mock:
            return {"status": "mock", "available": True}
        
        try:
            version = await self.client.get_version()
            return {"status": "connected", "available": True, "version": str(version)}
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        except Exception as e:
            return {"status": "error", "available": False, "error": str(e)}
    
    async def create_compressed_nft_badge(
        self,
        recipient_address: str,
        badge_metadata: Dict[str, Any],
        authority_keypair: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Create compressed NFT badge using Token Extensions
        Mock implementation for demo reliability
        """
        if self.use_mock:
            badge_id = f"badge_{datetime.utcnow().timestamp()}"
            badge = {
                "badge_id": badge_id,
                "recipient": recipient_address,
                "metadata": badge_metadata,
                "mint": f"mock_mint_{badge_id}",
                "compressed": True,
                "created_at": datetime.utcnow().isoformat(),
                "status": "minted",
                "transaction_signature": f"mock_tx_{badge_id}",
                "tree_address": f"mock_tree_{badge_id}"
            }
            self._mock_badges[badge_id] = badge
            return badge
        
        try:
            # Real implementation would use:
            # - Metaplex Bubblegum for compressed NFTs
            # - Token Extensions for transfer hooks
            # - SPL Token program
            
            # For now, return mock structure
            return await self.create_compressed_nft_badge(recipient_address, badge_metadata, authority_keypair)
        except Exception as e:
            print(f"Compressed NFT creation error, using mock: {e}")
            return await self.create_compressed_nft_badge(recipient_address, badge_metadata, authority_keypair)
    
    async def setup_transfer_hook(
        self,
        mint_address: str,
        hook_program_id: str,
        hook_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Setup Token Extensions Transfer Hook
        Mock implementation for demo
        """
        if self.use_mock:
            hook_id = f"hook_{datetime.utcnow().timestamp()}"
            hook = {
                "hook_id": hook_id,
                "mint": mint_address,
                "program_id": hook_program_id,
                "hook_data": hook_data,
                "status": "active",
                "created_at": datetime.utcnow().isoformat()
            }
            return hook
        
        try:
            # Real implementation would:
            # 1. Create token with transfer hook extension
            # 2. Initialize hook with program data
            # 3. Return hook configuration
            
            # Placeholder
            return {"status": "not_implemented", "use_mock": True}
        except Exception as e:
            print(f"Transfer hook setup error: {e}")
            return await self.setup_transfer_hook(mint_address, hook_program_id, hook_data)
    
    async def create_blink_demo_card(
        self,
        action_data: Dict[str, Any],
        recipient: str
    ) -> Dict[str, Any]:
        """
        Create Blink demo card (mock allowed per requirements)
        Blinks are Solana action cards that can be shared
        """
        blink_id = f"blink_{datetime.utcnow().timestamp()}"
        
        blink_card = {
            "blink_id": blink_id,
            "action_type": action_data.get("action_type", "decision_badge"),
            "recipient": recipient,
            "action_data": action_data,
            "url": f"https://blinks.solana.com/{blink_id}",
            "qr_code": f"data:image/png;base64,mock_qr_{blink_id}",
            "created_at": datetime.utcnow().isoformat(),
            "status": "active",
            "mock": True  # Explicitly marked as mock per requirements
        }
        
        return blink_card
    
    async def transfer_with_hook(
        self,
        from_address: str,
        to_address: str,
        amount: float,
        mint: str,
        hook_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute transfer with transfer hook validation
        """
        if self.use_mock:
            tx_id = f"tx_{datetime.utcnow().timestamp()}"
            transaction = {
                "transaction_id": tx_id,
                "from": from_address,
                "to": to_address,
                "amount": amount,
                "mint": mint,
                "hook_validated": True,
                "hook_data": hook_data or {},
                "status": "confirmed",
                "signature": f"mock_sig_{tx_id}",
                "timestamp": datetime.utcnow().isoformat()
            }
            self._mock_transactions.append(transaction)
            return transaction
        
        try:
            # Real implementation would:
            # 1. Build transfer instruction
            # 2. Add transfer hook instruction
            # 3. Send and confirm transaction
            
            return {"status": "not_implemented", "use_mock": True}
        except Exception as e:
            print(f"Transfer with hook error: {e}")
            return await self.transfer_with_hook(from_address, to_address, amount, mint, hook_data)
    
    async def get_badge_info(self, badge_id: str) -> Optional[Dict[str, Any]]:
        """Get badge information"""
        if self.use_mock:
            return self._mock_badges.get(badge_id)
        
        # Real implementation would query on-chain data
        return None
    
    async def verify_badge_ownership(
        self,
        wallet_address: str,
        badge_id: str
    ) -> bool:
        """Verify badge ownership"""
        if self.use_mock:
            badge = self._mock_badges.get(badge_id)
            if badge and badge.get("recipient") == wallet_address:
                return True
            return False
        
        # Real implementation would check on-chain ownership
        return False

