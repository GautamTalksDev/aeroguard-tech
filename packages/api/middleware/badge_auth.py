"""
Badge Authentication Middleware
Checks badge ownership before allowing certain actions
"""
from fastapi import HTTPException, Request
from typing import Callable, Optional
from services.badge_service import BadgeService, BadgeType

badge_service = BadgeService()

async def require_badge(
    wallet_address: str,
    action: str,
    badge_type: Optional[BadgeType] = None
) -> bool:
    """
    Check if wallet has required badge for action
    
    Raises HTTPException if not authorized
    """
    auth_result = await badge_service.require_badge_for_action(
        wallet_address,
        action,
        badge_type
    )
    
    if not auth_result["authorized"]:
        raise HTTPException(
            status_code=403,
            detail={
                "error": "Badge required",
                "action": action,
                "required_badge": auth_result.get("required_badge"),
                "reason": auth_result.get("reason"),
                "wallet": wallet_address
            }
        )
    
    return True

