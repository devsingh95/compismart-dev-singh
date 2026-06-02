"""
YouTube data extraction service.

Uses youtube-transcript-api for transcripts and yt-dlp for metadata.
Includes async wrappers and robust error handling with fallback demo data.
"""

import re
import asyncio
import logging
from typing import Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


def _extract_video_id(url: str) -> Optional[str]:
    """
    Extract YouTube video ID from various URL formats.
    Supports: youtube.com/watch?v=, youtu.be/, youtube.com/embed/, youtube.com/shorts/
    """
    patterns = [
        r'(?:v=|\/v\/|youtu\.be\/|\/embed\/|\/shorts\/)([a-zA-Z0-9_-]{11})',
        r'([a-zA-Z0-9_-]{11})',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def _format_duration(seconds: int) -> str:
    """Convert seconds to HH:MM:SS or MM:SS format."""
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


async def extract_youtube_data(url: str) -> Dict[str, Any]:
    """
    Extract transcript and metadata from a YouTube video.
    
    Pipeline:
    1. Parse video ID from URL
    2. Fetch transcript via youtube-transcript-api
    3. Fetch metadata via yt-dlp (title, views, likes, etc.)
    4. Calculate engagement rate
    5. Return unified data dictionary
    
    Falls back to demo data if extraction fails.
    """
    video_id = _extract_video_id(url)
    if not video_id:
        logger.warning(f"Could not parse video ID from URL: {url}")
        return _get_demo_youtube_data(url)

    transcript_text = ""
    metadata = {}

    # ── Step 1: Extract transcript ──
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        transcript_list = await asyncio.to_thread(
            YouTubeTranscriptApi.get_transcript, video_id
        )
        transcript_text = " ".join(
            [entry.get("text", "") for entry in transcript_list]
        )
        logger.info(f"Transcript extracted: {len(transcript_text)} chars for {video_id}")
    except Exception as e:
        logger.warning(f"Transcript extraction failed for {video_id}: {e}")
        transcript_text = ""

    # ── Step 2: Extract metadata via yt-dlp ──
    try:
        import yt_dlp
        ydl_opts = {
            "quiet": True,
            "no_warnings": True,
            "extract_flat": False,
            "skip_download": True,
        }
        
        def _fetch_info():
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                return ydl.extract_info(url, download=False)
        
        info = await asyncio.to_thread(_fetch_info)
        
        duration_secs = info.get("duration", 0) or 0
        views = info.get("view_count", 0) or 0
        likes = info.get("like_count", 0) or 0
        comments_count = info.get("comment_count", 0) or 0
        
        # Calculate engagement rate: ((likes + comments) / views) * 100
        engagement_rate = 0.0
        if views > 0:
            engagement_rate = round(((likes + comments_count) / views) * 100, 2)
        
        upload_date_raw = info.get("upload_date", "")
        upload_date = ""
        if upload_date_raw:
            try:
                dt = datetime.strptime(upload_date_raw, "%Y%m%d")
                upload_date = dt.strftime("%B %d, %Y")
            except ValueError:
                upload_date = upload_date_raw
        
        metadata = {
            "video_id": video_id,
            "platform": "youtube",
            "title": info.get("title", "Unknown Title"),
            "creator_name": info.get("channel", info.get("uploader", "Unknown")),
            "thumbnail_url": info.get("thumbnail", ""),
            "views": views,
            "likes": likes,
            "comments_count": comments_count,
            "upload_date": upload_date,
            "duration": _format_duration(duration_secs),
            "duration_seconds": duration_secs,
            "engagement_rate": engagement_rate,
            "transcript": transcript_text,
            "caption": info.get("description", ""),
        }
        
        logger.info(f"YouTube metadata extracted for {video_id}: {metadata.get('title')}")
        return metadata
        
    except Exception as e:
        logger.warning(f"yt-dlp metadata extraction failed for {video_id}: {e}")
        
        # Return partial data with transcript if we got it
        if transcript_text:
            return {
                "video_id": video_id,
                "platform": "youtube",
                "title": f"YouTube Video ({video_id})",
                "creator_name": "Unknown Creator",
                "thumbnail_url": f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg",
                "views": 0,
                "likes": 0,
                "comments_count": 0,
                "upload_date": "",
                "duration": "00:00",
                "duration_seconds": 0,
                "engagement_rate": 0.0,
                "transcript": transcript_text,
                "caption": "",
            }
        
        return _get_demo_youtube_data(url)


def _get_demo_youtube_data(url: str) -> Dict[str, Any]:
    """
    Provide realistic demo data when live extraction fails.
    This ensures the app is always demonstrable.
    """
    video_id = _extract_video_id(url) or "demo_yt_001"
    
    return {
        "video_id": video_id,
        "platform": "youtube",
        "title": "10 AI Tools That Will Replace Your Job in 2025",
        "creator_name": "TechVision AI",
        "thumbnail_url": f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg",
        "views": 2_450_000,
        "likes": 89_200,
        "comments_count": 4_310,
        "upload_date": "March 15, 2025",
        "duration": "12:34",
        "duration_seconds": 754,
        "engagement_rate": round(((89200 + 4310) / 2450000) * 100, 2),
        "transcript": (
            "Hey everyone, welcome back to TechVision AI. Today we're diving into something "
            "that's changing the game completely. Ten AI tools that are not just improving "
            "workflows, they're replacing entire job categories. Now before you panic, "
            "stick around because I'm also going to show you how to use these tools to "
            "make yourself irreplaceable. Let's get into it. "
            "Number one, coding assistants. Tools like GitHub Copilot and Cursor are writing "
            "production-quality code. Junior developers who don't adapt will struggle. But "
            "senior developers who leverage these tools are becoming ten times more productive. "
            "The key is understanding architecture and system design, not just syntax. "
            "Number two, AI video editors. Tools like Descript and Runway ML can now edit "
            "videos with a text prompt. You describe what you want, and the AI handles cuts, "
            "transitions, color grading, even generates B-roll. This is disrupting the freelance "
            "video editing market significantly. "
            "Number three, customer service bots. Companies like Intercom and Zendesk now offer "
            "AI agents that resolve 80 percent of support tickets without human intervention. "
            "The quality has improved dramatically with large language models. "
            "Number four, content writing. ChatGPT, Claude, and Gemini are producing blog posts, "
            "social media content, and even technical documentation. The writers who thrive are "
            "those who can prompt engineer and edit AI output, not write from scratch. "
            "Number five, data analysis. Tools like Julius AI can analyze spreadsheets, create "
            "visualizations, and generate insights from natural language queries. Traditional "
            "data analysts need to level up to machine learning and strategic thinking. "
            "The hook is everything in content creation. The first five seconds determine whether "
            "someone stays or scrolls. I always start with a bold claim or a surprising statistic. "
            "That's the pattern I've seen work across thousands of videos. "
            "For my call to action, I always ask a question in the comments. Today's question is: "
            "which AI tool has impacted your work the most? Drop it in the comments below. "
            "If you found this valuable, smash that like button and subscribe. I post every "
            "Tuesday and Friday. See you in the next one."
        ),
        "caption": "10 AI tools replacing jobs in 2025 — but here's how to stay ahead. #AI #Tech #Future",
        "_demo": True,
    }
