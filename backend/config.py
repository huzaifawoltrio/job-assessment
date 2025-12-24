"""
Configuration module for the Healthcare API Assessment.
Loads environment variables and provides configuration classes.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration class with common settings."""
    
    # API Authentication
    API_KEY = os.getenv('API_KEY')
    API_BASE_URL = os.getenv('API_BASE_URL', 'https://assessment.ksensetech.com/api')
    
    # Flask settings
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # API retry settings (handles the ~8% failure rate)
    MAX_RETRIES = 5
    RETRY_DELAY = 1.0  # seconds between retries
    
    # Pagination defaults
    DEFAULT_PAGE_LIMIT = 20  # Max allowed by API


class DevelopmentConfig(Config):
    """Development-specific configuration."""
    DEBUG = True


class ProductionConfig(Config):
    """Production-specific configuration."""
    DEBUG = False
