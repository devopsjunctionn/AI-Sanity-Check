"""
Standard Library Indexer

Indexes Python standard library functions using introspection.
"""

import importlib
import inspect
import sys
from typing import Generator


# Modules to always skip (they cause issues or aren't useful)
SKIP_MODULES = {
    "this", "antigravity", "tty", "pty", "curses", "tkinter",
    "turtle", "idlelib", "test", "_thread", "__future__",
    "multiprocessing", "concurrent", "asyncio", "ssl", "socket"
}


def get_stdlib_modules() -> list[str]:
    """Get a list of standard library module names."""
    # Python 3.10+ has sys.stdlib_module_names
    if hasattr(sys, "stdlib_module_names"):
        return [m for m in sys.stdlib_module_names if not m.startswith("_") and m not in SKIP_MODULES]
    
    # Fallback for older Python versions
    common_stdlib = [
        "os", "sys", "json", "re", "math", "random", "datetime",
        "collections", "itertools", "functools", "pathlib", "shutil",
        "subprocess", "threading", "logging", "urllib", "http",
        "email", "html", "xml", "csv", "hashlib", "base64",
        "pickle", "sqlite3", "typing", "dataclasses", "enum",
        "abc", "contextlib", "copy", "io", "tempfile", "glob",
        "time", "calendar", "string", "textwrap", "difflib"
    ]
    return common_stdlib


def index_module(module_name: str) -> Generator[dict, None, None]:
    """
    Index all functions and classes in a given module.
    
    Yields:
        Dicts with: id, name, module, docstring, metadata
    """
    try:
        module = importlib.import_module(module_name)
    except Exception:
        return
    
    # Get all members
    for name, obj in inspect.getmembers(module):
        # Skip private members
        if name.startswith("_"):
            continue
        
        try:
            # Functions
            if inspect.isfunction(obj) or inspect.isbuiltin(obj):
                yield {
                    "id": f"{module_name}.{name}",
                    "name": name,
                    "module": module_name,
                    "docstring": (inspect.getdoc(obj) or "")[:500],
                    "metadata": {"type": "function", "source": "stdlib"}
                }
            
            # Classes
            elif inspect.isclass(obj):
                yield {
                    "id": f"{module_name}.{name}",
                    "name": name,
                    "module": module_name,
                    "docstring": (inspect.getdoc(obj) or "")[:500],
                    "metadata": {"type": "class", "source": "stdlib"}
                }
                
                # Also index class methods
                for method_name, method in inspect.getmembers(obj, predicate=inspect.isfunction):
                    if not method_name.startswith("_") or method_name in ("__init__", "__call__"):
                        yield {
                            "id": f"{module_name}.{name}.{method_name}",
                            "name": method_name,
                            "module": f"{module_name}.{name}",
                            "docstring": (inspect.getdoc(method) or "")[:500],
                            "metadata": {"type": "method", "class": name, "source": "stdlib"}
                        }
        except Exception:
            continue


def index_stdlib(progress_callback=None) -> int:
    """
    Index all standard library modules.
    
    Args:
        progress_callback: Optional callback(module_name, count) for progress updates
        
    Returns:
        Total number of functions indexed
    """
    from ..core.embeddings import get_embeddings_manager
    
    manager = get_embeddings_manager()
    modules = get_stdlib_modules()
    total_indexed = 0
    
    for i, module_name in enumerate(modules):
        batch = list(index_module(module_name))
        if batch:
            manager.add_functions_batch(batch)
            total_indexed += len(batch)
        
        if progress_callback:
            progress_callback(module_name, total_indexed)
    
    return total_indexed


if __name__ == "__main__":
    # Test indexing
    print("Testing stdlib indexer...")
    
    # Show what would be indexed from one module
    for entry in index_module("json"):
        print(f"  {entry['id']}: {entry['docstring'][:50]}...")
