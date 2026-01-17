"""
Security Middleware and Utilities

Production-grade security features including rate limiting, input sanitization,
and request validation.
"""

import time
import hashlib
import logging
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Optional
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from .config import get_settings


logger = logging.getLogger(__name__)


@dataclass
class RateLimitEntry:
    """Tracks rate limit state for an IP address."""
    count: int = 0
    window_start: float = 0.0


class RateLimiter:
    """
    In-memory rate limiter for API endpoints.
    
    For production, consider using Redis for distributed rate limiting.
    """
    
    def __init__(self, requests_per_window: int = 100, window_seconds: int = 60):
        self.requests_per_window = requests_per_window
        self.window_seconds = window_seconds
        self._entries: Dict[str, RateLimitEntry] = defaultdict(RateLimitEntry)
    
    def _get_client_id(self, request: Request) -> str:
        """Get unique client identifier from request."""
        # Use X-Forwarded-For for proxied requests
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            client_ip = forwarded.split(",")[0].strip()
        else:
            client_ip = request.client.host if request.client else "unknown"
        
        # Hash for privacy
        return hashlib.sha256(client_ip.encode()).hexdigest()[:16]
    
    def is_allowed(self, request: Request) -> tuple[bool, dict]:
        """
        Check if request is allowed under rate limit.
        
        Returns:
            (is_allowed, headers) tuple
        """
        settings = get_settings()
        client_id = self._get_client_id(request)
        now = time.time()
        
        entry = self._entries[client_id]
        
        # Reset window if expired
        if now - entry.window_start > self.window_seconds:
            entry.count = 0
            entry.window_start = now
        
        # Check limit
        remaining = self.requests_per_window - entry.count
        reset_time = int(entry.window_start + self.window_seconds)
        
        headers = {
            "X-RateLimit-Limit": str(self.requests_per_window),
            "X-RateLimit-Remaining": str(max(0, remaining - 1)),
            "X-RateLimit-Reset": str(reset_time),
        }
        
        if entry.count >= self.requests_per_window:
            return False, headers
        
        entry.count += 1
        return True, headers


# Global rate limiter instance
settings = get_settings()
rate_limiter = RateLimiter(
    requests_per_window=settings.RATE_LIMIT_REQUESTS,
    window_seconds=settings.RATE_LIMIT_WINDOW
)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware to enforce rate limiting on API endpoints."""
    
    async def dispatch(self, request: Request, call_next):
        # Only rate limit API endpoints
        if request.url.path.startswith("/api/"):
            allowed, headers = rate_limiter.is_allowed(request)
            
            if not allowed:
                logger.warning(f"Rate limit exceeded for {request.client.host}")
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Too many requests. Please slow down."},
                    headers=headers
                )
            
            response = await call_next(request)
            
            # Add rate limit headers to response
            for key, value in headers.items():
                response.headers[key] = value
            
            return response
        
        return await call_next(request)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""
    
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Content Security Policy (adjust as needed)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "script-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "connect-src 'self'"
        )
        
        return response


def sanitize_code_input(code: str, max_length: int = 50000) -> str:
    """
    Sanitize code input to prevent potential issues.
    
    Args:
        code: Raw code input from user
        max_length: Maximum allowed length
        
    Returns:
        Sanitized code string
        
    Raises:
        ValueError: If code is invalid or too long
    """
    if not code:
        raise ValueError("Code cannot be empty")
    
    # Strip whitespace
    code = code.strip()
    
    # Check length
    if len(code) > max_length:
        raise ValueError(f"Code exceeds maximum length of {max_length} characters")
    
    # Check for null bytes (potential security issue)
    if "\x00" in code:
        raise ValueError("Code contains invalid characters")
    
    return code


def validate_request_size(content_length: Optional[int], max_size: int = 1024 * 1024) -> bool:
    """
    Validate request content length.
    
    Args:
        content_length: Content-Length header value
        max_size: Maximum allowed size in bytes (default 1MB)
        
    Returns:
        True if valid
        
    Raises:
        HTTPException: If request is too large
    """
    if content_length and content_length > max_size:
        raise HTTPException(
            status_code=413,
            detail=f"Request too large. Maximum size is {max_size // 1024}KB"
        )
    return True
