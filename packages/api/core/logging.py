"""
Structured JSON logging with request_id
"""
import json
import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any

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
        }
        
        if request_id:
            log_entry["request_id"] = request_id
        if path:
            log_entry["path"] = path
        if method:
            log_entry["method"] = method
        if status_code is not None:
            log_entry["status_code"] = status_code
        if latency_ms is not None:
            log_entry["latency_ms"] = latency_ms
        
        # Add any additional kwargs
        log_entry.update(kwargs)
        
        self.logger.info(json.dumps(log_entry))
    
    def info(self, message: str, **kwargs):
        """Log info level"""
        self.log("INFO", message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error level"""
        self.log("ERROR", message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning level"""
        self.log("WARN", message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug level"""
        self.log("DEBUG", message, **kwargs)

# Global logger instance
logger = StructuredLogger()
