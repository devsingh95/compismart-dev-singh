"""
Instagram Reel data extraction service.

Attempts multiple extraction strategies:
1. Instaloader (public posts, no auth needed for basic data)
2. Apify Instagram Scraper (if APIFY_API_KEY is set)
3. Demo data fallback (always works for demonstration)

Instagram aggressively blocks scraping, so the fallback ensures
the app is always functional for review/demo purposes.
"""

import re
import os
import asyncio
import logging
from typing import Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


def _extract_shortcode(url: str) -> Optional[str]:
    """
    Extract Instagram shortcode from various Reel/post URL formats.
    Supports: /reel/CODE/, /p/CODE/, /reels/CODE/
    """
    patterns = [
        r'instagram\.com/(?:reel|p|reels)/([A-Za-z0-9_-]+)',
        r'instagram\.com/.*?/(?:reel|p)/([A-Za-z0-9_-]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


async def extract_instagram_data(url: str) -> Dict[str, Any]:
    """
    Extract metadata from an Instagram Reel.
    
    Tries strategies in order:
    1. Instaloader (free, public data)
    2. Apify API (paid, more reliable)
    3. Demo data (always available)
    """
    shortcode = _extract_shortcode(url)
    if not shortcode:
        logger.warning(f"Could not parse shortcode from URL: {url}")
        return _get_demo_instagram_data(url)

    # ── Strategy 1: Instaloader ──
    try:
        data = await _try_instaloader(shortcode)
        if data:
            logger.info(f"Instagram data extracted via instaloader: {shortcode}")
            return data
    except Exception as e:
        logger.warning(f"Instaloader failed for {shortcode}: {e}")

    # ── Strategy 2: Apify API ──
    apify_key = os.getenv("APIFY_API_KEY")
    if apify_key:
        try:
            data = await _try_apify(url, apify_key)
            if data:
                logger.info(f"Instagram data extracted via Apify: {shortcode}")
                return data
        except Exception as e:
            logger.warning(f"Apify failed for {shortcode}: {e}")

    # ── Strategy 3: Demo data fallback ──
    logger.info(f"Using demo data for Instagram reel: {shortcode}")
    return _get_demo_instagram_data(url)


async def _try_instaloader(shortcode: str) -> Optional[Dict[str, Any]]:
    """Attempt extraction using instaloader (no login required for public posts)."""
    import instaloader
    
    def _fetch():
        L = instaloader.Instaloader()
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        
        views = post.video_view_count or 0 if post.is_video else 0
        likes = post.likes or 0
        comments_count = post.comments or 0
        
        engagement_rate = 0.0
        if views > 0:
            engagement_rate = round(((likes + comments_count) / views) * 100, 2)
        
        duration_secs = post.video_duration or 0 if post.is_video else 0
        hours = duration_secs // 3600
        minutes = (duration_secs % 3600) // 60
        secs = duration_secs % 60
        duration_str = f"{minutes:02d}:{secs:02d}"
        if hours > 0:
            duration_str = f"{hours:02d}:{duration_str}"
        
        upload_date = post.date_utc.strftime("%B %d, %Y") if post.date_utc else ""
        
        return {
            "video_id": shortcode,
            "platform": "instagram",
            "title": (post.caption or "")[:100] if post.caption else "Instagram Reel",
            "creator_name": post.owner_username or "Unknown",
            "thumbnail_url": post.url or "",
            "views": views,
            "likes": likes,
            "comments_count": comments_count,
            "upload_date": upload_date,
            "duration": duration_str,
            "duration_seconds": duration_secs,
            "engagement_rate": engagement_rate,
            "followers_count": post.owner_profile.followers if hasattr(post, 'owner_profile') else None,
            "transcript": post.caption or "",  # Instagram uses captions as transcript
            "caption": post.caption or "",
        }
    
    return await asyncio.to_thread(_fetch)


async def _try_apify(url: str, api_key: str) -> Optional[Dict[str, Any]]:
    """Attempt extraction using Apify Instagram Scraper API."""
    import httpx
    
    async with httpx.AsyncClient(timeout=60.0) as client:
        # Start Apify actor run
        run_response = await client.post(
            "https://api.apify.com/v2/acts/apify~instagram-scraper/runs",
            json={
                "directUrls": [url],
                "resultsType": "posts",
                "resultsLimit": 1,
            },
            params={"token": api_key},
        )
        run_data = run_response.json()
        dataset_id = run_data.get("data", {}).get("defaultDatasetId")
        
        if not dataset_id:
            return None
        
        # Wait and fetch results (with timeout)
        for _ in range(30):
            await asyncio.sleep(2)
            items_response = await client.get(
                f"https://api.apify.com/v2/datasets/{dataset_id}/items",
                params={"token": api_key},
            )
            items = items_response.json()
            if items:
                item = items[0]
                views = item.get("videoViewCount", 0) or 0
                likes = item.get("likesCount", 0) or 0
                comments_count = item.get("commentsCount", 0) or 0
                
                engagement_rate = 0.0
                if views > 0:
                    engagement_rate = round(((likes + comments_count) / views) * 100, 2)
                
                duration_secs = item.get("videoDuration", 0) or 0
                
                return {
                    "video_id": item.get("shortCode", ""),
                    "platform": "instagram",
                    "title": (item.get("caption", "") or "")[:100],
                    "creator_name": item.get("ownerUsername", "Unknown"),
                    "thumbnail_url": item.get("displayUrl", ""),
                    "views": views,
                    "likes": likes,
                    "comments_count": comments_count,
                    "upload_date": item.get("timestamp", ""),
                    "duration": f"{duration_secs // 60:02d}:{duration_secs % 60:02d}",
                    "duration_seconds": duration_secs,
                    "engagement_rate": engagement_rate,
                    "followers_count": item.get("ownerFollowerCount"),
                    "transcript": item.get("caption", ""),
                    "caption": item.get("caption", ""),
                }
        
        return None


def _get_demo_instagram_data(url: str) -> Dict[str, Any]:
    """
    Provide realistic demo data when live extraction fails.
    Models a typical viral Instagram Reel from a content creator.
    """
    shortcode = _extract_shortcode(url) or "demo_ig_001"
    
    views = 1_890_000
    likes = 142_500
    comments_count = 8_920
    engagement_rate = round(((likes + comments_count) / views) * 100, 2)
    
    return {
        "video_id": shortcode,
        "platform": "instagram",
        "title": "POV: You replaced your entire workflow with AI 🤖",
        "creator_name": "sarah.codes",
        "thumbnail_url": "https://picsum.photos/seed/instagram-reel/400/600",
        "views": views,
        "likes": likes,
        "comments_count": comments_count,
        "upload_date": "March 18, 2025",
        "duration": "00:47",
        "duration_seconds": 47,
        "engagement_rate": engagement_rate,
        "followers_count": 523_000,
        "transcript": (
            "POV you just replaced your entire workflow with AI. "
            "Step one, I use ChatGPT to outline all my content for the week. "
            "Gives me hooks, scripts, and even hashtag suggestions. "
            "Step two, Eleven Labs clones my voice so I can generate voiceovers "
            "in seconds instead of recording for hours. "
            "Step three, Runway ML generates all my B-roll. No more spending "
            "hours finding stock footage that doesn't even match. "
            "Step four, Opus Clip takes my long YouTube videos and automatically "
            "cuts them into viral short-form clips with captions. "
            "Step five, I use Canva AI for thumbnails. It knows my brand colors "
            "and creates scroll-stopping designs every time. "
            "The result? I went from posting twice a week to every single day. "
            "My engagement went up three hundred percent and I saved twenty hours "
            "a week. The creators who adapt to AI will win. The ones who don't "
            "will wonder what happened. Follow for more AI content tips. "
            "Drop a comment if you want me to make a full tutorial on any of these tools."
        ),
        "caption": (
            "POV: You replaced your entire workflow with AI 🤖\n\n"
            "5 tools that saved me 20+ hours/week:\n"
            "1. ChatGPT - Content planning\n"
            "2. ElevenLabs - Voice cloning\n"
            "3. Runway ML - B-roll generation\n"
            "4. Opus Clip - Auto short-form\n"
            "5. Canva AI - Thumbnails\n\n"
            "Follow for more AI tips! 🚀\n\n"
            "#AI #ContentCreator #Productivity #AITools #SocialMediaTips"
        ),
        "_demo": True,
    }
