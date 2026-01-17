#!/usr/bin/env python
"""
Documentation Indexer Script

Builds the documentation index for AI Sanity Check.
Run this before starting the server for the first time.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.indexer.stdlib_indexer import index_stdlib
from app.indexer.package_indexer import index_packages
from app.core.embeddings import get_embeddings_manager


def main():
    print("=" * 60)
    print("AI Sanity Check - Documentation Indexer")
    print("=" * 60)
    
    manager = get_embeddings_manager()
    
    # Check current state
    stats = manager.get_stats()
    print(f"\nCurrent index: {stats['total_functions']} functions")
    
    if stats['total_functions'] > 0:
        response = input("\nIndex already exists. Rebuild? (y/N): ")
        if response.lower() != 'y':
            print("Keeping existing index.")
            return
        print("Clearing existing index...")
        manager.clear()
    
    total = 0
    
    # Index standard library
    print("\n📚 Indexing Python standard library...")
    def stdlib_progress(module, count):
        print(f"  ✓ {module} ({count} total)")
    
    stdlib_count = index_stdlib(progress_callback=stdlib_progress)
    total += stdlib_count
    print(f"  → Indexed {stdlib_count} stdlib entries")
    
    # Index popular packages
    print("\n📦 Indexing popular packages...")
    def package_progress(package, count):
        print(f"  ✓ {package}")
    
    try:
        package_count = index_packages(progress_callback=package_progress)
        total += package_count
        print(f"  → Indexed {package_count} package entries")
    except ImportError as e:
        print(f"  ⚠ Some packages not installed: {e}")
        print("  Install with: pip install boto3 requests pandas numpy flask")
    
    # Final stats
    print("\n" + "=" * 60)
    print(f"✅ Indexing complete! Total: {total} functions indexed")
    print("=" * 60)
    
    # Verify
    final_stats = manager.get_stats()
    print(f"\nVerified: {final_stats['total_functions']} entries in database")
    print("\nYou can now start the server with:")
    print("  cd backend && uvicorn app.main:app --reload")


if __name__ == "__main__":
    main()
