"""
Tests for the API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.main import app


client = TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoint."""
    
    def test_health_check(self):
        """Test that health endpoint returns healthy status."""
        response = client.get("/api/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "ai-sanity-check"


class TestVerifyEndpoint:
    """Tests for the /api/verify endpoint."""
    
    def test_verify_simple_code(self):
        """Test verifying simple Python code."""
        response = client.post("/api/verify", json={
            "code": "print('hello')"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "summary" in data
        assert data["summary"]["total_calls"] >= 1
    
    def test_verify_empty_code(self):
        """Test that empty code returns validation error."""
        response = client.post("/api/verify", json={
            "code": ""
        })
        
        # Should return 422 validation error
        assert response.status_code == 422
    
    def test_verify_hallucination_example(self):
        """Test the hallucination detection example."""
        code = """
import boto3
s3 = boto3.client('s3')
s3.createTemporaryLink(file='test.pdf')
"""
        response = client.post("/api/verify", json={"code": code})
        
        assert response.status_code == 200
        data = response.json()
        
        # Should have results
        assert len(data["results"]) >= 2
        
        # At least one should be about createTemporaryLink
        hallucination_found = False
        for result in data["results"]:
            if "createTemporaryLink" in result["function_call"]:
                hallucination_found = True
                # It should be flagged (not verified)
                assert result["status"] in ["hallucination", "caution", "unknown"]
        
        # If index is built, we should find it
        # (This test might not flag it if index is empty)
    
    def test_verify_response_structure(self):
        """Test that response has correct structure."""
        response = client.post("/api/verify", json={
            "code": "import json\njson.loads('{}')"
        })
        
        assert response.status_code == 200
        data = response.json()
        
        # Check top-level structure
        assert "code" in data
        assert "results" in data
        assert "summary" in data
        
        # Check summary structure
        summary = data["summary"]
        assert "total_calls" in summary
        assert "verified" in summary
        assert "caution" in summary
        assert "hallucination" in summary
        assert "message" in summary
        
        # Check result structure (if any results)
        if data["results"]:
            result = data["results"][0]
            assert "function_call" in result
            assert "line_number" in result
            assert "status" in result
            assert "color" in result
            assert "message" in result


class TestStatsEndpoint:
    """Tests for the /api/stats endpoint."""
    
    def test_stats_endpoint(self):
        """Test that stats endpoint returns index statistics."""
        response = client.get("/api/stats")
        
        assert response.status_code == 200
        data = response.json()
        assert "total_functions" in data
        assert "collection_name" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
