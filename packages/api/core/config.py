"""
Production-grade configuration system using Pydantic BaseSettings
Supports MOCK, HYBRID, REAL modes with per-integration toggles
"""
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator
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
else:
    # Try parent directory
    parent_env = Path(__file__).parent.parent.parent / ".env"
    if parent_env.exists():
        try:
            load_dotenv(parent_env, override=True)
        except Exception as e:
            print(f"[WARN] Error loading parent .env: {e}")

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
    GEMINI_MODEL: str = Field(default="gemini-1.5-flash", env="GEMINI_MODEL")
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
    CORS_ORIGINS: str = Field(default="http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000")
    API_KEY: Optional[str] = Field(default=None)  # For API key guard
    
    # Feature Flags
    USE_REAL_EMBEDDINGS: bool = Field(default=False)
    EMBEDDING_MODEL: str = Field(default="all-MiniLM-L6-v2")
    
    # Version
    VERSION: str = Field(default="1.0.0")
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as a list"""
        if isinstance(self.CORS_ORIGINS, list):
            return self.CORS_ORIGINS
        if isinstance(self.CORS_ORIGINS, str):
            return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
        return ["http://localhost:5173", "http://localhost:3000"]
    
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
    
    def should_use_real_snowflake(self) -> bool:
        """Determine if Snowflake should be real"""
        if self.is_mock_mode():
            return False
        if self.is_real_mode():
            return self.USE_REAL_SNOWFLAKE and bool(self.SNOWFLAKE_ACCOUNT)
        return self.USE_REAL_SNOWFLAKE and bool(self.SNOWFLAKE_ACCOUNT)
    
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
