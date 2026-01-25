"""
Authentication and Authorization API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body, Depends
from typing import Dict, Any, Optional
from services.badge_service import BadgeService, BadgeType

router = APIRouter()
badge_service = BadgeService()


@router.post("/verify-badge")
async def verify_badge(
    wallet_address: str = Body(..., description="Solana wallet address"),
    badge_type: Optional[str] = Body(None, description="Optional specific badge type to verify")
):
    """
    Verify if a wallet owns a badge
    
    Returns verification result including:
    - has_badge: Whether wallet owns any badge
    - verified: Whether wallet owns the required badge type (if specified)
    - badge_types_owned: List of badge types owned
    - badges: List of owned badges
    """
    try:
        # Convert badge_type string to enum if provided
        badge_type_enum = None
        if badge_type:
            try:
                badge_type_enum = BadgeType(badge_type)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid badge type: {badge_type}. Must be '{BadgeType.VERIFIED_ANALYST.value}' or '{BadgeType.VERIFIED_RESPONDER.value}'"
                )
        
        result = await badge_service.verify_badge_ownership(wallet_address, badge_type_enum)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/check-action-auth")
async def check_action_authorization(
    wallet_address: str = Body(..., description="Solana wallet address"),
    action: str = Body(..., description="Action to check (freeze, escalate, respond, analyze)"),
    badge_type: Optional[str] = Body(None, description="Optional specific badge type required")
):
    """
    Check if wallet has required badge for an action
    
    Actions and their required badges:
    - freeze: Requires Verified Analyst
    - escalate: Requires Verified Analyst
    - respond: Requires Verified Responder
    - analyze: Requires Verified Analyst
    """
    try:
        badge_type_enum = None
        if badge_type:
            try:
                badge_type_enum = BadgeType(badge_type)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid badge type: {badge_type}"
                )
        
        result = await badge_service.require_badge_for_action(
            wallet_address,
            action,
            badge_type_enum
        )
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mint-badge")
async def mint_badge(
    recipient_address: str = Body(..., description="Recipient wallet address"),
    badge_type: str = Body(..., description="Badge type: 'Verified Analyst' or 'Verified Responder'"),
    metadata: Optional[Dict[str, Any]] = Body(None, description="Optional badge metadata")
):
    """
    Mint a compressed NFT badge
    """
    try:
        try:
            badge_type_enum = BadgeType(badge_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid badge type: {badge_type}. Must be '{BadgeType.VERIFIED_ANALYST.value}' or '{BadgeType.VERIFIED_RESPONDER.value}'"
            )
        
        badge = await badge_service.mint_badge(recipient_address, badge_type_enum, metadata)
        return {
            "badge": badge,
            "status": "minted"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/badges/{wallet_address}")
async def get_wallet_badges(wallet_address: str):
    """
    Get all badges owned by a wallet
    """
    badges = badge_service.list_badges_by_wallet(wallet_address)
    return {
        "wallet_address": wallet_address,
        "badge_count": len(badges),
        "badges": badges
    }

