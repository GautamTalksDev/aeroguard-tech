"""
Repository interfaces for data access abstraction
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class IncidentRepository(ABC):
    """Interface for incident data access"""
    
    @abstractmethod
    async def list(
        self,
        limit: int = 100,
        skip: int = 0,
        sort_by: str = "priority_score",
        order: str = "desc",
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[Dict[str, Any]], int]:
        """List incidents with pagination and filtering"""
        pass
    
    @abstractmethod
    async def get(self, incident_id: str) -> Optional[Dict[str, Any]]:
        """Get incident by ID"""
        pass
    
    @abstractmethod
    async def create(self, incident: Dict[str, Any]) -> str:
        """Create new incident, returns ID"""
        pass
    
    @abstractmethod
    async def update(self, incident_id: str, updates: Dict[str, Any]) -> bool:
        """Update incident, returns success"""
        pass
    
    @abstractmethod
    async def update_status(self, incident_id: str, status: str) -> bool:
        """Update incident status"""
        pass

class DecisionRepository(ABC):
    """Interface for decision data access"""
    
    @abstractmethod
    async def list_for_incident(
        self,
        incident_id: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """List decisions for an incident"""
        pass
    
    @abstractmethod
    async def create(self, decision: Dict[str, Any]) -> str:
        """Create new decision, returns ID"""
        pass
