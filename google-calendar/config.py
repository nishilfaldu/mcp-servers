"""
Google MCP Configuration
Environment variables and application settings.
"""

import os
from typing import Optional


class Config:
    """Application configuration."""

    # API Settings
    API_TITLE = "Google MCP HTTP API"
    API_VERSION = "1.0.0"
    API_DESCRIPTION = "Comprehensive Google Calendar management tools"

    # CORS Settings
    CORS_ORIGINS = ["*"]
    CORS_ALLOW_CREDENTIALS = True
    CORS_ALLOW_METHODS = ["*"]
    CORS_ALLOW_HEADERS = ["*"]

    # Google Calendar API Settings
    CALENDAR_API_BASE = "https://www.googleapis.com/calendar/v3"

    # Pagination defaults
    DEFAULT_PAGE_SIZE = 50
    MAX_PAGE_SIZE = 100

    @staticmethod
    def get_env(key: str, default: Optional[str] = None) -> Optional[str]:
        """Get environment variable value."""
        return os.getenv(key, default)


# Global config instance
config = Config()
