"""
Audit Records API Endpoints
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any, Optional
from core.logging import logger

router = APIRouter()

# Use the same mongodb_service instance as incidents router
from routers.incidents import get_mongodb_service


@router.get("/records")
async def get_audit_records(
    limit: int = Query(20, ge=1, le=100, description="Maximum number of records to return"),
    action_type: Optional[str] = Query(None, description="Filter by action type"),
    wallet_address: Optional[str] = Query(None, description="Filter by wallet address")
):
    """
    Get audit records with optional filtering
    """
    try:
        mongodb_service = get_mongodb_service()
        
        # Ensure mock data is initialized
        if not hasattr(mongodb_service, '_mock_data') or mongodb_service._mock_data is None:
            mongodb_service._mock_data = {"audit": []}
        if "audit" not in mongodb_service._mock_data:
            mongodb_service._mock_data["audit"] = []
        
        # Build query
        query: Dict[str, Any] = {}
        if action_type:
            query["action_type"] = action_type
        if wallet_address:
            query["actor.actor_id"] = wallet_address
        
        # Get records from MongoDB or mock
        if mongodb_service.use_mock or mongodb_service.db is None:
            # Return mock data
            records = mongodb_service._mock_data.get("audit", [])
            if action_type:
                records = [r for r in records if r.get("action_type") == action_type]
            if wallet_address:
                records = [r for r in records if r.get("actor", {}).get("actor_id") == wallet_address]
            records = sorted(records, key=lambda x: x.get("timestamp", ""), reverse=True)[:limit]
        else:
            try:
                collection = mongodb_service.db["audit"]
                cursor = collection.find(query).sort("timestamp", -1).limit(limit)
                records = await cursor.to_list(length=limit)
            except Exception as db_error:
                logger.warning(f"Failed to query MongoDB audit collection: {db_error}, falling back to mock")
                records = mongodb_service._mock_data.get("audit", [])
                records = sorted(records, key=lambda x: x.get("timestamp", ""), reverse=True)[:limit]
        
        return {
            "records": records,
            "count": len(records),
            "limit": limit
        }
    except Exception as e:
        logger.error(f"Error fetching audit records: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error fetching audit records: {str(e)}")


@router.get("/records/{audit_id}")
async def get_audit_record(audit_id: str):
    """
    Get a specific audit record by ID
    """
    try:
        mongodb_service = get_mongodb_service()
        
        # Ensure mock data is initialized
        if not hasattr(mongodb_service, '_mock_data') or mongodb_service._mock_data is None:
            mongodb_service._mock_data = {"audit": []}
        if "audit" not in mongodb_service._mock_data:
            mongodb_service._mock_data["audit"] = []
        
        if mongodb_service.use_mock or mongodb_service.db is None:
            records = mongodb_service._mock_data.get("audit", [])
            record = next((r for r in records if r.get("audit_id") == audit_id), None)
        else:
            try:
                collection = mongodb_service.db["audit"]
                record = await collection.find_one({"audit_id": audit_id})
            except Exception as db_error:
                logger.warning(f"Failed to query MongoDB audit collection: {db_error}, falling back to mock")
                records = mongodb_service._mock_data.get("audit", [])
                record = next((r for r in records if r.get("audit_id") == audit_id), None)
        
        if not record:
            raise HTTPException(status_code=404, detail="Audit record not found")
        
        return {"record": record}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching audit record {audit_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error fetching audit record: {str(e)}")

