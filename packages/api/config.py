"""
<<<<<<< HEAD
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
=======
Configuration loader and validator for AeroGuard API
Validates required environment variables at startup and provides clear error messages
"""
import os
from typing import Optional, List
from dotenv import load_dotenv
from pathlib import Path

# Load .env file if it exists
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)
else:
    # Try loading from parent directory
    parent_env = Path(__file__).parent.parent / ".env"
    if parent_env.exists():
        load_dotenv(parent_env)
    else:
        load_dotenv()  # Load from current directory or system env


class ConfigError(Exception):
    """Raised when configuration validation fails"""
    pass


class Config:
    """Centralized configuration with validation"""
    
    # AI Services
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-pro")
    USE_MOCK_GEMINI: bool = os.getenv("USE_MOCK_GEMINI", "false").lower() == "true"
    
    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")
    USE_MOCK_OPENROUTER: bool = os.getenv("USE_MOCK_OPENROUTER", "false").lower() == "true"
    
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
    USE_MOCK_ELEVENLABS: bool = os.getenv("USE_MOCK_ELEVENLABS", "false").lower() == "true"
    
    # Database
    MONGODB_URI: str = os.getenv("MONGODB_URI", "")
    MONGODB_DB: str = os.getenv("MONGODB_DB", "aeroguard")
    USE_MOCK_MONGODB: bool = os.getenv("USE_MOCK_MONGODB", "false").lower() == "true"
    
    # Solana
    SOLANA_RPC_URL: str = os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")
    SOLANA_NETWORK: str = os.getenv("SOLANA_NETWORK", "mainnet-beta")
    USE_MOCK_SOLANA: bool = os.getenv("USE_MOCK_SOLANA", "false").lower() == "true"
    SOLANA_MOCK: bool = os.getenv("SOLANA_MOCK", "false").lower() == "true"
    SOLANA_WALLET_SECRET: Optional[str] = os.getenv("SOLANA_WALLET_SECRET", None)
    
    # Server
    CORS_ORIGINS: List[str] = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000").split(",")
    
    # Feature Flags
    USE_REAL_EMBEDDINGS: bool = os.getenv("USE_REAL_EMBEDDINGS", "true").lower() == "true"
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    
    # Mode Configuration
    MODE: str = os.getenv("MODE", "DEMO")  # DEMO or PROD_REALTIME
    
    @classmethod
    def is_prod_realtime(cls) -> bool:
        """Check if running in production real-time mode"""
        return cls.MODE == "PROD_REALTIME"
    
    @classmethod
    def is_demo_mode(cls) -> bool:
        """Check if running in demo mode"""
        return cls.MODE == "DEMO"
    
    @classmethod
    def validate(cls, strict: bool = False) -> List[str]:
        """
        Validate configuration and return list of warnings/errors
        
        Args:
            strict: If True, treat missing required vars as errors. If False, only warn.
        
        Returns:
            List of warning/error messages (empty if all valid)
        """
        issues = []
        
        # Validate Gemini
        if not cls.USE_MOCK_GEMINI:
            if not cls.GEMINI_API_KEY:
                msg = "GEMINI_API_KEY is required when USE_MOCK_GEMINI=false"
                if strict:
                    issues.append(f"ERROR: {msg}")
                else:
                    issues.append(f"WARNING: {msg} - Gemini will use mock mode")
        
        # Validate OpenRouter
        if not cls.USE_MOCK_OPENROUTER:
            if not cls.OPENROUTER_API_KEY:
                msg = "OPENROUTER_API_KEY is required when USE_MOCK_OPENROUTER=false"
                if strict:
                    issues.append(f"ERROR: {msg}")
                else:
                    issues.append(f"WARNING: {msg} - OpenRouter will use mock mode")
        
        # Validate MongoDB
        if not cls.USE_MOCK_MONGODB:
            if not cls.MONGODB_URI:
                msg = "MONGODB_URI is required when USE_MOCK_MONGODB=false"
                if strict:
                    issues.append(f"ERROR: {msg}")
                else:
                    issues.append(f"WARNING: {msg} - MongoDB will use mock mode")
            elif not cls.MONGODB_URI.startswith(("mongodb://", "mongodb+srv://")):
                issues.append(f"WARNING: MONGODB_URI should start with 'mongodb://' or 'mongodb+srv://'")
        
        # Validate ElevenLabs (if needed in future)
        if not cls.USE_MOCK_ELEVENLABS:
            if not cls.ELEVENLABS_API_KEY:
                msg = "ELEVENLABS_API_KEY is required when USE_MOCK_ELEVENLABS=false"
                if strict:
                    issues.append(f"ERROR: {msg}")
                else:
                    issues.append(f"WARNING: {msg} - ElevenLabs will use mock mode")
        
        # Validate Solana
        if not cls.USE_MOCK_SOLANA:
            if not cls.SOLANA_RPC_URL:
                issues.append("WARNING: SOLANA_RPC_URL is empty - using default mainnet URL")
            elif not cls.SOLANA_RPC_URL.startswith(("http://", "https://")):
                issues.append("WARNING: SOLANA_RPC_URL should be a valid HTTP/HTTPS URL")
        
        # Validate CORS
        if not cls.CORS_ORIGINS:
            issues.append("WARNING: CORS_ORIGINS is empty - API may reject all requests")
        
        # PROD_REALTIME mode enforcement
        if cls.is_prod_realtime():
            # In PROD_REALTIME, all services must be real (no mocks)
            if cls.USE_MOCK_GEMINI:
                issues.append("ERROR: MODE=PROD_REALTIME requires USE_MOCK_GEMINI=false")
            if cls.USE_MOCK_MONGODB:
                issues.append("ERROR: MODE=PROD_REALTIME requires USE_MOCK_MONGODB=false")
            if cls.USE_MOCK_ELEVENLABS:
                issues.append("ERROR: MODE=PROD_REALTIME requires USE_MOCK_ELEVENLABS=false")
            if cls.USE_MOCK_SOLANA:
                issues.append("ERROR: MODE=PROD_REALTIME requires USE_MOCK_SOLANA=false")
            
            # All API keys must be present
            if not cls.GEMINI_API_KEY:
                issues.append("ERROR: MODE=PROD_REALTIME requires GEMINI_API_KEY")
            if not cls.MONGODB_URI:
                issues.append("ERROR: MODE=PROD_REALTIME requires MONGODB_URI")
            if not cls.ELEVENLABS_API_KEY:
                issues.append("ERROR: MODE=PROD_REALTIME requires ELEVENLABS_API_KEY")
        
        return issues
    
    @classmethod
    def validate_and_raise(cls, strict: bool = False) -> None:
        """
        Validate configuration and raise ConfigError if issues found
        
        Args:
            strict: If True, treat missing required vars as errors
        
        Raises:
            ConfigError: If validation fails
        """
        issues = cls.validate(strict=strict)
        
        if issues:
            errors = [issue for issue in issues if issue.startswith("ERROR")]
            warnings = [issue for issue in issues if not issue.startswith("ERROR")]
            
            if errors:
                error_msg = "Configuration validation failed:\n" + "\n".join(errors)
                if warnings:
                    error_msg += "\n\nWarnings:\n" + "\n".join(warnings)
                raise ConfigError(error_msg)
            elif warnings and strict:
                # In strict mode, warnings are also errors
                error_msg = "Configuration validation warnings (strict mode):\n" + "\n".join(warnings)
                raise ConfigError(error_msg)
            else:
                # Just print warnings
                print("Configuration warnings:")
                for warning in warnings:
                    print(f"  {warning}")
    
    @classmethod
    def get_summary(cls) -> dict:
        """Get a summary of current configuration (without secrets)"""
        return {
            "gemini": {
                "enabled": not cls.USE_MOCK_GEMINI,
                "model": cls.GEMINI_MODEL,
                "api_key_set": bool(cls.GEMINI_API_KEY)
            },
            "openrouter": {
                "enabled": not cls.USE_MOCK_OPENROUTER,
                "model": cls.OPENROUTER_MODEL,
                "api_key_set": bool(cls.OPENROUTER_API_KEY)
            },
            "elevenlabs": {
                "enabled": not cls.USE_MOCK_ELEVENLABS,
                "api_key_set": bool(cls.ELEVENLABS_API_KEY)
            },
            "mongodb": {
                "enabled": not cls.USE_MOCK_MONGODB,
                "database": cls.MONGODB_DB,
                "uri_set": bool(cls.MONGODB_URI)
            },
            "solana": {
                "enabled": not cls.USE_MOCK_SOLANA,
                "network": cls.SOLANA_NETWORK,
                "rpc_url": cls.SOLANA_RPC_URL,
                "wallet_configured": bool(cls.SOLANA_WALLET_SECRET)
            },
            "cors": {
                "origins": cls.CORS_ORIGINS
            },
            "embeddings": {
                "use_real": cls.USE_REAL_EMBEDDINGS,
                "model": cls.EMBEDDING_MODEL
            }
        }


# Create a singleton instance
config = Config()

>>>>>>> bcadbfbbaab7d284e24cb2f7f46a6740a3a40019
