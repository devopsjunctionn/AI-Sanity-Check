"""
Verifier Module

Core verification logic that checks function calls against indexed documentation.
"""

from dataclasses import dataclass
from enum import Enum
from typing import List, Optional

from .parser import FunctionCall, parse_code, extract_method_context
from .embeddings import get_embeddings_manager


class VerificationStatus(str, Enum):
    """Verification result status."""
    VERIFIED = "verified"  # Green - found in official docs
    CAUTION = "caution"  # Yellow - similar function exists
    HALLUCINATION = "hallucination"  # Red - likely made up
    UNKNOWN = "unknown"  # Gray - couldn't determine


@dataclass
class VerificationResult:
    """Result of verifying a single function call."""
    function_call: str  # The original function call
    line_number: int
    status: VerificationStatus
    confidence: float  # 0-1 confidence score
    message: str  # Human-readable message
    suggestions: List[str]  # Alternative function names if hallucination
    matched_function: Optional[str] = None  # The matched doc entry
    
    def to_dict(self) -> dict:
        return {
            "function_call": self.function_call,
            "line_number": self.line_number,
            "status": self.status.value,
            "confidence": round(self.confidence, 3),
            "message": self.message,
            "suggestions": self.suggestions,
            "matched_function": self.matched_function,
            "color": self._get_color()
        }
    
    def _get_color(self) -> str:
        """Get the display color for this result."""
        return {
            VerificationStatus.VERIFIED: "green",
            VerificationStatus.CAUTION: "yellow",
            VerificationStatus.HALLUCINATION: "red",
            VerificationStatus.UNKNOWN: "gray"
        }[self.status]


# Threshold values for classification
VERIFIED_THRESHOLD = 0.3  # ChromaDB uses L2 distance - lower is better
CAUTION_THRESHOLD = 0.7
HALLUCINATION_THRESHOLD = 1.0

# Common built-in functions that don't need verification
BUILTIN_FUNCTIONS = {
    "print", "len", "range", "str", "int", "float", "list", "dict", "set",
    "tuple", "bool", "type", "isinstance", "issubclass", "hasattr", "getattr",
    "setattr", "delattr", "open", "input", "sum", "min", "max", "abs", "round",
    "sorted", "reversed", "enumerate", "zip", "map", "filter", "any", "all",
    "next", "iter", "id", "hash", "repr", "format", "chr", "ord", "hex", "bin",
    "oct", "pow", "divmod", "callable", "dir", "vars", "globals", "locals",
    "exec", "eval", "compile", "help", "exit", "quit", "super", "object",
    "staticmethod", "classmethod", "property", "slice", "memoryview", "bytes",
    "bytearray", "complex", "frozenset"
}


def verify_function_call(call: FunctionCall) -> VerificationResult:
    """
    Verify a single function call against the documentation index.
    
    Args:
        call: The FunctionCall object to verify
        
    Returns:
        VerificationResult with status and details
    """
    # Skip built-in functions
    if call.name in BUILTIN_FUNCTIONS:
        return VerificationResult(
            function_call=call.full_call,
            line_number=call.line_number,
            status=VerificationStatus.VERIFIED,
            confidence=1.0,
            message=f"✓ Built-in Python function",
            suggestions=[],
            matched_function=f"builtins.{call.name}"
        )
    
    # Get search context
    ctx = extract_method_context(call)
    search_query = ctx["search_query"]
    
    # Search the documentation index
    manager = get_embeddings_manager()
    results = manager.search(query=search_query, n_results=5)
    
    if not results:
        # No documentation indexed yet
        return VerificationResult(
            function_call=call.full_call,
            line_number=call.line_number,
            status=VerificationStatus.UNKNOWN,
            confidence=0.0,
            message="⚠ No documentation index available",
            suggestions=[]
        )
    
    # Get the best match
    best_match = results[0]
    distance = best_match["distance"]
    
    # Convert distance to confidence (lower distance = higher confidence)
    confidence = max(0, 1 - (distance / 2))
    
    # Check for exact or near-exact match
    matched_name = best_match["metadata"].get("function_name", "")
    matched_path = best_match["metadata"].get("full_path", "")
    
    # Extract suggestions from other results
    suggestions = [
        r["metadata"].get("full_path", r["id"])
        for r in results[1:4]
        if r["distance"] < CAUTION_THRESHOLD
    ]
    
    # Classify the result
    if distance < VERIFIED_THRESHOLD:
        # Strong match - verified
        return VerificationResult(
            function_call=call.full_call,
            line_number=call.line_number,
            status=VerificationStatus.VERIFIED,
            confidence=confidence,
            message=f"✓ Verified in official documentation",
            suggestions=[],
            matched_function=matched_path
        )
    elif distance < CAUTION_THRESHOLD:
        # Moderate match - caution
        return VerificationResult(
            function_call=call.full_call,
            line_number=call.line_number,
            status=VerificationStatus.CAUTION,
            confidence=confidence,
            message=f"⚠ Similar function found: {matched_path}. Verify this is correct.",
            suggestions=suggestions,
            matched_function=matched_path
        )
    else:
        # Poor match - likely hallucination
        return VerificationResult(
            function_call=call.full_call,
            line_number=call.line_number,
            status=VerificationStatus.HALLUCINATION,
            confidence=confidence,
            message=f"✗ Not found in official documentation. Likely AI hallucination.",
            suggestions=suggestions[:3],
            matched_function=None
        )


