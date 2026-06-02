"""
Engagement rate calculation service.

Formula: engagement_rate = ((likes + comments) / views) * 100
Results are displayed with two decimal places.
"""

import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


def calculate_engagement_rate(likes: int, comments: int, views: int) -> float:
    """
    Calculate engagement rate as a percentage.
    
    Formula: ((likes + comments) / views) * 100
    
    Args:
        likes: Total like count
        comments: Total comment count  
        views: Total view count
        
    Returns:
        Engagement rate rounded to 2 decimal places.
        Returns 0.0 if views is 0 to avoid division by zero.
    """
    if views <= 0:
        logger.warning("Views count is 0 or negative, returning 0.0 engagement rate")
        return 0.0
    
    rate = ((likes + comments) / views) * 100
    return round(rate, 2)


def compare_engagement_metrics(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compare engagement metrics between two videos.
    
    Returns a structured comparison with percentage differences
    and a winner determination.
    """
    rate_a = video_a.get("engagement_rate", 0.0)
    rate_b = video_b.get("engagement_rate", 0.0)
    
    # Determine which video has higher engagement
    if rate_a > rate_b:
        winner = "Video A"
        difference = round(rate_a - rate_b, 2)
        ratio = round(rate_a / rate_b, 2) if rate_b > 0 else float('inf')
    elif rate_b > rate_a:
        winner = "Video B"
        difference = round(rate_b - rate_a, 2)
        ratio = round(rate_b / rate_a, 2) if rate_a > 0 else float('inf')
    else:
        winner = "Tie"
        difference = 0.0
        ratio = 1.0
    
    return {
        "video_a_engagement": rate_a,
        "video_b_engagement": rate_b,
        "winner": winner,
        "difference_pct": difference,
        "ratio": ratio,
        "video_a_metrics": {
            "views": video_a.get("views", 0),
            "likes": video_a.get("likes", 0),
            "comments": video_a.get("comments_count", 0),
        },
        "video_b_metrics": {
            "views": video_b.get("views", 0),
            "likes": video_b.get("likes", 0),
            "comments": video_b.get("comments_count", 0),
        },
    }
