"""
API Verify Endpoint

Handles code verification requests with proper validation and error handling.
"""

import logging
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field, field_validator
from typing import Optional

from ..core.verifier import verify_code
from ..core.security import sanitize_code_input, validate_request_size
from ..core.config import get_settings


logger = logging.getLogger(__name__)
router = APIRouter()


class VerifyRequest(BaseModel):
    """Request body for code verification."""
    code: str = Field(
        ..., 
        description="Python code to verify",
        min_length=1,
        max_length=50000
    )
    
    @field_validator('code')
    @classmethod
    def validate_code(cls, v):
        """Validate and sanitize code input."""
        settings = get_settings()
        return sanitize_code_input(v, max_length=settings.MAX_CODE_LENGTH)


class FunctionResult(BaseModel):
    """Result for a single function call."""
    function_call: str
    line_number: int
    status: str
    confidence: float
    message: str
    suggestions: list[str]
    matched_function: Optional[str]
    color: str


class VerifySummary(BaseModel):
    """Summary of verification results."""
    total_calls: int
    verified: int
    caution: int
    hallucination: int
    unknown: int
    message: str


class VerifyResponse(BaseModel):
    """Response body for code verification."""
    code: str
    results: list[FunctionResult]
    summary: VerifySummary


@router.post("/verify", response_model=VerifyResponse)
async def verify_endpoint(request: VerifyRequest, raw_request: Request):
    """
    Verify Python code for potential AI hallucinations.
    
    Analyzes all function and method calls in the provided code and checks them
    against the indexed documentation database.
    
    **Rate Limited**: 100 requests per minute per IP address.
    
    Returns:
        Verification results with color-coded status for each function call:
        - **green**: Verified - Found in official documentation
        - **yellow**: Caution - Similar function found, needs review
        - **red**: Hallucination - Not found, likely AI-generated
        - **gray**: Unknown - Could not determine (index may need update)
    """
    settings = get_settings()
    
    # Validate request size
    content_length = raw_request.headers.get("content-length")
    if content_length:
        validate_request_size(int(content_length))
    
    try:
        logger.info(f"Verifying code ({len(request.code)} chars)")
        result = verify_code(request.code)
        
        # Limit results if too many
        if len(result.results) > settings.MAX_RESULTS:
            result.results = result.results[:settings.MAX_RESULTS]
            result.summary["message"] += f" (Showing first {settings.MAX_RESULTS} results)"
        
        logger.info(
            f"Verification complete: {result.summary['verified']} verified, "
            f"{result.summary['hallucination']} hallucinations"
        )
        
        return result.to_dict()
        
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.exception(f"Verification failed: {e}")
        raise HTTPException(status_code=500, detail="Verification failed. Please try again.")


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "ai-sanity-check"}
