"""
Analyst Actions API Endpoints
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict, Any, Optional
from services.mongodb_service import MongoDBService
from services.badge_service import BadgeService, BadgeType
from services.solana_service import SolanaService
from services.solana_transfer_hook import SolanaTransferHookService
from schemas.validator import validate_audit_record, SchemaValidationError
<<<<<<< HEAD
from datetime import datetime, timezone
import os
# Import WebSocket manager for real-time updates
try:
    from routers.websocket import manager as ws_manager
except ImportError:
    ws_manager = None
=======
from datetime import datetime
import os
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

router = APIRouter()
mongodb_service = MongoDBService()
badge_service = BadgeService()
solana_service = SolanaService()
transfer_hook_service = SolanaTransferHookService()


@router.post("/decide")
async def analyst_decide(
    action: str = Body(..., description="Decision action: investigate, ignore, or escalate"),
    incident_id: Optional[str] = Body(None, description="Incident ID"),
    decision_id: Optional[str] = Body(None, description="Decision ID"),
    wallet_address: str = Body(..., description="Analyst wallet address"),
    rationale: Optional[str] = Body(None, description="Decision rationale")
):
    """
    Record analyst decision (Investigate, Ignore, or Escalate)
    Writes to MongoDB decisions collection
    """
    if action not in ['investigate', 'ignore', 'escalate']:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid action: {action}. Must be 'investigate', 'ignore', or 'escalate'"
        )
    
    if not incident_id and not decision_id:
        raise HTTPException(
            status_code=400,
            detail="Either incident_id or decision_id must be provided"
        )
    
    try:
        # Create decision record
        decision_record = {
<<<<<<< HEAD
            "decision_id": f"dec_{int(datetime.now(timezone.utc).timestamp())}",
=======
            "decision_id": f"dec_{int(datetime.utcnow().timestamp())}",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "incident_id": incident_id,
            "decision_id_ref": decision_id,
            "action": action,
            "analyst_wallet": wallet_address,
            "rationale": rationale or f"Analyst decided to {action}",
<<<<<<< HEAD
            "timestamp": datetime.now(timezone.utc).isoformat(),
=======
            "timestamp": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "status": "recorded"
        }
        
        # Store in MongoDB
        await mongodb_service.insert_decision(decision_record)
        
        # Create audit record
        audit_record = {
            "audit_id": f"audit_{decision_record['decision_id']}",
            "timestamp": decision_record["timestamp"],
            "action_type": f"analyst_{action}",
            "actor": {
                "actor_id": wallet_address,
                "actor_type": "analyst"
            },
            "solana_transaction": {
                "tx_signature": f"mock_tx_{decision_record['decision_id']}",
                "status": "mock",
                "block_time": 0
            },
            "badge_requirement": {
                "required": False,
                "badge_type": "none",
                "criteria": {}
            },
            "metadata": {
                "decision_id": decision_record["decision_id"],
                "incident_id": incident_id,
                "rationale": decision_record["rationale"]
            }
        }
        
        # Validate and store audit record
        try:
            validate_audit_record(audit_record)
            await mongodb_service.insert_audit_record(audit_record)
        except SchemaValidationError as e:
            print(f"Audit record validation failed: {e}")
        
<<<<<<< HEAD
        # Broadcast real-time update via WebSocket
        if ws_manager and incident_id:
            try:
                await ws_manager.broadcast({
                    "event_type": "analyst_decision",
                    "incident_id": incident_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "data": {"action": action, "decision_id": decision_record["decision_id"], "analyst_wallet": wallet_address}
                })
            except Exception as e:
                print(f"[WARN] Failed to broadcast analyst_decision: {e}")
        
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        return {
            "success": True,
            "decision": decision_record,
            "audit": audit_record
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/freeze-flow")
async def freeze_flow(
    action: str = Body(..., description="Action: freeze or deny"),
    wallet_address: str = Body(..., description="Analyst wallet address (requires badge)"),
    duration_seconds: Optional[int] = Body(None, description="Freeze duration in seconds"),
    reason: str = Body(..., description="Reason for freeze/deny"),
    incident_id: Optional[str] = Body(None, description="Incident ID"),
    decision_id: Optional[str] = Body(None, description="Decision ID")
):
    """
    Freeze or deny flow - requires Verified Analyst badge
    Calls Solana transfer hook logic and writes audit
    """
    if action not in ['freeze', 'deny']:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid action: {action}. Must be 'freeze' or 'deny'"
        )
    
    # Verify badge
    auth_result = await badge_service.require_badge_for_action(
        wallet_address,
        'freeze',
        BadgeType.VERIFIED_ANALYST
    )
    
    if not auth_result["authorized"]:
        raise HTTPException(
            status_code=403,
            detail={
                "error": "Badge required",
                "action": "freeze_flow",
                "required_badge": "Verified Analyst",
                "reason": auth_result.get("reason"),
                "wallet": wallet_address
            }
        )
    
    try:
        # Call Solana transfer hook logic (freeze/deny)
        # In real implementation, this would interact with Solana
        # For now, we simulate the transfer hook validation
        
        if action == 'freeze':
            # Validate freeze with transfer hook
            hook_result = transfer_hook_service.validate_transfer(
                to_address=wallet_address,
                from_address=None,
                amount=None
            )
            
            # Generate Solana transaction signature (mock or real)
            use_mock = os.getenv("SOLANA_MOCK", "true").lower() == "true"
            if use_mock:
<<<<<<< HEAD
                tx_signature = f"mock_freeze_tx_{int(datetime.now(timezone.utc).timestamp())}"
            else:
                # Real Solana transaction would go here
                tx_signature = f"real_freeze_tx_{int(datetime.now(timezone.utc).timestamp())}"
=======
                tx_signature = f"mock_freeze_tx_{int(datetime.utcnow().timestamp())}"
            else:
                # Real Solana transaction would go here
                tx_signature = f"real_freeze_tx_{int(datetime.utcnow().timestamp())}"
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        else:  # deny
            # Deny action - similar to freeze but with deny logic
            use_mock = os.getenv("SOLANA_MOCK", "true").lower() == "true"
            if use_mock:
<<<<<<< HEAD
                tx_signature = f"mock_deny_tx_{int(datetime.now(timezone.utc).timestamp())}"
            else:
                tx_signature = f"real_deny_tx_{int(datetime.now(timezone.utc).timestamp())}"
        
        # Create freeze/deny record
        freeze_record = {
            "freeze_id": f"freeze_{int(datetime.now(timezone.utc).timestamp())}",
=======
                tx_signature = f"mock_deny_tx_{int(datetime.utcnow().timestamp())}"
            else:
                tx_signature = f"real_deny_tx_{int(datetime.utcnow().timestamp())}"
        
        # Create freeze/deny record
        freeze_record = {
            "freeze_id": f"freeze_{int(datetime.utcnow().timestamp())}",
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "action": action,
            "wallet_address": wallet_address,
            "duration_seconds": duration_seconds if action == 'freeze' else None,
            "reason": reason,
            "incident_id": incident_id,
            "decision_id": decision_id,
<<<<<<< HEAD
            "timestamp": datetime.now(timezone.utc).isoformat(),
=======
            "timestamp": datetime.utcnow().isoformat(),
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            "status": "active" if action == 'freeze' else "denied"
        }
        
        # Store in MongoDB (could use a freezes collection or decisions)
        await mongodb_service.insert_decision(freeze_record)
        
        # Create audit record with Solana transaction
        audit_record = {
            "audit_id": f"audit_{freeze_record['freeze_id']}",
            "timestamp": freeze_record["timestamp"],
            "action_type": f"{action}_flow",
            "actor": {
                "actor_id": wallet_address,
                "actor_type": "analyst"
            },
            "solana_transaction": {
                "tx_signature": tx_signature,
                "status": "confirmed" if not use_mock else "mock",
<<<<<<< HEAD
                "block_time": int(datetime.now(timezone.utc).timestamp()) if not use_mock else 0
=======
                "block_time": int(datetime.utcnow().timestamp()) if not use_mock else 0
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
            },
            "badge_requirement": {
                "required": True,
                "badge_type": "Verified Analyst",
                "criteria": {"badge_verified": True}
            },
            "rationale": reason,
            "metadata": {
                "freeze_id": freeze_record["freeze_id"],
                "incident_id": incident_id,
                "decision_id": decision_id,
                "duration_seconds": duration_seconds,
                "transfer_hook_validated": True
            }
        }
        
        # Validate and store audit record
        try:
            validate_audit_record(audit_record)
            await mongodb_service.insert_audit_record(audit_record)
        except SchemaValidationError as e:
            print(f"Audit record validation failed: {e}")
        
<<<<<<< HEAD
        # Broadcast real-time update via WebSocket
        if ws_manager and incident_id:
            try:
                await ws_manager.broadcast({
                    "event_type": "flow_frozen" if action == "freeze" else "flow_denied",
                    "incident_id": incident_id,
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "data": {"action": action, "freeze_id": freeze_record["freeze_id"], "wallet_address": wallet_address, "reason": reason}
                })
            except Exception as e:
                print(f"[WARN] Failed to broadcast flow_frozen/denied: {e}")
        
=======
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        return {
            "success": True,
            "action": action,
            "freeze_record": freeze_record,
            "audit": audit_record,
            "badge_verified": True,
            "solana_tx": tx_signature
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

