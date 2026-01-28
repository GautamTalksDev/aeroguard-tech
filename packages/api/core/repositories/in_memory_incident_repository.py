"""
In-memory implementation for DEMO/MOCK mode
"""
from core.repositories.interfaces import IncidentRepository
from typing import List, Dict, Any, Optional
import threading
from datetime import datetime, timezone
from services.mongodb_service import MongoDBService

class InMemoryIncidentRepository(IncidentRepository):
    def __init__(self, mongodb_service: Optional[MongoDBService] = None):
        self._mongodb_service = mongodb_service
        self._incidents: List[Dict[str, Any]] = []  # Fallback if no mongodb_service
        self._lock = threading.Lock()
    
    def _get_incidents_list(self) -> List[Dict[str, Any]]:
        """Get incidents list - prefer mongodb_service mock data if available"""
        if self._mongodb_service and hasattr(self._mongodb_service, '_mock_data'):
            if 'incidents' in self._mongodb_service._mock_data:
                return self._mongodb_service._mock_data['incidents']
        return self._incidents
    
    def _set_incidents_list(self, incidents: List[Dict[str, Any]]):
        """Set incidents list - update mongodb_service mock data if available"""
        if self._mongodb_service and hasattr(self._mongodb_service, '_mock_data'):
            self._mongodb_service._mock_data['incidents'] = incidents
        else:
            self._incidents = incidents
    
    async def list(
        self,
        limit: int = 100,
        skip: int = 0,
        sort_by: str = "priority_score",
        order: str = "desc",
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Dict[str, Any]], int]:
        """List from memory with thread safety"""
        with self._lock:
            incidents = self._get_incidents_list().copy()
        
        # Apply filters
        if filters:
            filtered = []
            for inc in incidents:
                match = True
                for key, value in filters.items():
                    if key == "$or":
                        # Handle $or queries
                        or_match = False
                        for or_condition in value:
                            for or_key, or_value in or_condition.items():
                                if isinstance(or_value, dict) and "$regex" in or_value:
                                    # Regex search
                                    import re
                                    pattern = or_value["$regex"]
                                    options = or_value.get("$options", "")
                                    flags = re.IGNORECASE if "i" in options else 0
                                    if re.search(pattern, str(inc.get(or_key, "")), flags):
                                        or_match = True
                                        break
                                elif inc.get(or_key) == or_value:
                                    or_match = True
                                    break
                        if not or_match:
                            match = False
                            break
                    elif inc.get(key) != value:
                        match = False
                        break
                if match:
                    filtered.append(inc)
            incidents = filtered
        
        # Sort
        reverse = order == "desc"
        try:
            incidents.sort(key=lambda x: x.get(sort_by, 0), reverse=reverse)
        except (TypeError, KeyError):
            # Fallback to created_at
            incidents.sort(key=lambda x: x.get("created_at", ""), reverse=reverse)
        
        # Paginate
        total = len(incidents)
        paginated = incidents[skip:skip + limit]
        
        # Remove embeddings
        for inc in paginated:
            if "embedding" in inc:
                del inc["embedding"]
        
        return paginated, total
    
    async def get(self, incident_id: str) -> Optional[Dict[str, Any]]:
        """Get incident by ID"""
        with self._lock:
            incidents = self._get_incidents_list()
            for inc in incidents:
                if inc.get("incident_id") == incident_id or inc.get("_id") == incident_id:
                    result = inc.copy()
                    if "embedding" in result:
                        del result["embedding"]
                    return result
        return None
    
    async def create(self, incident: Dict[str, Any]) -> str:
        """Create new incident"""
        incidents = self._get_incidents_list()
        incident_id = incident.get("incident_id") or f"inc_{len(incidents) + 1}"
        incident["incident_id"] = incident_id
        incident["_id"] = incident_id
        incident["created_at"] = datetime.now(timezone.utc).isoformat()
        incident["updated_at"] = datetime.now(timezone.utc).isoformat()
        
        with self._lock:
            incidents = self._get_incidents_list()
            incidents.append(incident.copy())
            self._set_incidents_list(incidents)
        
        return incident_id
    
    async def update(self, incident_id: str, updates: Dict[str, Any]) -> bool:
        """Update incident"""
        updates["updated_at"] = datetime.now(timezone.utc).isoformat()
        
        with self._lock:
            incidents = self._get_incidents_list()
            for inc in incidents:
                if inc.get("incident_id") == incident_id or inc.get("_id") == incident_id:
                    inc.update(updates)
                    self._set_incidents_list(incidents)
                    return True
        return False
    
    async def update_status(self, incident_id: str, status: str) -> bool:
        """Update incident status"""
        return await self.update(incident_id, {"status": status})
    
    def seed(self, incidents: List[Dict[str, Any]]):
        """Seed with initial incidents"""
        with self._lock:
            current_incidents = self._get_incidents_list()
            current_incidents.extend(incidents)
            self._set_incidents_list(current_incidents)
