"""
API key guard middleware
"""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from core.config import config

class APIKeyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip auth in MOCK/HYBRID mode
        if config.MODE.value in ["MOCK", "HYBRID"]:
            return await call_next(request)
        
        # REAL mode: require API key
        if not config.API_KEY:
            # No API key configured, allow all
            return await call_next(request)
        
        api_key = request.headers.get("x-api-key")
        if api_key != config.API_KEY:
            return JSONResponse(
                status_code=401,
                content={
                    "code": "UNAUTHORIZED",
                    "message": "Invalid API key",
                    "request_id": getattr(request.state, "request_id", "unknown")
                }
            )
        
        return await call_next(request)
