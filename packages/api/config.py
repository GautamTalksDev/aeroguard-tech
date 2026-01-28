"""
Configuration loader - redirects to core.config for backward compatibility
"""
# Import from core.config
from core.config import config as _config, Mode, AppConfig

# Re-export for backward compatibility
config = _config
ConfigError = Exception  # For backward compatibility

# Legacy compatibility methods
class Config:
    """Legacy config wrapper"""
    @staticmethod
    def is_prod_realtime():
        return _config.is_real_mode()
    
    @staticmethod
    def is_demo_mode():
        return _config.is_hybrid_mode() or _config.is_mock_mode()
    
    @staticmethod
    def validate_and_raise(strict=False):
        if strict:
            errors = _config.validate_prod()
            if errors:
                raise Exception("\n".join(errors))

# Export config as before
__all__ = ["config", "Config", "ConfigError"]
