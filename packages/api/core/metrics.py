"""
Metrics collector for Prometheus-style metrics
"""
from collections import defaultdict
from datetime import datetime, timezone
from typing import Dict, Optional
import threading

class MetricsCollector:
    def __init__(self):
        self._request_counts = defaultdict(int)
        self._error_counts = defaultdict(int)
        self._latency_sum = defaultdict(float)
        self._latency_count = defaultdict(int)
        self._ws_clients = 0
        self._mongo_last_connection: Optional[datetime] = None
        self._lock = threading.Lock()
    
    def record_request(self, route: str, status_code: int, latency_ms: float):
        """Record a request"""
        with self._lock:
            self._request_counts[route] += 1
            if status_code >= 400:
                self._error_counts[route] += 1
            self._latency_sum[route] += latency_ms
            self._latency_count[route] += 1
    
    def set_ws_client_count(self, count: int):
        """Set WebSocket client count"""
        with self._lock:
            self._ws_clients = count
    
    def set_mongo_last_connection(self, timestamp: datetime):
        """Set last MongoDB connection time"""
        with self._lock:
            self._mongo_last_connection = timestamp
    
    def get_request_counts(self) -> Dict[str, int]:
        """Get request counts by route"""
        with self._lock:
            return dict(self._request_counts)
    
    def get_error_counts(self) -> Dict[str, int]:
        """Get error counts by route"""
        with self._lock:
            return dict(self._error_counts)
    
    def get_avg_latency(self) -> Dict[str, float]:
        """Get average latency by route"""
        with self._lock:
            return {
                route: self._latency_sum[route] / max(self._latency_count[route], 1)
                for route in self._latency_sum.keys()
            }
    
    def get_ws_client_count(self) -> int:
        """Get WebSocket client count"""
        with self._lock:
            return self._ws_clients
    
    def get_mongo_last_connection_time(self) -> Optional[str]:
        """Get last MongoDB connection time as ISO string"""
        with self._lock:
            if self._mongo_last_connection:
                return self._mongo_last_connection.isoformat()
            return None

# Global metrics instance
metrics = MetricsCollector()
