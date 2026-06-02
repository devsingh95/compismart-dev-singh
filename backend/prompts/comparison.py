"""
Comparative analysis prompt templates and functions.

Provides structured comparison functions for different aspects
of social media video analysis. Each function generates a focused
prompt for the RAG system.
"""

from typing import Dict, Any


def compare_engagement(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> str:
    """Generate a prompt for engagement rate comparison."""
    return (
        f"Compare the engagement rates of these two videos in detail.\n"
        f"Video A ({video_a.get('platform', 'youtube')}): "
        f"{video_a.get('engagement_rate', 0)}% engagement "
        f"({video_a.get('likes', 0):,} likes, {video_a.get('comments_count', 0):,} comments, "
        f"{video_a.get('views', 0):,} views)\n"
        f"Video B ({video_b.get('platform', 'instagram')}): "
        f"{video_b.get('engagement_rate', 0)}% engagement "
        f"({video_b.get('likes', 0):,} likes, {video_b.get('comments_count', 0):,} comments, "
        f"{video_b.get('views', 0):,} views)\n"
        f"Analyze what factors contributed to the engagement difference."
    )


def compare_hooks(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> str:
    """Generate a prompt for comparing the first 5 seconds hook."""
    return (
        "Compare the opening hooks (first 5 seconds) of both videos. "
        "Analyze what each creator did to capture attention immediately. "
        "Which hook is more effective and why? "
        "Consider: curiosity gap, bold claims, visual impact, and audience targeting."
    )


def compare_structure(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> str:
    """Generate a prompt for content structure comparison."""
    return (
        "Compare the content structure and flow of both videos. "
        "Analyze: introduction style, main content organization, pacing, "
        "transition techniques, and conclusion/wrap-up. "
        f"Note that Video A is {video_a.get('duration', 'unknown')} long "
        f"and Video B is {video_b.get('duration', 'unknown')} long."
    )


def compare_cta(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> str:
    """Generate a prompt for call-to-action comparison."""
    return (
        "Compare the call-to-action (CTA) strategies in both videos. "
        "Analyze: CTA placement, strength, specificity, and likely effectiveness. "
        "Which video has a more compelling CTA and why?"
    )


def compare_storytelling(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> str:
    """Generate a prompt for storytelling technique comparison."""
    return (
        "Compare the storytelling techniques used in both videos. "
        "Analyze: narrative structure, emotional appeal, personal anecdotes, "
        "audience connection, and persuasion techniques."
    )


def compare_keywords(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> str:
    """Generate a prompt for keyword and topic analysis."""
    return (
        "Analyze and compare the key topics, keywords, and themes in both videos. "
        "Which video covers its topic more comprehensively? "
        "Are there SEO or discoverability advantages for either video?"
    )


def compare_sentiment(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> str:
    """Generate a prompt for sentiment analysis comparison."""
    return (
        "Analyze the overall sentiment and tone of both videos. "
        "Consider: positivity/negativity, urgency, authority, relatability, "
        "and emotional tone. How does the tone affect audience engagement?"
    )


def compare_audience_interest(video_a: Dict[str, Any], video_b: Dict[str, Any]) -> str:
    """Generate a prompt for audience interest analysis."""
    return (
        "Based on the engagement metrics and content analysis, compare the "
        "audience interest levels for both videos. "
        f"Video A has {video_a.get('views', 0):,} views with "
        f"{video_a.get('engagement_rate', 0)}% engagement. "
        f"Video B has {video_b.get('views', 0):,} views with "
        f"{video_b.get('engagement_rate', 0)}% engagement. "
        "What does this tell us about audience preferences and content-market fit?"
    )


# Registry of all comparison functions for easy access
COMPARISON_FUNCTIONS = {
    "engagement": compare_engagement,
    "hooks": compare_hooks,
    "structure": compare_structure,
    "cta": compare_cta,
    "storytelling": compare_storytelling,
    "keywords": compare_keywords,
    "sentiment": compare_sentiment,
    "audience_interest": compare_audience_interest,
}
