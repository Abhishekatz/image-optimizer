"""
FormReady - Backend Configuration
https://formready.in

Centralized configuration for the FastAPI backend.
"""

from datetime import datetime
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    # App Metadata
    APP_NAME: str = "FormReady"
    APP_VERSION: str = "1.1.0"
    APP_DOMAIN: str = "formready.in"
    APP_DESCRIPTION: str = "Get your images form-ready in seconds"
    
    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8080
    DEBUG: bool = False
    
    # File Limits
    MAX_FILE_SIZE_MB: int = 10
    MAX_FILE_SIZE_BYTES: int = MAX_FILE_SIZE_MB * 1024 * 1024
    ALLOWED_FORMATS: list = ["png", "jpg", "jpeg", "webp"]
    ALLOWED_OUTPUT_FORMATS: list = ["JPEG", "PNG", "WEBP"]
    
    # Processing Settings
    MAX_QUALITY: int = 95
    MIN_QUALITY: int = 1
    COMPRESSION_ITERATIONS: int = 15
    COMPRESSION_TOLERANCE: float = 0.05
    MAX_UPSCALE_FACTOR: float = 4.0
    UPSCALE_INCREMENT: float = 0.2
    
    # UI Defaults
    DEFAULT_WIDTH_PX: int = 800
    DEFAULT_HEIGHT_PX: int = 600
    DEFAULT_DPI: int = 300
    DEFAULT_TARGET_KB: int = 100
    DEFAULT_EXPAND_KB: int = 200
    
    class Config:
        env_prefix = "FORMREADY_"


# Create settings instance
settings = Settings()

# Current year for copyright
CURRENT_YEAR = datetime.now().year
