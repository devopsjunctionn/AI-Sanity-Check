"""
Tests for the code parser module.
"""

import pytest
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.core.parser import parse_code, FunctionCall, extract_method_context


class TestParseCode:
    """Tests for parse_code function."""
    
    def test_simple_function_call(self):
        """Test parsing a simple function call."""
        code = "print('hello')"
        calls = parse_code(code)
        
        assert len(calls) == 1
        assert calls[0].name == "print"
        assert calls[0].full_call == "print"
    
    def test_method_call(self):
        """Test parsing a method call on an object."""
        code = "s3.list_buckets()"
        calls = parse_code(code)
        
        assert len(calls) == 1
        assert calls[0].name == "list_buckets"
        assert calls[0].full_call == "s3.list_buckets"
        assert calls[0].module == "s3"
    
    def test_chained_call(self):
        """Test parsing chained method calls."""
        code = "boto3.client('s3').list_buckets()"
        calls = parse_code(code)
        
        # Should capture both calls
        assert len(calls) == 2
        call_names = [c.name for c in calls]
        assert "client" in call_names
        assert "list_buckets" in call_names
    
    def test_import_tracking(self):
        """Test that imports are tracked for resolution."""
        code = """
import boto3
s3 = boto3.client('s3')
"""
        calls = parse_code(code)
        
        assert len(calls) == 1
        assert calls[0].name == "client"
        assert "boto3" in calls[0].full_call
    
    def test_multiple_calls(self):
        """Test parsing multiple function calls."""
        code = """
import json
data = json.loads('{}')
result = json.dumps(data)
print(result)
"""
        calls = parse_code(code)
        
        assert len(calls) == 3
        names = [c.name for c in calls]
        assert "loads" in names
        assert "dumps" in names
        assert "print" in names
    
    def test_syntax_error(self):
        """Test that syntax errors return empty list."""
        code = "def broken(:"
        calls = parse_code(code)
        
        assert calls == []
    
    def test_line_numbers(self):
        """Test that line numbers are captured correctly."""
        code = """
print('line 2')
print('line 3')
"""
        calls = parse_code(code)
        
        assert calls[0].line_number == 2
        assert calls[1].line_number == 3
    
    def test_hallucination_example(self):
        """Test the Sarah example from the spec."""
        code = """
import boto3
s3 = boto3.client('s3')
s3.createTemporaryLink(file='test.pdf')
"""
        calls = parse_code(code)
        
        # Should find both client and createTemporaryLink
        call_names = [c.name for c in calls]
        assert "client" in call_names
        assert "createTemporaryLink" in call_names


class TestExtractMethodContext:
    """Tests for extract_method_context function."""
    
    def test_simple_function(self):
        """Test context extraction for simple function."""
        call = FunctionCall(name="print", full_call="print", module=None, line_number=1)
        ctx = extract_method_context(call)
        
        assert ctx["function_name"] == "print"
        assert ctx["object_type"] is None
        assert "python" in ctx["search_query"].lower()
    
    def test_method_call(self):
        """Test context extraction for method call."""
        call = FunctionCall(name="list_buckets", full_call="s3.list_buckets", module="s3", line_number=1)
        ctx = extract_method_context(call)
        
        assert ctx["function_name"] == "list_buckets"
        assert ctx["object_type"] == "s3"
        assert "s3" in ctx["search_query"]
        assert "list_buckets" in ctx["search_query"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
