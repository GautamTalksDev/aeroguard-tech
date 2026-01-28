"""
Solana Transfer Hook Service - Handles whitelist/deny list validation
"""
import os
import json
from typing import Dict, List, Any, Optional
from pathlib import Path

class SolanaTransferHookService:
    def __init__(self):
        self.use_mock = os.getenv("SOLANA_MOCK", "true").lower() == "true"
        self.state_file = Path(__file__).parent.parent / "solana-demo" / (
            "mock_whitelist_state.json" if self.use_mock else "whitelist_state.json"
        )
    
    def load_state(self) -> Optional[Dict[str, Any]]:
        """Load whitelist/deny list state"""
        if not self.state_file.exists():
            return None
        
        try:
            with open(self.state_file, 'r') as f:
                return json.load(f)
        except Exception:
            return None
    
    def save_state(self, state: Dict[str, Any]) -> bool:
        """Save whitelist/deny list state"""
        try:
            self.state_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.state_file, 'w') as f:
                json.dump(state, f, indent=2)
            return True
        except Exception:
            return False
    
    def setup_whitelist(
        self,
        mode: str,
        addresses: List[str],
        token_mint: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Setup whitelist or deny list
        
        Args:
            mode: 'whitelist' or 'deny_list'
            addresses: List of addresses
            token_mint: Optional token mint address
        
        Returns:
            Setup result dictionary
        """
        if mode not in ['whitelist', 'deny_list']:
            return {
                "success": False,
                "error": f"Invalid mode: {mode}. Must be 'whitelist' or 'deny_list'"
            }
        
        state = {
            "mode": mode,
            "addresses": addresses,
            "token_mint": token_mint,
            "updated_at": None
        }
        
        if self.use_mock:
            from datetime import datetime
            state["updated_at"] = datetime.utcnow().isoformat()
            
            result = {
                "success": True,
                "mode": mode,
                "addresses": addresses,
                "token_mint": token_mint or "MockTokenMint1111111111111111111111111",
                "transfer_hook_program": "MockTransferHook1111111111111111111111111",
                "whitelist_account": "MockWhitelistAccount1111111111111111111111111",
                "transaction_signature": f"mock_{int(datetime.utcnow().timestamp())}",
                "mock": True,
                "timestamp": state["updated_at"]
            }
        else:
            # Real implementation would interact with Solana
            from datetime import datetime
            state["updated_at"] = datetime.utcnow().isoformat()
            
            result = {
                "success": True,
                "mode": mode,
                "addresses": addresses,
                "token_mint": token_mint,
                "transfer_hook_program": "RealTransferHookProgram...",
                "whitelist_account": "RealWhitelistAccount...",
                "transaction_signature": f"real_{int(datetime.utcnow().timestamp())}",
                "mock": False,
                "timestamp": state["updated_at"]
            }
        
        self.save_state(state)
        return result
    
    def validate_transfer(
        self,
        to_address: str,
        from_address: Optional[str] = None,
        amount: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Validate if transfer is allowed
        
        Args:
            to_address: Recipient address
            from_address: Optional sender address
            amount: Optional transfer amount
        
        Returns:
            Validation result dictionary
        """
        from datetime import datetime
        
        state = self.load_state()
        
        if not state:
            return {
                "success": False,
                "allowed": False,
                "reason": "Whitelist/deny list not configured",
                "transfer_hook_validation": None,
                "mock": self.use_mock,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        mode = state.get("mode", "whitelist")
        addresses = state.get("addresses", [])
        
        if mode == "whitelist":
            allowed = to_address in addresses
            reason = "Address is whitelisted" if allowed else f"Address {to_address} is not in whitelist"
        elif mode == "deny_list":
            allowed = to_address not in addresses
            reason = f"Address {to_address} is in deny list" if not allowed else "Address is not in deny list"
        else:
            allowed = True
            reason = "No restrictions configured"
        
        validation = {
            "mode": mode,
            "address_checked": to_address,
            "result": "allowed" if allowed else "denied",
            "reason": reason
        }
        
        result = {
            "success": allowed,
            "allowed": allowed,
            "reason": reason,
            "to": to_address,
            "from": from_address,
            "amount": amount,
            "token_mint": state.get("token_mint"),
            "transfer_hook_validation": validation,
            "mock": self.use_mock,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        if allowed and not self.use_mock:
            # In real mode, would execute transfer
            result["transaction_signature"] = f"real_tx_{int(datetime.utcnow().timestamp())}"
        elif allowed and self.use_mock:
            result["transaction_signature"] = f"mock_tx_{int(datetime.utcnow().timestamp())}"
        
        return result
    
    def get_state(self) -> Optional[Dict[str, Any]]:
        """Get current whitelist/deny list state"""
        return self.load_state()

