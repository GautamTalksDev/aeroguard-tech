"""
MongoDB implementation of IncidentRepository
"""
from core.repositories.interfaces import IncidentRepository
from services.mongodb_service import MongoDBService
from core.http import with_timeout
from datetime import datetime, timezone
import asyncio

class MongoIncidentRepository(IncidentRepository):
    def __init__(self, mongodb_service: MongoDBService):
        self.service = mongodb_service
    
    async def list(
        self,
        limit: int = 100,
        skip: int = 0,
        sort_by: str = "priority_score",
        order: str = "desc",
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Dict[str, Any]], int]:
        """List with timeout"""
        if not self.service.db:
            raise RuntimeError("MongoDB not connected")
        
        collection = self.service.db["incidents"]
        query = filters or {}
        sort_dir = -1 if order == "desc" else 1
        
        try:
            cursor = collection.find(query).sort(sort_by, sort_dir).skip(skip).limit(limit)
            results = await with_timeout(
                cursor.to_list(length=limit),
                timeout=3.0,
                default=[]
            )
            
            count = await with_timeout(
                collection.count_documents(query),
                timeout=3.0,
                default=0
            )
            
            # Convert ObjectId to string
            for result in results:
                if "_id" in result:
                    result["_id"] = str(result["_id"])
                if "embedding" in result:
                    del result["embedding"]
            
            return results, count
        except Exception as e:
            raise RuntimeError(f"MongoDB query failed: {str(e)}")
    
    async def get(self, incident_id: str) -> Optional[Dict[str, Any]]:
        """Get incident by ID"""
        if not self.service.db:
            return None
        
        collection = self.service.db["incidents"]
        try:
            result = await with_timeout(
                collection.find_one({"$or": [{"incident_id": incident_id}, {"_id": incident_id}]}),
                timeout=3.0,
                default=None
            )
            if result and "_id" in result:
                result["_id"] = str(result["_id"])
            if result and "embedding" in result:
                del result["embedding"]
            return result
        except Exception:
            return None
    
    async def create(self, incident: Dict[str, Any]) -> str:
        """Create new incident"""
        if not self.service.db:
            raise RuntimeError("MongoDB not connected")
        
        collection = self.service.db["incidents"]
        incident["created_at"] = datetime.now(timezone.utc).isoformat()
        incident["updated_at"] = datetime.now(timezone.utc).isoformat()
        
        try:
            result = await with_timeout(
                collection.insert_one(incident),
                timeout=3.0
            )
            return str(result.inserted_id)
        except Exception as e:
            raise RuntimeError(f"Failed to create incident: {str(e)}")
    
    async def update(self, incident_id: str, updates: Dict[str, Any]) -> bool:
        """Update incident"""
        if not self.service.db:
            return False
        
        collection = self.service.db["incidents"]
        updates["updated_at"] = datetime.now(timezone.utc).isoformat()
        
        try:
            result = await with_timeout(
                collection.update_one(
                    {"$or": [{"incident_id": incident_id}, {"_id": incident_id}]},
                    {"$set": updates}
                ),
                timeout=3.0
            )
            return result.matched_count > 0
        except Exception:
            return False
    
    async def update_status(self, incident_id: str, status: str) -> bool:
        """Update incident status"""
        return await self.update(incident_id, {"status": status})
