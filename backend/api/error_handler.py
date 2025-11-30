"""Centralized error handling for FastAPI application."""
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
from datetime import datetime
from typing import Union

logger = logging.getLogger(__name__)


# Custom Exception Classes

class APIError(Exception):
    """Base API error class."""
    def __init__(self, message: str, status_code: int = 500, details: dict = None):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class DatabaseError(APIError):
    """Database-related errors."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=500, details=details)


class ValidationError(APIError):
    """Validation errors."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=400, details=details)


class NotFoundError(APIError):
    """Resource not found errors."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=404, details=details)


class AuthenticationError(APIError):
    """Authentication errors."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=401, details=details)


class RateLimitError(APIError):
    """Rate limiting errors."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=429, details=details)


# Error Response Builders

def build_error_response(
    error: Union[Exception, str],
    status_code: int = 500,
    details: dict = None
) -> dict:
    """Build standardized error response."""
    error_message = str(error) if isinstance(error, Exception) else error
    
    # Sanitize error messages in production (don't expose internal details)
    # For now, we'll include them for debugging
    
    return {
        "success": False,
        "message": "An error occurred processing your request",
        "data": None,
        "error": error_message,
        "details": details or {},
        "timestamp": datetime.utcnow().isoformat()
    }


# Exception Handlers

async def api_error_handler(request: Request, exc: APIError) -> JSONResponse:
    """Handle custom API errors."""
    logger.error(f"API Error: {exc.message} | Status: {exc.status_code} | Details: {exc.details}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content=build_error_response(exc.message, exc.status_code, exc.details)
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle FastAPI HTTP exceptions."""
    logger.error(f"HTTP Exception: {exc.detail} | Status: {exc.status_code}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content=build_error_response(exc.detail, exc.status_code)
    )


async def starlette_http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """Handle Starlette HTTP exceptions."""
    logger.error(f"Starlette HTTP Exception: {exc.detail} | Status: {exc.status_code}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content=build_error_response(exc.detail, exc.status_code)
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle request validation errors."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(x) for x in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    logger.error(f"Validation Error: {errors}")
    
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Validation error in request",
            "data": None,
            "error": "Invalid request parameters",
            "details": {"validation_errors": errors},
            "timestamp": datetime.utcnow().isoformat()
        }
    )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions."""
    logger.exception(f"Unexpected error: {str(exc)}")
    
    # In production, don't expose internal error details
    error_message = "An unexpected error occurred"
    
    return JSONResponse(
        status_code=500,
        content=build_error_response(error_message, 500, {"type": type(exc).__name__})
    )


def register_exception_handlers(app):
    """Register all exception handlers with the FastAPI app."""
    app.add_exception_handler(APIError, api_error_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, starlette_http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
    
    logger.info("✅ Exception handlers registered")
