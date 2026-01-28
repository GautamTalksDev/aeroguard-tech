"""
Repository factory - returns appropriate implementation
"""
from core.config import config
from core.repositories.interfaces import IncidentRepository, DecisionRepository
from core.repositories.mongo_incident_repository import MongoIncidentRepository
from core.repositories.in_memory_incident_repository import InMemoryIncidentRepository
from services.mongodb_service import MongoDBService
from typing import Optional

# Global repository instances
_incident_repository: Optional[IncidentRepository] = None

def get_incident_repository(mongodb_service: MongoDBService) -> IncidentRepository:
    """Get incident repository based on config"""
    global _incident_repository
    
    # Always recreate if mongodb_service changed or if repository doesn't have mongodb_service
    if _incident_repository is None:
        if config.should_use_real_mongo() and mongodb_service.db:
            _incident_repository = MongoIncidentRepository(mongodb_service)
        else:
            # Pass mongodb_service to share mock data storage
            _incident_repository = InMemoryIncidentRepository(mongodb_service)
    elif isinstance(_incident_repository, InMemoryIncidentRepository):
        # If repository exists but doesn't have mongodb_service, update it
        if not hasattr(_incident_repository, '_mongodb_service') or _incident_repository._mongodb_service is None:
            _incident_repository._mongodb_service = mongodb_service
    
    return _incident_repository

def reset_repositories():
    """Reset repositories (for testing)"""
    global _incident_repository
    _incident_repository = None
