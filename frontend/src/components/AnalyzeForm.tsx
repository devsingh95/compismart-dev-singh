/**
 * AnalyzeForm component - URL input form for YouTube + Instagram videos.
 * Features glassmorphism card with platform-colored indicators.
 */

import { useState } from 'react';
import type { AnalyzeRequest } from '../types';

interface AnalyzeFormProps {
  onSubmit: (request: AnalyzeRequest) => void;
  isLoading: boolean;
}

export default function AnalyzeForm({ onSubmit, isLoading }: AnalyzeFormProps) {
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [instagramUrl, setInstagramUrl] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!youtubeUrl.trim() || !instagramUrl.trim()) return;
    onSubmit({
      youtube_url: youtubeUrl.trim(),
      instagram_url: instagramUrl.trim(),
    });
  };

  return (
    <form onSubmit={handleSubmit} className="glass-card analyze-form animate-slide-up" id="analyze-form">
      <h2 className="form-title">
        Compare Videos
      </h2>

      <div className="form-grid">
        {/* YouTube URL Input */}
        <div className="input-group">
          <label className="input-label" htmlFor="youtube-url">
            <span className="platform-dot youtube" />
            Video A — YouTube
          </label>
          <input
            id="youtube-url"
            type="url"
            className="url-input"
            placeholder="https://www.youtube.com/watch?v=..."
            value={youtubeUrl}
            onChange={e => setYoutubeUrl(e.target.value)}
            required
            disabled={isLoading}
          />
        </div>

        {/* Instagram URL Input */}
        <div className="input-group">
          <label className="input-label" htmlFor="instagram-url">
            <span className="platform-dot instagram" />
            Video B — Instagram Reel
          </label>
          <input
            id="instagram-url"
            type="url"
            className="url-input"
            placeholder="https://www.instagram.com/reel/..."
            value={instagramUrl}
            onChange={e => setInstagramUrl(e.target.value)}
            required
            disabled={isLoading}
          />
        </div>
      </div>

      <button
        type="submit"
        className="analyze-btn"
        disabled={isLoading || !youtubeUrl.trim() || !instagramUrl.trim()}
        id="analyze-submit-btn"
      >
        {isLoading ? (
          <>
            <span className="loading-spinner" style={{ width: 18, height: 18, margin: 0, borderWidth: 2 }} />
            Analyzing Videos...
          </>
        ) : (
          <>
            <span className="btn-shimmer" />
            Analyze & Compare
          </>
        )}
      </button>
    </form>
  );
}
