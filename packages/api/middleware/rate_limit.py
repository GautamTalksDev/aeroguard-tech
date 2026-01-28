"""
Simple in-memory rate limiter
"""
from collections import defaultdict
from typing import Dict
import time
import threading

class RateLimiter:
    def __init__(self):
        self._requests: Dict[str, list] = defaultdict(list)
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
    
    def reset(self, key: str):
        """Reset rate limit for a key"""
        with self._lock:
            if key in self._requests:
                del self._requests[key]

# Global rate limiter
rate_limiter = RateLimiter()
