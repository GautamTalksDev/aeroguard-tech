"""
Prometheus-style metrics endpoint
"""
from fastapi import APIRouter
from core.metrics import metrics

router = APIRouter()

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
