"""
BGE Embedding model wrapper for CompiSMART.

Uses BAAI/bge-small-en-v1.5 via sentence-transformers.

Why BGE-small-en-v1.5?
- Top-ranked on MTEB leaderboard for its size class
- 384-dimensional vectors (fast similarity computation)
- Only ~130MB model size (fast to load)
- Excellent English text embedding quality
- Well-suited for transcript similarity search
"""

import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

# Singleton model instance
_model = None

MODEL_NAME = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIM = 384


def get_embedding_model():
    """
    Load the BGE embedding model (singleton).
    Downloads on first use (~130MB), then cached locally.
    """
    global _model
    if _model is None:
        logger.info(f"Loading embedding model: {MODEL_NAME}...")
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
        logger.info(f"Embedding model loaded: {MODEL_NAME} (dim={EMBEDDING_DIM})")
    return _model


def generate_embeddings(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for a list of texts using BGE-small-en-v1.5.
    
    BGE models work best with the instruction prefix "Represent this sentence: "
    for retrieval tasks, but we keep it simple for transcript chunks.
    
    Args:
        texts: List of text strings to embed
        
    Returns:
        List of embedding vectors (each 384-dimensional)
    """
    if not texts:
        return []
    
    model = get_embedding_model()
    
    # BGE models benefit from the query prefix for better retrieval
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,  # L2 normalize for cosine similarity
        show_progress_bar=False,
        batch_size=32,
    )
    
    # Convert numpy arrays to lists for ChromaDB compatibility
    result = [emb.tolist() for emb in embeddings]
    
    logger.info(f"Generated {len(result)} embeddings (dim={len(result[0]) if result else 0})")
    return result


def generate_query_embedding(query: str) -> List[float]:
    """
    Generate embedding for a single query string.
    Uses BGE's recommended query prefix for better retrieval.
    """
    model = get_embedding_model()
    
    # BGE recommends prefixing queries with "Represent this sentence: " 
    # for retrieval tasks
    prefixed_query = f"Represent this sentence: {query}"
    
    embedding = model.encode(
        [prefixed_query],
        normalize_embeddings=True,
        show_progress_bar=False,
    )
    
    return embedding[0].tolist()
