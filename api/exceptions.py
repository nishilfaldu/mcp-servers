"""
Custom exceptions for Google API operations.
"""


class GoogleAPIError(Exception):
    """Base exception for Google API errors."""

    def __init__(self, message: str, status_code: int = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class AuthenticationError(GoogleAPIError):
    """Raised when authentication fails."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, status_code=401)


class NotFoundError(GoogleAPIError):
    """Raised when a resource is not found."""

    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class ValidationError(GoogleAPIError):
    """Raised when request validation fails."""

    def __init__(self, message: str):
        super().__init__(message, status_code=400)
