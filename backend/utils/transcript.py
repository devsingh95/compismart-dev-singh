"""
Transcript processing utilities.

Pipeline: Clean → Remove artifacts → Chunk (size=1000, overlap=200)
Each chunk includes metadata for vector storage and citation.
"""

import re
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────
CHUNK_SIZE = 1000       # characters per chunk
CHUNK_OVERLAP = 200     # overlap between consecutive chunks
MIN_CHUNK_SIZE = 50     # minimum viable chunk size


def clean_transcript(text: str) -> str:
    """
    Clean raw transcript text by removing noise and normalizing whitespace.
    
    Steps:
    1. Remove HTML tags
    2. Remove timestamp markers (e.g., [00:01:23])
    3. Remove speaker labels if present (e.g., "Speaker 1:")
    4. Normalize unicode characters
    5. Collapse whitespace
    6. Strip leading/trailing whitespace
    """
    if not text:
        return ""
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Remove timestamp markers like [00:01:23] or (00:01:23)
    text = re.sub(r'[\[\(]\d{1,2}:\d{2}(?::\d{2})?[\]\)]', '', text)
    
    # Remove common transcript artifacts
    text = re.sub(r'\[Music\]|\[Applause\]|\[Laughter\]|\[inaudible\]', '', text, flags=re.IGNORECASE)
    
    # Remove speaker labels (e.g., "Speaker 1:", "HOST:", "NARRATOR:")
    text = re.sub(r'^[A-Z][A-Za-z\s]*\d*\s*:', '', text, flags=re.MULTILINE)
    
    # Normalize unicode quotes and dashes
    text = text.replace('\u2018', "'").replace('\u2019', "'")
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    text = text.replace('\u2013', '-').replace('\u2014', '-')
    
    # Remove excessive newlines and spaces
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()


def estimate_timestamp(chunk_number: int, total_chunks: int, total_duration_secs: int) -> str:
    """
    Estimate the timestamp range for a given chunk based on its position.
    
    Assumes chunks are roughly evenly distributed across the video duration.
    Returns format like "00:35–00:48".
    """
    if total_duration_secs <= 0 or total_chunks <= 0:
        return ""
    
    chunk_duration = total_duration_secs / total_chunks
    start_secs = int(chunk_number * chunk_duration)
    end_secs = int(min((chunk_number + 1) * chunk_duration, total_duration_secs))
    
    def fmt(secs: int) -> str:
        m, s = divmod(secs, 60)
        h, m = divmod(m, 60)
        if h > 0:
            return f"{h:02d}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"
    
    return f"{fmt(start_secs)}–{fmt(end_secs)}"


def chunk_transcript(
    text: str,
    video_id: str,
    creator_name: str,
    source: str,
    duration_seconds: int = 0,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> List[Dict[str, Any]]:
    """
    Split cleaned transcript into overlapping chunks with metadata.
    
    Strategy:
    - Split by sentences first, then combine into chunks of ~chunk_size chars
    - Overlap ensures context continuity between chunks
    - Each chunk gets metadata for vector storage and citation
    
    Args:
        text: Cleaned transcript text
        video_id: Video identifier
        creator_name: Creator/channel name
        source: Platform name ('youtube' or 'instagram')
        duration_seconds: Video duration for timestamp estimation
        chunk_size: Target chunk size in characters
        chunk_overlap: Overlap between chunks in characters
        
    Returns:
        List of chunk dictionaries with text, metadata, and estimated timestamps
    """
    cleaned = clean_transcript(text)
    
    if not cleaned or len(cleaned) < MIN_CHUNK_SIZE:
        logger.warning(f"Transcript too short to chunk ({len(cleaned)} chars) for {video_id}")
        if cleaned:
            return [{
                "chunk_id": f"{video_id}_chunk_0",
                "text": cleaned,
                "chunk_number": 0,
                "video_id": video_id,
                "creator_name": creator_name,
                "source": source,
                "timestamp": estimate_timestamp(0, 1, duration_seconds),
            }]
        return []
    
    # ── Split into sentences ──
    sentences = re.split(r'(?<=[.!?])\s+', cleaned)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    # ── Build chunks from sentences ──
    chunks = []
    current_chunk = ""
    current_sentences = []
    
    for sentence in sentences:
        # If adding this sentence exceeds chunk_size, finalize current chunk
        if current_chunk and len(current_chunk) + len(sentence) + 1 > chunk_size:
            chunks.append(current_chunk.strip())
            
            # Calculate overlap: keep sentences from the end of current chunk
            overlap_text = ""
            overlap_sentences = []
            for s in reversed(current_sentences):
                if len(overlap_text) + len(s) + 1 <= chunk_overlap:
                    overlap_sentences.insert(0, s)
                    overlap_text = " ".join(overlap_sentences)
                else:
                    break
            
            current_chunk = overlap_text + " " + sentence if overlap_text else sentence
            current_sentences = overlap_sentences + [sentence]
        else:
            current_chunk = current_chunk + " " + sentence if current_chunk else sentence
            current_sentences.append(sentence)
    
    # Don't forget the last chunk
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    # ── Build chunk metadata ──
    total_chunks = len(chunks)
    result = []
    
    for i, chunk_text in enumerate(chunks):
        timestamp = estimate_timestamp(i, total_chunks, duration_seconds)
        
        result.append({
            "chunk_id": f"{video_id}_chunk_{i}",
            "text": chunk_text,
            "chunk_number": i,
            "video_id": video_id,
            "creator_name": creator_name,
            "source": source,
            "timestamp": timestamp,
        })
    
    logger.info(
        f"Chunked transcript for {video_id}: {len(cleaned)} chars → {total_chunks} chunks "
        f"(size={chunk_size}, overlap={chunk_overlap})"
    )
    
    return result
