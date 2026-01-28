import time
import uuid
<<<<<<< HEAD
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, Response
from core.logging import logger
from core.metrics import metrics
=======
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, Response

logger = logging.getLogger("api.middleware")
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019

class RequestIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Generate or get request ID
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        
        # Add to request state for logging
        request.state.request_id = request_id
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
<<<<<<< HEAD
        latency_ms = (time.time() - start_time) * 1000
        
        # Add headers to response
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{latency_ms:.2f}ms"
        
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
        
        # Record metrics
        route = f"{request.method} {request.url.path}"
        metrics.record_request(route, response.status_code, latency_ms)
=======
        process_time = (time.time() - start_time) * 1000
        
        # Add headers to response
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{process_time:.2f}ms"
>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
        
        return response
