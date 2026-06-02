"""
RAG retriever module.

Retrieves relevant transcript chunks from both video collections
in ChromaDB and formats them with metadata for citation.
"""

import logging
from typing import List, Dict, Any, Tuple

from rag.embeddings import generate_query_embedding
from vector_db.chroma_store import query_collection

logger = logging.getLogger(__name__)


def retrieve_relevant_chunks(
    query: str,
    n_results_per_collection: int = 3,
) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Retrieve relevant transcript chunks from both video collections.
    
    Pipeline:
    1. Generate query embedding using BGE model
    2. Query video_a collection
    3. Query video_b collection
    4. Merge and format results
    5. Return context string + source metadata for citations
    
    Args:
        query: User's question text
        n_results_per_collection: Number of top results per collection
        
    Returns:
        Tuple of (formatted context string, list of source citation dicts)
    """
    # Generate query embedding
    query_embedding = generate_query_embedding(query)
    
    all_chunks = []
    sources = []
    
    # Query both collections
    for collection_name, label in [("video_a", "Video A"), ("video_b", "Video B")]:
        try:
            results = query_collection(
                collection_name=collection_name,
                query_embedding=query_embedding,
                n_results=n_results_per_collection,
            )
            
            documents = results.get("documents", [[]])[0]
            metadatas = results.get("metadatas", [[]])[0]
            distances = results.get("distances", [[]])[0]
            
            for i, (doc, meta, dist) in enumerate(zip(documents, metadatas, distances)):
                chunk_info = {
                    "video_source": label,
                    "chunk_number": meta.get("chunk_number", i),
                    "timestamp": meta.get("timestamp", ""),
                    "text": doc,
                    "creator_name": meta.get("creator_name", "Unknown"),
                    "distance": dist,
                    "text_excerpt": doc[:150] + "..." if len(doc) > 150 else doc,
                }
                all_chunks.append(chunk_info)
                
                # Build citation source
                sources.append({
                    "video_source": label,
                    "chunk_number": meta.get("chunk_number", i),
                    "timestamp": meta.get("timestamp", ""),
                    "text_excerpt": doc[:100] + "..." if len(doc) > 100 else doc,
                })
                
        except Exception as e:
            logger.warning(f"Failed to query collection '{collection_name}': {e}")
    
    # Sort by relevance (lower distance = more relevant)
    all_chunks.sort(key=lambda x: x.get("distance", float("inf")))
    
    # Format context string for the LLM
    context_parts = []
    for chunk in all_chunks:
        context_parts.append(
            f"[{chunk['video_source']} | Chunk {chunk['chunk_number']} | "
            f"Timestamp: {chunk['timestamp'] or 'N/A'} | "
            f"Creator: {chunk['creator_name']}]\n"
            f"{chunk['text']}\n"
        )
    
    context = "\n---\n".join(context_parts) if context_parts else "No relevant transcript chunks found."
    
    logger.info(f"Retrieved {len(all_chunks)} chunks for query: {query[:80]}...")
    return context, sources
