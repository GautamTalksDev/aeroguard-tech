"""
Solana Badges API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from services.solana_service import SolanaService

router = APIRouter()
solana_service = SolanaService()


class BadgeRequest(BaseModel):
    recipient_address: str = Field(..., description="Solana wallet address")
    badge_metadata: Dict[str, Any] = Field(..., description="Badge metadata")
    authority_keypair: Optional[str] = Field(None, description="Authority keypair (base58)")


class BlinkRequest(BaseModel):
    action_data: Dict[str, Any] = Field(..., description="Blink action data")
    recipient: str = Field(..., description="Recipient address")


@router.post("/badges/create")
async def create_badge(request: BadgeRequest):
    """Create compressed NFT badge"""
    try:
        badge = await solana_service.create_compressed_nft_badge(
            request.recipient_address,
            request.badge_metadata
        )
        return {"badge": badge, "status": "created"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/badges/{badge_id}")
async def get_badge(badge_id: str):
    """Get badge information"""
    badge = await solana_service.get_badge_info(badge_id)
    if not badge:
        raise HTTPException(status_code=404, detail="Badge not found")
    return {"badge": badge}


@router.post("/badges/verify")
async def verify_badge_ownership(
    wallet_address: str = Body(...),
    badge_id: str = Body(...)
):
    """Verify badge ownership"""
    is_owner = await solana_service.verify_badge_ownership(wallet_address, badge_id)
    return {
        "wallet": wallet_address,
        "badge_id": badge_id,
        "is_owner": is_owner
    }


@router.post("/blinks/create")
async def create_blink(request: BlinkRequest):
    """Create Blink demo card"""
    try:
        blink = await solana_service.create_blink_demo_card(
            request.action_data,
            request.recipient
        )
        return {"blink": blink, "status": "created"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/transfer-hook/setup")
async def setup_transfer_hook(
    mint_address: str = Body(...),
    hook_program_id: str = Body(...),
    hook_data: Dict[str, Any] = Body(...)
):
    """Setup Token Extensions Transfer Hook"""
    try:
        hook = await solana_service.setup_transfer_hook(
            mint_address,
            hook_program_id,
            hook_data
        )
        return {"hook": hook, "status": "configured"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

