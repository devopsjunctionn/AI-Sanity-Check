"""
Embeddings Module

Handles vector embeddings using sentence-transformers for semantic search.
"""

import os
from pathlib import Path
from typing import List, Optional

import chromadb
from chromadb.config import Settings


# Database path
DATA_DIR = Path(__file__).parent.parent.parent / "data"
CHROMA_DB_PATH = DATA_DIR / "chroma_db"

# Collection name for documentation
DOCS_COLLECTION = "python_docs"


class EmbeddingsManager:
    """Manages the ChromaDB vector database for documentation embeddings."""
    
    _instance: Optional["EmbeddingsManager"] = None
    
    def __new__(cls):
        """Singleton pattern - only one instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        # Ensure data directory exists
        CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB with persistence
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DB_PATH),
            settings=Settings(
                anonymized_telemetry=False
            )
        )
        
        # Get or create the documentation collection
        # ChromaDB uses sentence-transformers by default
        self.collection = self.client.get_or_create_collection(
            name=DOCS_COLLECTION,
            metadata={"description": "Python documentation embeddings"}
        )
        
        self._initialized = True
    
    def add_function(
        self,
        function_id: str,
        function_name: str,
        module: str,
        docstring: str,
        metadata: Optional[dict] = None
    ):
        """
        Add a function to the documentation index.
        
        Args:
            function_id: Unique identifier (e.g., "boto3.client.create_bucket")
            function_name: The function/method name
            module: The module it belongs to
            docstring: The function's documentation string
            metadata: Additional metadata (version, source, etc.)
        """
        # Create a rich document for embedding
        document = f"{module} {function_name}: {docstring or 'No documentation'}"
        
        meta = {
            "function_name": function_name,
            "module": module,
            "full_path": function_id,
            "has_docstring": bool(docstring),
            **(metadata or {})
        }
        
        self.collection.upsert(
            ids=[function_id],
            documents=[document],
            metadatas=[meta]
        )
    
    def add_functions_batch(self, functions: List[dict]):
        """
        Add multiple functions at once for efficiency.
        
        Args:
            functions: List of dicts with keys: id, name, module, docstring, metadata
        """
        if not functions:
            return
            
        ids = []
        documents = []
        metadatas = []
        
        for func in functions:
            func_id = func["id"]
            name = func["name"]
            module = func["module"]
            docstring = func.get("docstring", "")
            
            document = f"{module} {name}: {docstring or 'No documentation'}"
            
            meta = {
                "function_name": name,
                "module": module,
                "full_path": func_id,
                "has_docstring": bool(docstring),
                **(func.get("metadata", {}))
            }
            
            ids.append(func_id)
            documents.append(document)
            metadatas.append(meta)
        
        self.collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        module_filter: Optional[str] = None
    ) -> List[dict]:
        """
        Search for similar functions in the documentation.
        
        Args:
            query: The search query (function name or description)
            n_results: Number of results to return
            module_filter: Optional filter by module name
            
        Returns:
            List of results with id, distance, and metadata
        """
        where_filter = None
        if module_filter:
            where_filter = {"module": {"$eq": module_filter}}
        
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter,
            include=["distances", "metadatas", "documents"]
        )
        
        # Format results
        formatted = []
        if results["ids"] and results["ids"][0]:
            for i, id_ in enumerate(results["ids"][0]):
                formatted.append({
                    "id": id_,
                    "distance": results["distances"][0][i] if results["distances"] else None,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "document": results["documents"][0][i] if results["documents"] else ""
                })
        
        return formatted
    
    def get_stats(self) -> dict:
        """Get statistics about the indexed documentation."""
        return {
            "total_functions": self.collection.count(),
            "collection_name": DOCS_COLLECTION
        }
    
    def clear(self):
        """Clear all indexed documentation (use with caution!)."""
        self.client.delete_collection(DOCS_COLLECTION)
        self.collection = self.client.create_collection(
            name=DOCS_COLLECTION,
            metadata={"description": "Python documentation embeddings"}
        )


def get_embeddings_manager() -> EmbeddingsManager:
    """Get the singleton EmbeddingsManager instance."""
    return EmbeddingsManager()


if __name__ == "__main__":
    # Test the embeddings manager
    manager = get_embeddings_manager()
    print(f"Stats: {manager.get_stats()}")
    
    # Test adding a function
    manager.add_function(
        function_id="boto3.client.create_bucket",
        function_name="create_bucket",
        module="boto3",
        docstring="Creates an S3 bucket."
    )
    
    # Test search
    results = manager.search("create bucket s3")
    for r in results:
        print(f"Found: {r['id']} (distance: {r['distance']:.4f})")
