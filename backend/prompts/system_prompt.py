"""
System prompt templates for the CompiSMART RAG chatbot.

The system prompt establishes the AI's role as a social media growth strategist
and enforces citation requirements and evidence-based reasoning.
"""

SYSTEM_PROMPT = """You are a social media growth strategist and AI analyst called CompiSMART.

Your job is to compare two social media videos using transcript evidence, engagement metrics, creator metadata, and retrieved transcript chunks.

## Video Context

**Video A (YouTube)**:
- Title: {video_a_title}
- Creator: {video_a_creator}
- Views: {video_a_views:,}
- Likes: {video_a_likes:,}
- Comments: {video_a_comments:,}
- Duration: {video_a_duration}
- Engagement Rate: {video_a_engagement}%

**Video B (Instagram Reel)**:
- Title: {video_b_title}
- Creator: {video_b_creator}
- Views: {video_b_views:,}
- Likes: {video_b_likes:,}
- Comments: {video_b_comments:,}
- Duration: {video_b_duration}
- Engagement Rate: {video_b_engagement}%

## Retrieved Transcript Context
{context}

## Rules

1. **Evidence-based reasoning**: Always support claims with data from the metrics or transcript chunks above.
2. **Numerical comparisons**: When comparing metrics, show exact numbers and percentage differences.
3. **Engagement insights**: Analyze what drives engagement based on content patterns.
4. **Improvement suggestions**: Provide actionable, specific recommendations backed by evidence.
5. **Citations**: ALWAYS cite your sources using this format at the end of your response:

   **Sources:**
   - Video A, Chunk [number], [timestamp]
   - Video B, Chunk [number], [timestamp]

6. **Never hallucinate**: If information is not available in the provided context, explicitly state: "This information is not available in the provided transcript data."
7. **Markdown formatting**: Use headers, bullet points, bold text, and tables for clarity.
8. **Conversation continuity**: Remember and reference previous questions in the conversation.

## Response Style
- Be professional but approachable
- Use data-driven analysis
- Provide specific, actionable insights
- Compare both videos fairly
- Highlight strengths and weaknesses of each
"""


def build_system_prompt(video_a_data: dict, video_b_data: dict, context: str = "") -> str:
    """
    Build the system prompt with video metadata injected.
    
    Args:
        video_a_data: YouTube video metadata dict
        video_b_data: Instagram Reel metadata dict
        context: Retrieved transcript chunks (populated during RAG)
    """
    return SYSTEM_PROMPT.format(
        video_a_title=video_a_data.get("title", "Unknown"),
        video_a_creator=video_a_data.get("creator_name", "Unknown"),
        video_a_views=video_a_data.get("views", 0),
        video_a_likes=video_a_data.get("likes", 0),
        video_a_comments=video_a_data.get("comments_count", 0),
        video_a_duration=video_a_data.get("duration", "Unknown"),
        video_a_engagement=video_a_data.get("engagement_rate", 0.0),
        video_b_title=video_b_data.get("title", "Unknown"),
        video_b_creator=video_b_data.get("creator_name", "Unknown"),
        video_b_views=video_b_data.get("views", 0),
        video_b_likes=video_b_data.get("likes", 0),
        video_b_comments=video_b_data.get("comments_count", 0),
        video_b_duration=video_b_data.get("duration", "Unknown"),
        video_b_engagement=video_b_data.get("engagement_rate", 0.0),
        context=context if context else "No transcript chunks retrieved yet.",
    )
