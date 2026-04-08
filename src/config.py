"""
Centralized configuration management for Healthcare Virtual Assistant.

This module manages all API keys, credentials, and configuration settings
loaded from environment variables, ensuring no secrets are hardcoded.
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Central configuration class for the application."""
    
    # Google Gemini AI Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    
    # Email Configuration
    EMAIL_SENDER: str = os.getenv("EMAIL_SENDER", "ravipriya2109@gmail.com")
    EMAIL_PASSWORD: str = os.getenv("EMAIL_PASSWORD", "")
    SMTP_SERVER: str = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    
    # Google Calendar API Configuration
    CREDENTIALS_PATH: str = os.getenv("CREDENTIALS_PATH", "credentials.json")
    TOKEN_PATH: str = os.getenv("TOKEN_PATH", "token.json")
    
    # GROQ API Configuration (if used)
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    
    # Application Settings
    APP_NAME: str = os.getenv("APP_NAME", "Healthcare Virtual Assistant")
    DEBUG_MODE: bool = os.getenv("DEBUG_MODE", "False").lower() == "true"
    
    # Doctor/Admin Contact
    DOCTOR_EMAIL: str = os.getenv("DOCTOR_EMAIL", "")
    
    @classmethod
    def validate(cls) -> list[str]:
        """
        Validate that all required configuration values are set.
        
        Returns:
            List of missing or invalid configuration keys
        """
        errors = []
        
        if not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY is not set")
        
        if not cls.EMAIL_SENDER:
            errors.append("EMAIL_SENDER is not set")
            
        if not cls.EMAIL_PASSWORD:
            errors.append("EMAIL_PASSWORD is not set")
            
        if not cls.DOCTOR_EMAIL:
            errors.append("DOCTOR_EMAIL is not set (required for appointment notifications)")
        
        return errors
    
    @classmethod
    def get_gemini_config(cls) -> dict:
        """Get Gemini AI configuration."""
        return {
            "api_key": cls.GEMINI_API_KEY,
            "model": cls.GEMINI_MODEL
        }
    
    @classmethod
    def get_email_config(cls) -> dict:
        """Get email configuration."""
        return {
            "sender": cls.EMAIL_SENDER,
            "password": cls.EMAIL_PASSWORD,
            "smtp_server": cls.SMTP_SERVER,
            "smtp_port": cls.SMTP_PORT
        }


def get_config() -> Config:
    """
    Get the application configuration instance.
    
    Returns:
        Config instance
        
    Raises:
        ValueError: If required configuration is missing
    """
    errors = Config.validate()
    if errors:
        error_message = "Configuration errors found:\n" + "\n".join(f"  - {err}" for err in errors)
        raise ValueError(error_message)
    
    return Config


# Convenience function to check if config is valid without raising exception
def is_config_valid() -> tuple[bool, list[str]]:
    """
    Check if configuration is valid.
    
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = Config.validate()
    return len(errors) == 0, errors
