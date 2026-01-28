"""
CORS OPTIONS middleware to ensure preflight requests never hang
"""
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response as StarletteResponse
import asyncio
from core.config import config


class CORSOptionsMiddleware(BaseHTTPMiddleware):
    """
    Middleware to handle OPTIONS requests immediately without hanging
    FastAPI CORS middleware handles this, but we add explicit timeout protection
    """
    
    async def dispatch(self, request: Request, call_next):
        # Handle OPTIONS preflight requests immediately
        if request.method == "OPTIONS":
            # Get origin from request
            origin = request.headers.get("Origin", "")
            # Check if origin is allowed
            allowed_origins = config.cors_origins_list
            if origin in allowed_origins or "*" in allowed_origins:
                allow_origin = origin if origin else "*"
            else:
                allow_origin = allowed_origins[0] if allowed_origins else "*"
            
            # Return immediately with CORS headers
            response = StarletteResponse(
                status_code=200,
                headers={
                    "Access-Control-Allow-Origin": allow_origin,
                    "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
                    "Access-Control-Allow-Headers": request.headers.get("Access-Control-Request-Headers", "*"),
                    "Access-Control-Allow-Credentials": "true",
                    "Access-Control-Max-Age": "86400",  # 24 hours
                }
            )
            return response
        
        # For non-OPTIONS requests, proceed normally
        # Add timeout protection to prevent hanging
        try:
            response = await asyncio.wait_for(
                call_next(request),
                timeout=30.0  # 30 second max for any request
            )
            # Add CORS headers to response
            origin = request.headers.get("Origin", "")
            allowed_origins = config.cors_origins_list
            if origin in allowed_origins or "*" in allowed_origins:
                allow_origin = origin if origin else "*"
            else:
                allow_origin = allowed_origins[0] if allowed_origins else "*"
            
            # Add CORS headers to response
            response.headers["Access-Control-Allow-Origin"] = allow_origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = "*"
            
            return response
        except asyncio.TimeoutError:
            # Request took too long, return timeout error
            return StarletteResponse(
                status_code=504,
                content="Request timeout",
                headers={
                    "X-Timeout": "true",
                    "Access-Control-Allow-Origin": request.headers.get("Origin", "*"),
                }
            )