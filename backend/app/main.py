"""
AI Sanity Check - FastAPI Application

A code hallucination detector that verifies AI-generated Python code
against official documentation.

Production-ready with security middleware, rate limiting, and structured logging.
"""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.exceptions import RequestValidationError

from .api.verify import router as verify_router
from .core.config import get_settings
from .core.embeddings import get_embeddings_manager
from .core.logging_config import setup_logging
from .core.security import RateLimitMiddleware, SecurityHeadersMiddleware


# Setup logging
logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup/shutdown."""
    # Startup
    settings = get_settings()
    manager = get_embeddings_manager()
    stats = manager.get_stats()
    
    logger.info("=" * 50)
    logger.info("AI Sanity Check Starting")
    logger.info(f"Environment: {'DEBUG' if settings.DEBUG else 'PRODUCTION'}")
    logger.info(f"Indexed functions: {stats['total_functions']}")
    logger.info("=" * 50)
    
    if stats['total_functions'] == 0:
        logger.warning("No documentation indexed. Run 'python scripts/index_docs.py' first.")
    
    yield
    
    # Shutdown
    logger.info("AI Sanity Check shutting down")


# Create FastAPI app
settings = get_settings()
app = FastAPI(
    title="AI Sanity Check",
    description="Verify AI-generated Python code against official documentation",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,  # Disable docs in production
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan
)

# Security middleware (order matters - first added = last executed)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
    expose_headers=["X-RateLimit-Limit", "X-RateLimit-Remaining", "X-RateLimit-Reset"]
)


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with user-friendly messages."""
    errors = exc.errors()
    if errors:
        first_error = errors[0]
        field = ".".join(str(loc) for loc in first_error.get("loc", []))
        message = first_error.get("msg", "Validation error")
        detail = f"{field}: {message}" if field else message
    else:
        detail = "Invalid request"
    
    return JSONResponse(
        status_code=422,
        content={"detail": detail, "errors": errors}
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler to prevent leaking internal errors."""
    logger.exception(f"Unhandled exception: {exc}")
    
    if settings.DEBUG:
        return JSONResponse(
            status_code=500,
            content={"detail": str(exc)}
        )
    
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected error occurred. Please try again."}
    )


# Include API routes
app.include_router(verify_router, prefix="/api", tags=["verification"])


# Frontend paths
FRONTEND_DIR = Path(__file__).parent.parent.parent / "frontend"


@app.get("/")
async def serve_frontend():
    """Serve the frontend HTML."""
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "AI Sanity Check API", "docs": "/docs" if settings.DEBUG else None}


@app.get("/styles.css")
async def serve_css():
    """Serve the CSS file."""
    css_path = FRONTEND_DIR / "styles.css"
    if css_path.exists():
        return FileResponse(css_path, media_type="text/css")
    return ""


@app.get("/script.js")
async def serve_js():
    """Serve the JavaScript file."""
    js_path = FRONTEND_DIR / "script.js"
    if js_path.exists():
        return FileResponse(js_path, media_type="application/javascript")
    return ""


@app.get("/api/stats")
async def get_stats():
    """Get documentation index statistics."""
    manager = get_embeddings_manager()
    return manager.get_stats()


@app.get("/api/health")
async def health_check():
    """
    Health check endpoint for monitoring and load balancers.
    
    Returns service status and basic metrics.
    """
    try:
        manager = get_embeddings_manager()
        stats = manager.get_stats()
        
        return {
            "status": "healthy",
            "service": "ai-sanity-check",
            "version": "1.0.0",
            "indexed_functions": stats["total_functions"],
            "checks": {
                "database": "ok" if stats["total_functions"] > 0 else "empty"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "service": "ai-sanity-check",
                "error": str(e) if settings.DEBUG else "Service unavailable"
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.HOST, port=settings.PORT)
