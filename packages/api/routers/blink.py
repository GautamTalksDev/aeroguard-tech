"""
Blink Demo API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body, Response
from typing import Dict, Any, Optional
from services.blink_service import BlinkService, BlinkActionType

router = APIRouter()
blink_service = BlinkService()


@router.post("/generate")
async def generate_blink(
    action_type: str = Body(..., description="Action type: 'approve_freeze' or 'donate_mission'"),
    recipient: Optional[str] = Body(None, description="Optional recipient address"),
    metadata: Optional[Dict[str, Any]] = Body(None, description="Optional metadata")
):
    """
    Generate Blink payload for action card
    """
    try:
        try:
            action_type_enum = BlinkActionType(action_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid action type: {action_type}. Must be 'approve_freeze' or 'donate_mission'"
            )
        
        payload = blink_service.generate_blink_payload(action_type_enum, recipient, metadata)
        return payload
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/demo/{action_type}")
async def get_blink_demo(action_type: str):
    """
    Get Blink demo HTML page
    """
    try:
        try:
            action_type_enum = BlinkActionType(action_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid action type: {action_type}. Must be 'approve_freeze' or 'donate_mission'"
            )
        
        payload = blink_service.generate_blink_payload(action_type_enum)
        html = blink_service.generate_blink_html(payload)
        
        return Response(content=html, media_type="text/html")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/payload/{action_type}")
async def get_blink_payload_json(action_type: str):
    """
    Get Blink payload as JSON
    """
    try:
        try:
            action_type_enum = BlinkActionType(action_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid action type: {action_type}. Must be 'approve_freeze' or 'donate_mission'"
            )
        
        payload = blink_service.generate_blink_payload(action_type_enum)
        return payload
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