@dataclass
class CodeVerificationResult:
    """Result of verifying an entire code snippet."""
    code: str
    results: List[VerificationResult]
    summary: dict
    
    def to_dict(self) -> dict:
        return {
            "code": self.code,
            "results": [r.to_dict() for r in self.results],
            "summary": self.summary
        }


def verify_code(code: str) -> CodeVerificationResult:
    """
    Verify all function calls in a code snippet.
    
    Args:
        code: Python source code to verify
        
    Returns:
        CodeVerificationResult with all verification results
    """
    # Parse the code
    calls = parse_code(code)
    
    if not calls:
        return CodeVerificationResult(
            code=code,
            results=[],
            summary={
                "total_calls": 0,
                "verified": 0,
                "caution": 0,
                "hallucination": 0,
                "unknown": 0,
                "message": "No function calls found in the code."
            }
        )
    
    # Verify each call
    results = [verify_function_call(call) for call in calls]
    
    # Calculate summary
    status_counts = {
        VerificationStatus.VERIFIED: 0,
        VerificationStatus.CAUTION: 0,
        VerificationStatus.HALLUCINATION: 0,
        VerificationStatus.UNKNOWN: 0
    }
    
    for result in results:
        status_counts[result.status] += 1
    
    # Generate summary message
    if status_counts[VerificationStatus.HALLUCINATION] > 0:
        message = f"⚠ Found {status_counts[VerificationStatus.HALLUCINATION]} potential hallucination(s)!"
    elif status_counts[VerificationStatus.CAUTION] > 0:
        message = f"Some functions need manual verification."
    elif status_counts[VerificationStatus.UNKNOWN] > 0:
        message = "Some functions couldn't be verified (documentation not indexed)."
    else:
        message = "✓ All function calls verified!"
    
    return CodeVerificationResult(
        code=code,
        results=results,
        summary={
            "total_calls": len(calls),
            "verified": status_counts[VerificationStatus.VERIFIED],
            "caution": status_counts[VerificationStatus.CAUTION],
            "hallucination": status_counts[VerificationStatus.HALLUCINATION],
            "unknown": status_counts[VerificationStatus.UNKNOWN],
            "message": message
        }
    )


if __name__ == "__main__":
    # Test the verifier
    test_code = '''
import boto3
s3 = boto3.client('s3')
s3.createTemporaryLink(file='test.pdf')  # This is a hallucination!
print("Hello")
'''
    
    result = verify_code(test_code)
    print(f"\nSummary: {result.summary['message']}")
    print(f"Total calls: {result.summary['total_calls']}")
    print("\nDetails:")
    for r in result.results:
        print(f"  Line {r.line_number}: {r.function_call}")
        print(f"    Status: {r.status.value} ({r.color})")
        print(f"    Message: {r.message}")
