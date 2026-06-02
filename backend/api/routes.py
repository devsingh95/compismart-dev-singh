"""
FastAPI route definitions for CompiSMART.

Endpoints:
- POST /analyze  — Extract & process video data, store in vector DB
- POST /chat     — RAG-powered chat with streaming and citations
- GET  /health   — Health check
"""

import json
import logging
import asyncio
from typing import Dict, Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from models.schemas import (
    AnalyzeRequest, AnalyzeResponse, VideoMetadata,
    ChatRequest, ChatResponse, SourceCitation,
    HealthResponse,
)
from services.youtube_service import extract_youtube_data
from services.instagram_service import extract_instagram_data
from services.engagement import calculate_engagement_rate
from utils.transcript import chunk_transcript
from rag.embeddings import generate_embeddings
from rag.chain import initialize_chain, process_chat_message
from vector_db.chroma_store import store_chunks, reset_collections

logger = logging.getLogger(__name__)

router = APIRouter()

# ─────────────────────────────────────────────
# In-memory store for current analysis session
# ─────────────────────────────────────────────
_current_analysis: Dict[str, Any] = {}


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint. Returns service status."""
    return HealthResponse(status="ok")


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_videos(request: AnalyzeRequest):
    """
    Analyze and compare two social media videos.
    
    Pipeline:
    1. Extract YouTube video data (transcript + metadata)
    2. Extract Instagram Reel data (caption + metadata)
    3. Calculate engagement rates
    4. Chunk transcripts
    5. Generate embeddings
    6. Store in ChromaDB (video_a + video_b collections)
    7. Initialize RAG chain
    8. Return video metadata
    """
    global _current_analysis
    
    logger.info(f"Analyzing: YouTube={request.youtube_url}, Instagram={request.instagram_url}")
    
    try:
        # ── Step 1 & 2: Extract data from both platforms concurrently ──
        video_a_raw, video_b_raw = await asyncio.gather(
            extract_youtube_data(request.youtube_url),
            extract_instagram_data(request.instagram_url),
        )
        
        # ── Step 3: Ensure engagement rates are calculated ──
        video_a_raw["engagement_rate"] = calculate_engagement_rate(
            video_a_raw.get("likes", 0),
            video_a_raw.get("comments_count", 0),
            video_a_raw.get("views", 0),
        )
        video_b_raw["engagement_rate"] = calculate_engagement_rate(
            video_b_raw.get("likes", 0),
            video_b_raw.get("comments_count", 0),
            video_b_raw.get("views", 0),
        )
        
        # ── Step 4: Chunk transcripts ──
        transcript_a = video_a_raw.get("transcript", "")
        transcript_b = video_b_raw.get("transcript", "")
        
        chunks_a = chunk_transcript(
            text=transcript_a,
            video_id=video_a_raw.get("video_id", "video_a"),
            creator_name=video_a_raw.get("creator_name", "Unknown"),
            source="youtube",
            duration_seconds=video_a_raw.get("duration_seconds", 0),
        )
        
        chunks_b = chunk_transcript(
            text=transcript_b,
            video_id=video_b_raw.get("video_id", "video_b"),
            creator_name=video_b_raw.get("creator_name", "Unknown"),
            source="instagram",
            duration_seconds=video_b_raw.get("duration_seconds", 0),
        )
        
        logger.info(f"Chunks created: Video A={len(chunks_a)}, Video B={len(chunks_b)}")
        
        # ── Step 5: Generate embeddings ──
        texts_a = [chunk["text"] for chunk in chunks_a]
        texts_b = [chunk["text"] for chunk in chunks_b]
        
        embeddings_a = generate_embeddings(texts_a) if texts_a else []
        embeddings_b = generate_embeddings(texts_b) if texts_b else []
        
        # ── Step 6: Store in ChromaDB ──
        reset_collections()  # Fresh start for new analysis
        
        stored_a = store_chunks("video_a", chunks_a, embeddings_a)
        stored_b = store_chunks("video_b", chunks_b, embeddings_b)
        
        total_stored = stored_a + stored_b
        logger.info(f"Total chunks stored in ChromaDB: {total_stored}")
        
        # ── Step 7: Initialize RAG chain ──
        initialize_chain(video_a_raw, video_b_raw)
        
        # ── Step 8: Store analysis in memory and return ──
        _current_analysis = {
            "video_a": video_a_raw,
            "video_b": video_b_raw,
        }
        
        # Build response models
        video_a_meta = VideoMetadata(
            video_id=video_a_raw.get("video_id", ""),
            platform=video_a_raw.get("platform", "youtube"),
            title=video_a_raw.get("title"),
            creator_name=video_a_raw.get("creator_name", "Unknown"),
            thumbnail_url=video_a_raw.get("thumbnail_url"),
            views=video_a_raw.get("views", 0),
            likes=video_a_raw.get("likes", 0),
            comments_count=video_a_raw.get("comments_count", 0),
            upload_date=video_a_raw.get("upload_date"),
            duration=video_a_raw.get("duration"),
            duration_seconds=video_a_raw.get("duration_seconds", 0),
            engagement_rate=video_a_raw.get("engagement_rate", 0.0),
            transcript=video_a_raw.get("transcript"),
            caption=video_a_raw.get("caption"),
        )
        
        video_b_meta = VideoMetadata(
            video_id=video_b_raw.get("video_id", ""),
            platform=video_b_raw.get("platform", "instagram"),
            title=video_b_raw.get("title"),
            creator_name=video_b_raw.get("creator_name", "Unknown"),
            thumbnail_url=video_b_raw.get("thumbnail_url"),
            views=video_b_raw.get("views", 0),
            likes=video_b_raw.get("likes", 0),
            comments_count=video_b_raw.get("comments_count", 0),
            upload_date=video_b_raw.get("upload_date"),
            duration=video_b_raw.get("duration"),
            duration_seconds=video_b_raw.get("duration_seconds", 0),
            engagement_rate=video_b_raw.get("engagement_rate", 0.0),
            followers_count=video_b_raw.get("followers_count"),
            transcript=video_b_raw.get("transcript"),
            caption=video_b_raw.get("caption"),
        )
        
        return AnalyzeResponse(
            video_a_data=video_a_meta,
            video_b_data=video_b_meta,
            chunks_stored=total_stored,
            status="success",
            message=f"Analysis complete. {total_stored} transcript chunks stored in vector database.",
        )
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post("/chat")
async def chat(request: ChatRequest):
    """
    RAG-powered chat endpoint.
    
    Returns a streaming response (SSE) with the AI-generated answer
    and source citations appended at the end.
    
    Falls back to non-streaming JSON if streaming fails.
    """
    if not _current_analysis:
        raise HTTPException(
            status_code=400,
            detail="No videos analyzed yet. Please use POST /analyze first."
        )
    
    logger.info(f"Chat message: {request.message[:80]}...")
    
    try:
        response_text, sources = await process_chat_message(request.message)
        
        # Build citation objects
        citation_list = [
            SourceCitation(
                video_source=s["video_source"],
                chunk_number=s["chunk_number"],
                timestamp=s.get("timestamp", ""),
                text_excerpt=s.get("text_excerpt", ""),
            )
            for s in sources
        ]
        
        # Return as JSON (streaming handled by frontend via chunked reading)
        return ChatResponse(
            response=response_text,
            sources=citation_list,
        )
        
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Chat error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Chat processing failed: {str(e)}"
        )
