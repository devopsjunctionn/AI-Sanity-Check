"""
Code Parser Module

Extracts function/method calls from Python code using AST (Abstract Syntax Tree).
"""

import ast
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class FunctionCall:
    """Represents a function or method call extracted from code."""
    name: str  # The function/method name (e.g., "createTemporaryLink")
    full_call: str  # Full call path (e.g., "s3.createTemporaryLink")
    module: Optional[str]  # Module or object it's called on (e.g., "s3")
    line_number: int  # Line number in the code
    
    def __hash__(self):
        return hash((self.name, self.full_call, self.module))


class CallVisitor(ast.NodeVisitor):
    """AST visitor that extracts all function and method calls."""
    
    def __init__(self):
        self.calls: List[FunctionCall] = []
        self.imports: dict[str, str] = {}  # alias -> module mapping
        
    def visit_Import(self, node: ast.Import):
        """Track import statements for module resolution."""
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.imports[name] = alias.name
        self.generic_visit(node)
        
    def visit_ImportFrom(self, node: ast.ImportFrom):
        """Track from...import statements."""
        module = node.module or ""
        for alias in node.names:
            name = alias.asname if alias.asname else alias.name
            self.imports[name] = f"{module}.{alias.name}"
        self.generic_visit(node)
    
    def _get_call_chain(self, node: ast.expr) -> List[str]:
        """Recursively extract the full call chain (e.g., ['boto3', 'client', 's3'])."""
        if isinstance(node, ast.Name):
            return [node.id]
        elif isinstance(node, ast.Attribute):
            return self._get_call_chain(node.value) + [node.attr]
        elif isinstance(node, ast.Call):
            return self._get_call_chain(node.func)
        elif isinstance(node, ast.Subscript):
            return self._get_call_chain(node.value)
        else:
            return []
    
    def visit_Call(self, node: ast.Call):
        """Extract function call information."""
        chain = self._get_call_chain(node.func)
        
        if chain:
            func_name = chain[-1]
            full_call = ".".join(chain)
            module = chain[0] if len(chain) > 1 else None
            
            # Resolve module from imports if possible
            if module and module in self.imports:
                resolved = self.imports[module]
                if len(chain) > 1:
                    full_call = f"{resolved}.{'.'.join(chain[1:])}"
            
            self.calls.append(FunctionCall(
                name=func_name,
                full_call=full_call,
                module=module,
                line_number=node.lineno
            ))
        
        # Continue visiting child nodes (for nested calls)
        self.generic_visit(node)


def parse_code(code: str) -> List[FunctionCall]:
    """
    Parse Python code and extract all function/method calls.
    
    Args:
        code: Python source code as a string
        
    Returns:
        List of FunctionCall objects representing all calls in the code
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        # Return empty list if code has syntax errors
        # The verifier will handle this case
        return []
    
    visitor = CallVisitor()
    visitor.visit(tree)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_calls = []
    for call in visitor.calls:
        key = (call.full_call, call.line_number)
        if key not in seen:
            seen.add(key)
            unique_calls.append(call)
    
    return unique_calls


def extract_method_context(call: FunctionCall) -> dict:
    """
    Extract additional context about a function call for verification.
    
    Returns dict with:
        - function_name: Just the function/method name
        - object_type: The object/module it's called on (for semantic search)
        - search_query: Optimized query for vector search
    """
    parts = call.full_call.split(".")
    
    if len(parts) == 1:
        # Standalone function call
        return {
            "function_name": parts[0],
            "object_type": None,
            "search_query": f"python function {parts[0]}"
        }
    elif len(parts) == 2:
        # module.function or object.method
        return {
            "function_name": parts[1],
            "object_type": parts[0],
            "search_query": f"python {parts[0]} {parts[1]} method function"
        }
    else:
        # Chained call like boto3.client('s3').create_bucket
        return {
            "function_name": parts[-1],
            "object_type": ".".join(parts[:-1]),
            "search_query": f"python {parts[0]} {parts[-1]} method function"
        }


if __name__ == "__main__":
    # Test the parser
    test_code = '''
import boto3
from requests import get as fetch

s3 = boto3.client('s3')
s3.createTemporaryLink(file='test.pdf')
response = fetch('https://api.example.com')
print(response.json())
'''
    
    calls = parse_code(test_code)
    for call in calls:
        print(f"Line {call.line_number}: {call.full_call}")
        ctx = extract_method_context(call)
        print(f"  Search query: {ctx['search_query']}")
