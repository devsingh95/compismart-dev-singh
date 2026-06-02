"""
Pydantic models for CompiSMART API request/response validation.
All data contracts are defined here for type safety and auto-documentation.
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime


# ─────────────────────────────────────────────
# Request Models
# ─────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    """Request body for POST /analyze endpoint."""
    youtube_url: str = Field(
        ...,
        description="Full YouTube video URL",
        examples=["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]
    )
    instagram_url: str = Field(
        ...,
        description="Full Instagram Reel URL",
        examples=["https://www.instagram.com/reel/ABC123/"]
    )


class ChatRequest(BaseModel):
    """Request body for POST /chat endpoint."""
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User's chat message"
    )


# ─────────────────────────────────────────────
# Video Data Models
# ─────────────────────────────────────────────

class VideoMetadata(BaseModel):
    """Unified metadata model for both YouTube and Instagram videos."""
    video_id: str = Field(..., description="Platform-specific video identifier")
    platform: str = Field(..., description="Source platform: 'youtube' or 'instagram'")
    title: Optional[str] = Field(None, description="Video title or caption")
    creator_name: str = Field(..., description="Channel or creator username")
    thumbnail_url: Optional[str] = Field(None, description="Thumbnail image URL")
    views: int = Field(0, ge=0, description="Total view count")
    likes: int = Field(0, ge=0, description="Total like count")
    comments_count: int = Field(0, ge=0, description="Total comment count")
    upload_date: Optional[str] = Field(None, description="Upload date string")
    duration: Optional[str] = Field(None, description="Video duration (HH:MM:SS)")
    duration_seconds: int = Field(0, ge=0, description="Duration in seconds")
    engagement_rate: float = Field(0.0, description="Engagement rate percentage")
    followers_count: Optional[int] = Field(None, description="Creator follower count (Instagram)")
    transcript: Optional[str] = Field(None, description="Full transcript text")
    caption: Optional[str] = Field(None, description="Video caption/description")


class TranscriptChunk(BaseModel):
    """A single chunk of transcript text with metadata for vector storage."""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    text: str = Field(..., description="Chunk text content")
    chunk_number: int = Field(..., ge=0, description="Sequential chunk index")
    video_id: str = Field(..., description="Parent video identifier")
    creator_name: str = Field(..., description="Creator name")
    source: str = Field(..., description="Platform source")
    timestamp: Optional[str] = Field(None, description="Approximate timestamp range")
    metadata: dict = Field(default_factory=dict, description="Additional metadata")


# ─────────────────────────────────────────────
# Response Models
# ─────────────────────────────────────────────

class SourceCitation(BaseModel):
    """Citation reference pointing to a specific transcript chunk."""
    video_source: str = Field(..., description="'Video A' or 'Video B'")
    chunk_number: int = Field(..., description="Chunk index referenced")
    timestamp: Optional[str] = Field(None, description="Timestamp range (e.g., '00:35–00:48')")
    text_excerpt: Optional[str] = Field(None, description="Brief excerpt from the chunk")


class AnalyzeResponse(BaseModel):
    """Response body for POST /analyze endpoint."""
    video_a_data: VideoMetadata = Field(..., description="YouTube video metadata")
    video_b_data: VideoMetadata = Field(..., description="Instagram Reel metadata")
    chunks_stored: int = Field(0, description="Total transcript chunks stored in vector DB")
    status: str = Field("success", description="Analysis status")
    message: str = Field("", description="Status message")


class ChatResponse(BaseModel):
    """Response body for POST /chat endpoint."""
    response: str = Field(..., description="AI-generated response text")
    sources: List[SourceCitation] = Field(
        default_factory=list,
        description="Citation references for the response"
    )


class HealthResponse(BaseModel):
    """Response body for GET /health endpoint."""
    status: str = Field("ok", description="Service health status")
    version: str = Field("1.0.0", description="API version")
    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat(),
        description="Current server timestamp"
    )
