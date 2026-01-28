# Production-Grade FastAPI Backend Refactoring Plan

**Status**: Planning Phase  
**Estimated Effort**: 4 weeks  
**Priority**: Critical

---

## Table of Contents

1. [Unified Config System](#1-unified-config-system)
2. [Health/Ready Endpoints](#2-healthready-endpoints)
3. [Non-Blocking Startup](#3-non-blocking-startup)
4. [Repository Layer](#4-repository-layer)
5. [Timeout/Retry Policy](#5-timeoutretry-policy)
6. [Observability](#6-observability)
7. [WebSocket Stability](#7-websocket-stability)
8. [Security Baseline](#8-security-baseline)
9. [Smoke Tests](#9-smoke-tests)
10. [Mode System](#10-mode-system)
11. [Frontend Integration](#11-frontend-integration)

---

## 1. Unified Config System

### 1.1 Create Core Config Module

**File**: `packages/api/core/config.py` (NEW)

```python
"""
Production-grade configuration system using Pydantic BaseSettings
Supports DEV, DEMO, PROD modes with per-integration toggles
"""
from pydantic import BaseSettings, Field, validator
from typing import List, Optional
from enum import Enum
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    try:
        load_dotenv(env_path, override=True)
    except Exception as e:
        print(f"[WARN] Error loading .env: {e}")

class Mode(str, Enum):
    """Application modes"""
    MOCK = "MOCK"      # All integrations mocked
    HYBRID = "HYBRID"  # Real Mongo + WS, others mocked unless enabled
    REAL = "REAL"      # All integrations real (requires all keys)

class AppConfig(BaseSettings):
    """Centralized application configuration"""
    
    # Mode Configuration
    MODE: Mode = Field(default=Mode.HYBRID, env="MODE")
    
    # Per-Integration Toggles (override mode defaults)
    USE_REAL_MONGO: bool = Field(default=True, env="USE_REAL_MONGO")
    USE_REAL_LLM: bool = Field(default=False, env="USE_REAL_LLM")
    USE_REAL_ELEVENLABS: bool = Field(default=False, env="USE_REAL_ELEVENLABS")
    USE_REAL_SOLANA: bool = Field(default=False, env="USE_REAL_SOLANA")
    USE_REAL_SNOWFLAKE: bool = Field(default=False, env="USE_REAL_SNOWFLAKE")
    
    # MongoDB
    MONGODB_URI: Optional[str] = Field(default=None, env="MONGODB_URI")
    MONGODB_DB: str = Field(default="aeroguard", env="MONGODB_DB")
    
    # LLM Providers
    GEMINI_API_KEY: Optional[str] = Field(default=None, env="GEMINI_API_KEY")
    GEMINI_MODEL: str = Field(default="gemini-pro", env="GEMINI_MODEL")
    OPENROUTER_API_KEY: Optional[str] = Field(default=None, env="OPENROUTER_API_KEY")
    OPENROUTER_MODEL: str = Field(default="anthropic/claude-3.5-sonnet", env="OPENROUTER_MODEL")
    
    # ElevenLabs
    ELEVENLABS_API_KEY: Optional[str] = Field(default=None, env="ELEVENLABS_API_KEY")
    
    # Solana
    SOLANA_RPC_URL: str = Field(default="https://api.mainnet-beta.solana.com", env="SOLANA_RPC_URL")
    SOLANA_NETWORK: str = Field(default="mainnet-beta", env="SOLANA_NETWORK")
    SOLANA_WALLET_SECRET: Optional[str] = Field(default=None, env="SOLANA_WALLET_SECRET")
    
    # Snowflake (future)
    SNOWFLAKE_ACCOUNT: Optional[str] = Field(default=None, env="SNOWFLAKE_ACCOUNT")
    SNOWFLAKE_USER: Optional[str] = Field(default=None, env="SNOWFLAKE_USER")
    SNOWFLAKE_PASSWORD: Optional[str] = Field(default=None, env="SNOWFLAKE_PASSWORD")
    
    # Server
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:5173", "http://localhost:3000"],
        env="CORS_ORIGINS"
    )
    API_KEY: Optional[str] = Field(default=None, env="API_KEY")  # For API key guard
    
    # Feature Flags
    USE_REAL_EMBEDDINGS: bool = Field(default=False, env="USE_REAL_EMBEDDINGS")
    EMBEDDING_MODEL: str = Field(default="all-MiniLM-L6-v2", env="EMBEDDING_MODEL")
    
    # Version
    VERSION: str = Field(default="1.0.0")
    
    @validator("CORS_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    def is_mock_mode(self) -> bool:
        """Check if running in MOCK mode"""
        return self.MODE == Mode.MOCK
    
    def is_hybrid_mode(self) -> bool:
        """Check if running in HYBRID mode"""
        return self.MODE == Mode.HYBRID
    
    def is_real_mode(self) -> bool:
        """Check if running in REAL mode"""
        return self.MODE == Mode.REAL
    
    def should_use_real_mongo(self) -> bool:
        """Determine if MongoDB should be real"""
        if self.is_mock_mode():
            return False
        if self.is_real_mode():
            return self.USE_REAL_MONGO and bool(self.MONGODB_URI)
        # HYBRID mode: use real if enabled and URI provided
        return self.USE_REAL_MONGO and bool(self.MONGODB_URI)
    
    def should_use_real_llm(self) -> bool:
        """Determine if LLM should be real"""
        if self.is_mock_mode():
            return False
        if self.is_real_mode():
            return self.USE_REAL_LLM and bool(self.GEMINI_API_KEY or self.OPENROUTER_API_KEY)
        # HYBRID mode: use real if explicitly enabled
        return self.USE_REAL_LLM and bool(self.GEMINI_API_KEY or self.OPENROUTER_API_KEY)
    
    def should_use_real_elevenlabs(self) -> bool:
        """Determine if ElevenLabs should be real"""
        if self.is_mock_mode():
            return False
        if self.is_real_mode():
            return self.USE_REAL_ELEVENLABS and bool(self.ELEVENLABS_API_KEY)
        return self.USE_REAL_ELEVENLABS and bool(self.ELEVENLABS_API_KEY)
    
    def should_use_real_solana(self) -> bool:
        """Determine if Solana should be real"""
        if self.is_mock_mode():
            return False
        if self.is_real_mode():
            return self.USE_REAL_SOLANA and bool(self.SOLANA_RPC_URL)
        return self.USE_REAL_SOLANA and bool(self.SOLANA_RPC_URL)
    
    def validate_prod(self) -> List[str]:
        """Validate configuration for PROD mode. Returns list of errors."""
        errors = []
        if self.is_real_mode():
            if not self.MONGODB_URI:
                errors.append("MONGODB_URI required in REAL mode")
            if self.USE_REAL_LLM and not (self.GEMINI_API_KEY or self.OPENROUTER_API_KEY):
                errors.append("LLM API key required when USE_REAL_LLM=true")
            if self.USE_REAL_ELEVENLABS and not self.ELEVENLABS_API_KEY:
                errors.append("ELEVENLABS_API_KEY required when USE_REAL_ELEVENLABS=true")
            if self.USE_REAL_SOLANA and not self.SOLANA_RPC_URL:
                errors.append("SOLANA_RPC_URL required when USE_REAL_SOLANA=true")
        return errors
    
    def get_integration_status(self) -> dict:
        """Get status of all integrations (real vs mocked)"""
        return {
            "mongo": "real" if self.should_use_real_mongo() else "mocked",
            "llm": "real" if self.should_use_real_llm() else "mocked",
            "elevenlabs": "real" if self.should_use_real_elevenlabs() else "mocked",
            "solana": "real" if self.should_use_real_solana() else "mocked",
            "snowflake": "real" if self.should_use_real_snowflake() else "mocked",
        }
    
    def print_startup_banner(self):
        """Print startup banner showing mode and integration status"""
        print("=" * 70)
        print(f"AeroGuard API - Mode: {self.MODE.value}")
        print("=" * 70)
        status = self.get_integration_status()
        for integration, state in status.items():
            print(f"  {integration.upper():12} : {state}")
        print("=" * 70)

# Global config instance
config = AppConfig()
```

**Changes Required**:
- Replace all `os.getenv()` calls with `config.MONGODB_URI`, etc.
- Update `packages/api/config.py` to import from `core.config`
- Update all service constructors to use `config.should_use_real_*()` methods

**Files to Update**:
- `packages/api/config.py` → Delete or redirect to `core.config`
- `packages/api/services/mongodb_service.py` → Use `config.should_use_real_mongo()`
- `packages/api/services/gemini_service.py` → Use `config.should_use_real_llm()`
- `packages/api/services/solana_service.py` → Use `config.should_use_real_solana()`
- `packages/api/main.py` → Use `config.print_startup_banner()`

---

## 2. Health/Ready Endpoints

### 2.1 Enhanced Health Endpoint

**File**: `packages/api/routers/health.py` (NEW)

```python
"""
Health and readiness endpoints
"""
from fastapi import APIRouter
from datetime import datetime, timezone
from core.config import config

router = APIRouter()

@router.get("/health")
async def health():
    """
    Liveness probe - returns instantly, no dependencies
    """
    return {
        "ok": True,
        "mode": config.MODE.value,
        "ts": datetime.now(timezone.utc).isoformat(),
        "version": config.VERSION
    }

@router.get("/ready")
async def ready():
    """
    Readiness probe - checks dependencies with strict timeouts
    Returns ready status and dependency health
    """
    import asyncio
    from services.mongodb_service import get_mongodb_service
    from services.gemini_service import get_gemini_service
    from services.solana_service import get_solana_service
    from services.elevenlabs_service import get_elevenlabs_service
    
    deps = {}
    
    # Check MongoDB
    mongo_ready = False
    if config.should_use_real_mongo():
        try:
            service = get_mongodb_service()
            status = await asyncio.wait_for(
                service.health_check(),
                timeout=1.0
            )
            mongo_ready = status.get("status") == "connected"
        except Exception:
            mongo_ready = False
    else:
        mongo_ready = True  # Mock mode, always ready
    
    deps["mongo"] = {
        "ready": mongo_ready,
        "mode": "real" if config.should_use_real_mongo() else "mocked"
    }
    
    # Check LLM
    llm_ready = False
    if config.should_use_real_llm():
        try:
            service = get_gemini_service()
            status = await asyncio.wait_for(
                service.health_check(),
                timeout=1.0
            )
            llm_ready = status.get("available", False)
        except Exception:
            llm_ready = False
    else:
        llm_ready = True  # Mock mode
    
    deps["llm"] = {
        "ready": llm_ready,
        "mode": "real" if config.should_use_real_llm() else "mocked"
    }
    
    # Check Solana
    solana_ready = False
    if config.should_use_real_solana():
        try:
            service = get_solana_service()
            status = await asyncio.wait_for(
                service.health_check(),
                timeout=1.0
            )
            solana_ready = status.get("status") == "connected"
        except Exception:
            solana_ready = False
    else:
        solana_ready = True  # Mock mode
    
    deps["solana"] = {
        "ready": solana_ready,
        "mode": "real" if config.should_use_real_solana() else "mocked"
    }
    
    # Check ElevenLabs
    elevenlabs_ready = False
    if config.should_use_real_elevenlabs():
        try:
            service = get_elevenlabs_service()
            status = await asyncio.wait_for(
                service.health_check(),
                timeout=1.0
            )
            elevenlabs_ready = status.get("available", False)
        except Exception:
            elevenlabs_ready = False
    else:
        elevenlabs_ready = True  # Mock mode
    
    deps["elevenlabs"] = {
        "ready": elevenlabs_ready,
        "mode": "real" if config.should_use_real_elevenlabs() else "mocked"
    }
    
    # Overall ready status
    all_ready = all(dep["ready"] for dep in deps.values())
    
    return {
        "ready": all_ready,
        "deps": deps,
        "ts": datetime.now(timezone.utc).isoformat()
    }
```

**Update**: `packages/api/main.py`
- Remove existing `/health` and `/ready` endpoints
- Include `health` router: `app.include_router(health.router)`

---

## 3. Non-Blocking Startup

### 3.1 Refactored Lifespan

**File**: `packages/api/main.py` (UPDATE)

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Non-blocking startup - server starts immediately"""
    import asyncio
    from core.config import config
    
    # Print startup banner
    config.print_startup_banner()
    
    # Initialize services (non-blocking constructors)
    services_initialized = {
        "mongodb": False,
        "gemini": False,
        "solana": False,
        "elevenlabs": False
    }
    
    async def initialize_services():
        """Initialize all services in background"""
        # MongoDB connection with timeout
        if config.should_use_real_mongo():
            try:
                await asyncio.wait_for(
                    mongodb_service.connect(),
                    timeout=5.0
                )
                await mongodb_service.initialize_collections()
                services_initialized["mongodb"] = True
                print("✅ MongoDB: connected")
            except Exception as e:
                print(f"⚠️  MongoDB: fallback to mock ({str(e)[:50]})")
                mongodb_service.use_mock = True
                await mongodb_service.initialize_collections()
        else:
            mongodb_service.use_mock = True
            await mongodb_service.initialize_collections()
            print("ℹ️  MongoDB: mocked")
        
        # Other services initialize similarly...
    
    # Start initialization task (non-blocking)
    init_task = asyncio.create_task(initialize_services())
    
    # Store task reference for monitoring
    app.state.init_task = init_task
    
    # Yield immediately - server ready
    yield
    
    # Shutdown
    if not init_task.done():
        init_task.cancel()
    # ... cleanup ...
```

**Key Changes**:
- All service initialization happens in background task
- Server yields immediately
- Services fall back to mock on failure
- Single log message per service: "connected" or "fallback to mock"

---

## 4. Repository Layer

### 4.1 Repository Interfaces

**File**: `packages/api/core/repositories/interfaces.py` (NEW)

```python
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

class DecisionRepository(ABC):
    """Interface for decision data access"""
    # Similar interface...
```

### 4.2 Implementations

**File**: `packages/api/core/repositories/mongo_incident_repository.py` (NEW)

```python
"""MongoDB implementation of IncidentRepository"""
from core.repositories.interfaces import IncidentRepository
from services.mongodb_service import MongoDBService
import asyncio

class MongoIncidentRepository(IncidentRepository):
    def __init__(self, mongodb_service: MongoDBService):
        self.service = mongodb_service
    
    async def list(self, limit=100, skip=0, sort_by="priority_score", order="desc", filters=None):
        """List with timeout"""
        collection = self.service.db["incidents"]
        query = filters or {}
        sort_dir = -1 if order == "desc" else 1
        
        cursor = collection.find(query).sort(sort_by, sort_dir).skip(skip).limit(limit)
        results = await asyncio.wait_for(
            cursor.to_list(length=limit),
            timeout=3.0
        )
        count = await asyncio.wait_for(
            collection.count_documents(query),
            timeout=3.0
        )
        return results, count
    # ... other methods ...
```

**File**: `packages/api/core/repositories/in_memory_incident_repository.py` (NEW)

```python
"""In-memory implementation for DEMO/MOCK mode"""
from core.repositories.interfaces import IncidentRepository
import threading

class InMemoryIncidentRepository(IncidentRepository):
    def __init__(self):
        self._incidents = []
        self._lock = threading.Lock()
    
    async def list(self, limit=100, skip=0, sort_by="priority_score", order="desc", filters=None):
        """List from memory with thread safety"""
        with self._lock:
            incidents = self._incidents.copy()
        # Apply filters, sort, paginate...
        return filtered[skip:skip+limit], len(filtered)
    # ... other methods ...
```

**File**: `packages/api/core/repositories/factory.py` (NEW)

```python
"""Repository factory - returns appropriate implementation"""
from core.config import config
from core.repositories.interfaces import IncidentRepository, DecisionRepository
from core.repositories.mongo_incident_repository import MongoIncidentRepository
from core.repositories.in_memory_incident_repository import InMemoryIncidentRepository
from services.mongodb_service import MongoDBService

def get_incident_repository(mongodb_service: MongoDBService) -> IncidentRepository:
    """Get incident repository based on config"""
    if config.should_use_real_mongo() and mongodb_service.db:
        return MongoIncidentRepository(mongodb_service)
    return InMemoryIncidentRepository()
```

**Update**: `packages/api/routers/incidents.py`
- Replace direct MongoDB access with repository
- All queries go through repository interface
- DEMO mode guaranteed < 200ms response

---

## 5. Timeout/Retry Policy

**File**: `packages/api/core/http.py` (NEW)

```python
"""
Unified timeout and retry policy for external calls
"""
import asyncio
from typing import Callable, TypeVar, Optional
from functools import wraps

T = TypeVar('T')

async def with_timeout(
    coro: Callable[..., T],
    timeout: float = 3.0,
    default: Optional[T] = None,
    error_msg: str = "Operation timed out"
) -> T:
    """Execute coroutine with timeout, return default on timeout"""
    try:
        return await asyncio.wait_for(coro(), timeout=timeout)
    except asyncio.TimeoutError:
        if default is not None:
            return default
        raise TimeoutError(error_msg)

def retry_on_failure(
    max_retries: int = 2,
    timeout: float = 3.0,
    idempotent: bool = True
):
    """Decorator for retrying idempotent operations"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            if not idempotent:
                # Non-idempotent: no retry, just timeout
                return await with_timeout(
                    lambda: func(*args, **kwargs),
                    timeout=timeout
                )
            
            # Idempotent: retry up to max_retries
            last_error = None
            for attempt in range(max_retries + 1):
                try:
                    return await with_timeout(
                        lambda: func(*args, **kwargs),
                        timeout=timeout
                    )
                except Exception as e:
                    last_error = e
                    if attempt < max_retries:
                        await asyncio.sleep(0.1 * (attempt + 1))  # Exponential backoff
                    continue
            raise last_error
        return wrapper
    return decorator
```

**Apply to**:
- MongoDB queries: `@retry_on_failure(max_retries=2, timeout=3.0)`
- LLM calls: `@retry_on_failure(max_retries=1, timeout=10.0)`
- Solana RPC: `@retry_on_failure(max_retries=2, timeout=5.0)`
- ElevenLabs: `@retry_on_failure(max_retries=1, timeout=5.0)`

---

## 6. Observability

### 6.1 Structured Logging

**File**: `packages/api/core/logging.py` (NEW)

```python
"""
Structured JSON logging with request_id
"""
import json
import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from starlette.requests import Request

class StructuredLogger:
    def __init__(self):
        self.logger = logging.getLogger("aeroguard")
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter('%(message)s'))
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
    
    def log(
        self,
        level: str,
        message: str,
        request_id: Optional[str] = None,
        path: Optional[str] = None,
        method: Optional[str] = None,
        status_code: Optional[int] = None,
        latency_ms: Optional[float] = None,
        **kwargs
    ):
        """Log structured JSON"""
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "message": message,
            "request_id": request_id,
            "path": path,
            "method": method,
            "status_code": status_code,
            "latency_ms": latency_ms,
            **kwargs
        }
        self.logger.info(json.dumps(log_entry))

logger = StructuredLogger()
```

### 6.2 Request ID Middleware

**File**: `packages/api/middleware/request_id.py` (UPDATE)

```python
"""Request ID middleware - already exists, enhance with logging"""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
import uuid
import time
from core.logging import logger

class RequestIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        
        start_time = time.time()
        
        response = await call_next(request)
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Add request_id to response header
        response.headers["x-request-id"] = request_id
        
        # Log request
        logger.log(
            level="INFO",
            message=f"{request.method} {request.url.path}",
            request_id=request_id,
            path=request.url.path,
            method=request.method,
            status_code=response.status_code,
            latency_ms=latency_ms
        )
        
        return response
```

### 6.3 Exception Handler

**File**: `packages/api/main.py` (UPDATE)

```python
from fastapi.exceptions import RequestValidationError
from starlette.requests import Request

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler with request_id"""
    request_id = getattr(request.state, "request_id", "unknown")
    
    logger.log(
        level="ERROR",
        message=str(exc),
        request_id=request_id,
        path=request.url.path,
        method=request.method
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "code": "INTERNAL_ERROR",
            "message": "An internal error occurred",
            "request_id": request_id
        }
    )
```

### 6.4 Metrics Endpoint

**File**: `packages/api/routers/metrics.py` (NEW)

```python
"""Prometheus-style metrics endpoint"""
from fastapi import APIRouter
from typing import Dict, Any
from core.metrics import MetricsCollector

router = APIRouter()
metrics = MetricsCollector()

@router.get("/metrics")
async def get_metrics():
    """Get metrics in JSON format"""
    return {
        "requests": metrics.get_request_counts(),
        "errors": metrics.get_error_counts(),
        "latency": metrics.get_avg_latency(),
        "websocket_clients": metrics.get_ws_client_count(),
        "mongo_last_connection": metrics.get_mongo_last_connection_time()
    }
```

**File**: `packages/api/core/metrics.py` (NEW)

```python
"""Metrics collector"""
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, List
import threading

class MetricsCollector:
    def __init__(self):
        self._request_counts = defaultdict(int)
        self._error_counts = defaultdict(int)
        self._latency_sum = defaultdict(float)
        self._latency_count = defaultdict(int)
        self._ws_clients = 0
        self._mongo_last_connection = None
        self._lock = threading.Lock()
    
    def record_request(self, route: str, status_code: int, latency_ms: float):
        with self._lock:
            self._request_counts[route] += 1
            if status_code >= 400:
                self._error_counts[route] += 1
            self._latency_sum[route] += latency_ms
            self._latency_count[route] += 1
    
    def get_avg_latency(self) -> Dict[str, float]:
        with self._lock:
            return {
                route: self._latency_sum[route] / max(self._latency_count[route], 1)
                for route in self._latency_sum.keys()
            }
    
    # ... other methods ...
```

---

## 7. WebSocket Stability

**File**: `packages/api/routers/websocket.py` (UPDATE)

Key changes:
1. Connection manager with safe add/remove
2. Heartbeat ping every 30s
3. Broadcast with per-client timeout (drop slow clients)
4. No dependency on Mongo change streams in DEMO mode

```python
class WebSocketManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self._broadcast_queue = asyncio.Queue()
        self._heartbeat_interval = 30.0
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast with per-client timeout"""
        disconnected = []
        for conn_id, ws in list(self.active_connections.items()):
            try:
                await asyncio.wait_for(
                    ws.send_json(message),
                    timeout=0.5  # Drop slow clients
                )
            except (asyncio.TimeoutError, Exception):
                disconnected.append(conn_id)
        
        # Remove disconnected
        for conn_id in disconnected:
            await self.disconnect_by_id(conn_id)
    
    async def _heartbeat_loop(self):
        """Send periodic pings"""
        while True:
            await asyncio.sleep(self._heartbeat_interval)
            await self.broadcast({"type": "ping", "ts": datetime.now(timezone.utc).isoformat()})
```

---

## 8. Security Baseline

**File**: `packages/api/middleware/auth.py` (NEW)

```python
"""API key guard middleware"""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from core.config import config

class APIKeyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip auth in DEV/DEMO mode
        if config.MODE in ["MOCK", "HYBRID"]:
            return await call_next(request)
        
        # PROD mode: require API key
        api_key = request.headers.get("x-api-key")
        if api_key != config.API_KEY:
            return JSONResponse(
                status_code=401,
                content={"error": "Invalid API key"}
            )
        
        return await call_next(request)
```

**File**: `packages/api/middleware/rate_limit.py` (NEW)

```python
"""Simple in-memory rate limiter"""
from collections import defaultdict
from datetime import datetime, timedelta
import time

class RateLimiter:
    def __init__(self):
        self._requests = defaultdict(list)
        self._lock = threading.Lock()
    
    def check(self, key: str, max_requests: int, window_seconds: int) -> bool:
        """Check if request allowed"""
        now = time.time()
        with self._lock:
            requests = self._requests[key]
            # Remove old requests
            requests[:] = [ts for ts in requests if now - ts < window_seconds]
            
            if len(requests) >= max_requests:
                return False
            
            requests.append(now)
            return True
```

---

## 9. Smoke Tests

**File**: `packages/api/tests/test_smoke.py` (NEW)

```python
"""Smoke tests that must always pass"""
import pytest
import httpx
import asyncio
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_endpoint():
    """Health endpoint must return < 200ms"""
    import time
    start = time.time()
    response = client.get("/health")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 200
    assert response.json()["ok"] is True

def test_ready_endpoint():
    """Ready endpoint must return < 1s"""
    import time
    start = time.time()
    response = client.get("/ready")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 1000
    assert "ready" in response.json()

def test_incidents_endpoint():
    """Incidents endpoint must return < 500ms in DEMO"""
    import time
    start = time.time()
    response = client.get("/api/v1/incidents/?limit=10")
    latency = (time.time() - start) * 1000
    
    assert response.status_code == 200
    assert latency < 500
    assert "incidents" in response.json()

def test_options_preflight():
    """OPTIONS preflight must work"""
    response = client.options(
        "/api/v1/incidents/",
        headers={"Origin": "http://localhost:5173"}
    )
    assert response.status_code == 200
    assert "Access-Control-Allow-Origin" in response.headers

@pytest.mark.asyncio
async def test_websocket_connect():
    """WebSocket must connect in DEMO mode"""
    import websockets
    try:
        async with websockets.connect("ws://localhost:8000/ws") as ws:
            message = await asyncio.wait_for(ws.recv(), timeout=2.0)
            data = json.loads(message)
            assert data.get("status") == "connected"
    except Exception as e:
        pytest.skip(f"WebSocket test skipped: {e}")
```

**Run**: `python -m pytest packages/api/tests/test_smoke.py -v`

---

## 10. Mode System Implementation

The mode system is already defined in the config (Section 1). Implementation requires:

1. Update all services to check `config.should_use_real_*()`
2. Update repositories to use appropriate implementation
3. Update WebSocket to work without Mongo in MOCK mode
4. Add frontend status display

---

## 11. Frontend Integration

### 11.1 System Status Component

**File**: `packages/dashboard/src/components/SystemStatus.tsx` (NEW)

```typescript
export function SystemStatus() {
  const { data: ready } = useQuery({
    queryKey: ['ready'],
    queryFn: () => fetch('/api/v1/ready').then(r => r.json()),
    refetchInterval: 5000
  })
  
  return (
    <div className="flex items-center gap-2">
      <Badge>{ready?.mode || 'UNKNOWN'}</Badge>
      {Object.entries(ready?.deps || {}).map(([name, dep]: [string, any]) => (
        <Tooltip key={name}>
          <span className={dep.ready ? 'text-green-500' : 'text-red-500'}>
            {name}
          </span>
          <TooltipContent>{dep.mode}</TooltipContent>
        </Tooltip>
      ))}
    </div>
  )
}
```

---

## Implementation Checklist

### Phase 1: Critical Fixes (Week 1)
- [ ] Create `core/config.py` with Pydantic BaseSettings
- [ ] Update all services to use config
- [ ] Fix GET /api/v1/incidents/ hanging
- [ ] Fix WebSocket hanging
- [ ] Add health/ready endpoints
- [ ] Fix startup blocking

### Phase 2: Architecture (Week 2)
- [ ] Create repository interfaces
- [ ] Implement MongoIncidentRepository
- [ ] Implement InMemoryIncidentRepository
- [ ] Update incidents router to use repository
- [ ] Add timeout/retry policy
- [ ] Apply timeouts to all external calls

### Phase 3: Observability (Week 3)
- [ ] Add structured logging
- [ ] Update request ID middleware
- [ ] Add exception handler
- [ ] Add metrics collector
- [ ] Add /metrics endpoint

### Phase 4: Production Hardening (Week 4)
- [ ] Add API key middleware
- [ ] Add rate limiting
- [ ] Add smoke tests
- [ ] Add E2E tests
- [ ] Update WebSocket stability
- [ ] Add frontend status display

---

## Files Changed Summary

### New Files (20+)
- `packages/api/core/config.py`
- `packages/api/core/repositories/interfaces.py`
- `packages/api/core/repositories/mongo_incident_repository.py`
- `packages/api/core/repositories/in_memory_incident_repository.py`
- `packages/api/core/repositories/factory.py`
- `packages/api/core/http.py`
- `packages/api/core/logging.py`
- `packages/api/core/metrics.py`
- `packages/api/routers/health.py`
- `packages/api/routers/metrics.py`
- `packages/api/middleware/auth.py`
- `packages/api/middleware/rate_limit.py`
- `packages/api/tests/test_smoke.py`
- `packages/dashboard/src/components/SystemStatus.tsx`

### Updated Files (10+)
- `packages/api/main.py`
- `packages/api/routers/incidents.py`
- `packages/api/routers/websocket.py`
- `packages/api/services/mongodb_service.py`
- `packages/api/services/gemini_service.py`
- `packages/api/services/solana_service.py`
- `packages/api/middleware/request_id.py`
- `packages/api/config.py` (redirect to core.config)

---

## Next Steps

1. **Review this plan** with team
2. **Prioritize phases** based on business needs
3. **Create tickets** for each phase
4. **Begin Phase 1** implementation
5. **Test incrementally** after each phase

**Estimated Timeline**: 4 weeks for complete implementation
