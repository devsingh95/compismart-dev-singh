/**
 * CompiSMART - TypeScript type definitions
 * 
 * Shared types for video metadata, chat messages, citations,
 * and API request/response contracts.
 */

// ─────────────────────────────────────────────
// Video Data Types
// ─────────────────────────────────────────────

export interface VideoMetadata {
  video_id: string;
  platform: 'youtube' | 'instagram';
  title: string | null;
  creator_name: string;
  thumbnail_url: string | null;
  views: number;
  likes: number;
  comments_count: number;
  upload_date: string | null;
  duration: string | null;
  duration_seconds: number;
  engagement_rate: number;
  followers_count?: number | null;
  transcript: string | null;
  caption: string | null;
}

// ─────────────────────────────────────────────
// Chat Types
// ─────────────────────────────────────────────

export interface SourceCitation {
  video_source: string;
  chunk_number: number;
  timestamp: string | null;
  text_excerpt: string | null;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  sources?: SourceCitation[];
  timestamp: Date;
  isLoading?: boolean;
}

// ─────────────────────────────────────────────
// API Request/Response Types
// ─────────────────────────────────────────────

export interface AnalyzeRequest {
  youtube_url: string;
  instagram_url: string;
}

export interface AnalyzeResponse {
  video_a_data: VideoMetadata;
  video_b_data: VideoMetadata;
  chunks_stored: number;
  status: string;
  message: string;
}

export interface ChatRequest {
  message: string;
}

export interface ChatResponse {
  response: string;
  sources: SourceCitation[];
}

export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
}

// ─────────────────────────────────────────────
// UI State Types
// ─────────────────────────────────────────────

export interface AnalysisState {
  isLoading: boolean;
  isAnalyzed: boolean;
  videoA: VideoMetadata | null;
  videoB: VideoMetadata | null;
  error: string | null;
  chunksStored: number;
}

export type Theme = 'dark' | 'light';
