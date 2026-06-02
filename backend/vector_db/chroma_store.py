"""
ChromaDB vector store management for CompiSMART.

Manages two persistent collections (video_a, video_b) for storing
transcript chunks with metadata. Uses BAAI/bge-small-en-v1.5 embeddings
via the embedding model provided at initialization.

Why ChromaDB?
- Lightweight and embeddable (no separate server needed)
- Persistent storage to disk
- Metadata filtering support
- Python-native API
- Perfect for MVP and small-to-medium scale
"""

import logging
from typing import List, Dict, Any, Optional

import chromadb
from chromadb.config import Settings

logger = logging.getLogger(__name__)

# Singleton client instance
_client: Optional[chromadb.ClientAPI] = None
_collections: Dict[str, Any] = {}


def get_chroma_client(persist_dir: str = "./chroma_data") -> chromadb.ClientAPI:
    """
    Get or create the ChromaDB persistent client.
    Uses a singleton pattern to avoid multiple client instances.
    """
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=persist_dir)
        logger.info(f"ChromaDB client initialized with persist_dir: {persist_dir}")
    return _client


def get_or_create_collection(
    collection_name: str,
    embedding_function=None,
) -> Any:
    """
    Get or create a ChromaDB collection.
    
    Collections:
    - 'video_a' — stores YouTube video transcript chunks
    - 'video_b' — stores Instagram Reel transcript chunks
    """
    global _collections
    
    if collection_name in _collections:
        return _collections[collection_name]
    
    client = get_chroma_client()
    
    kwargs = {"name": collection_name}
    if embedding_function:
        kwargs["embedding_function"] = embedding_function
    
    collection = client.get_or_create_collection(**kwargs)
    _collections[collection_name] = collection
    
    logger.info(f"Collection '{collection_name}' ready (count: {collection.count()})")
    return collection


def store_chunks(
    collection_name: str,
    chunks: List[Dict[str, Any]],
    embeddings: List[List[float]],
) -> int:
    """
    Store transcript chunks with embeddings in a ChromaDB collection.
    
    Each chunk is stored with:
    - ID: unique chunk identifier
    - Document: the chunk text
    - Embedding: pre-computed BGE embedding vector
    - Metadata: video_id, creator_name, chunk_number, source, timestamp
    
    Args:
        collection_name: 'video_a' or 'video_b'
        chunks: List of chunk dictionaries from transcript processor
        embeddings: Pre-computed embedding vectors
        
    Returns:
        Number of chunks stored
    """
    if not chunks or not embeddings:
        logger.warning(f"No chunks/embeddings to store in '{collection_name}'")
        return 0
    
    collection = get_or_create_collection(collection_name)
    
    # Clear existing data in collection for fresh analysis
    try:
        existing = collection.count()
        if existing > 0:
            # Delete all existing documents
            all_ids = collection.get()["ids"]
            if all_ids:
                collection.delete(ids=all_ids)
                logger.info(f"Cleared {existing} existing chunks from '{collection_name}'")
    except Exception as e:
        logger.warning(f"Could not clear collection '{collection_name}': {e}")
    
    # Prepare batch data
    ids = [chunk["chunk_id"] for chunk in chunks]
    documents = [chunk["text"] for chunk in chunks]
    metadatas = [
        {
            "video_id": chunk["video_id"],
            "creator_name": chunk["creator_name"],
            "chunk_number": chunk["chunk_number"],
            "source": chunk["source"],
            "timestamp": chunk.get("timestamp", ""),
        }
        for chunk in chunks
    ]
    
    # Upsert in batches of 100 (ChromaDB batch limit)
    batch_size = 100
    total_stored = 0
    
    for i in range(0, len(ids), batch_size):
        end = min(i + batch_size, len(ids))
        collection.upsert(
            ids=ids[i:end],
            documents=documents[i:end],
            embeddings=embeddings[i:end],
            metadatas=metadatas[i:end],
        )
        total_stored += (end - i)
    
    logger.info(f"Stored {total_stored} chunks in collection '{collection_name}'")
    return total_stored


def query_collection(
    collection_name: str,
    query_embedding: List[float],
    n_results: int = 5,
) -> Dict[str, Any]:
    """
    Query a collection for the most similar chunks to the query embedding.
    
    Returns documents, metadatas, and distances for citation.
    """
    collection = get_or_create_collection(collection_name)
    
    if collection.count() == 0:
        logger.warning(f"Collection '{collection_name}' is empty")
        return {"documents": [[]], "metadatas": [[]], "distances": [[]]}
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, collection.count()),
        include=["documents", "metadatas", "distances"],
    )
    
    return results


def reset_collections() -> None:
    """Delete and recreate both video collections. Used between analyses."""
    global _collections
    client = get_chroma_client()
    
    for name in ["video_a", "video_b"]:
        try:
            client.delete_collection(name)
            logger.info(f"Deleted collection '{name}'")
        except Exception:
            pass
        _collections.pop(name, None)
    
    logger.info("All collections reset")
