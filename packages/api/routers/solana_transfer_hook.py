"""
Solana Transfer Hook API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, List, Any, Optional
from services.solana_transfer_hook import SolanaTransferHookService

router = APIRouter()
transfer_hook_service = SolanaTransferHookService()


@router.post("/setup-whitelist")
async def setup_whitelist(
    mode: str = Body(..., description="'whitelist' or 'deny_list'"),
    addresses: List[str] = Body(..., description="List of addresses"),
    token_mint: Optional[str] = Body(None, description="Optional token mint address")
):
    """
    Setup whitelist or deny list for transfer hook
    """
    if mode not in ['whitelist', 'deny_list']:
        raise HTTPException(
            status_code=400,
            detail="mode must be 'whitelist' or 'deny_list'"
        )
    
    result = transfer_hook_service.setup_whitelist(mode, addresses, token_mint)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("error", "Failed to setup whitelist")
        )
    
    return result


@router.post("/validate-transfer")
async def validate_transfer(
    to_address: str = Body(..., description="Recipient address"),
    from_address: Optional[str] = Body(None, description="Sender address"),
    amount: Optional[float] = Body(None, description="Transfer amount")
):
    """
    Validate if a transfer is allowed based on transfer hook rules
    """
    result = transfer_hook_service.validate_transfer(to_address, from_address, amount)
    return result


@router.get("/state")
async def get_state():
    """
    Get current whitelist/deny list state
    """
    state = transfer_hook_service.get_state()
    
    if not state:
        return {
            "configured": False,
            "message": "No whitelist/deny list configured"
        }
    
    return {
        "configured": True,
        "mode": state.get("mode"),
        "address_count": len(state.get("addresses", [])),
        "token_mint": state.get("token_mint"),
        "updated_at": state.get("updated_at")
    }

