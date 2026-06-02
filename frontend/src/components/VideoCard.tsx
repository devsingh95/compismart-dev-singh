/**
 * VideoCard component - Displays video metadata with premium design.
 * Shows thumbnail, metrics grid, and engagement rate bar.
 */

import type { VideoMetadata } from '../types';

interface VideoCardProps {
  video: VideoMetadata;
  label: string;  // "Video A" or "Video B"
}

/** Format large numbers with K/M suffix */
function formatNumber(num: number): string {
  if (num >= 1_000_000) return (num / 1_000_000).toFixed(1) + 'M';
  if (num >= 1_000) return (num / 1_000).toFixed(1) + 'K';
  return num.toLocaleString();
}

export default function VideoCard({ video, label }: VideoCardProps) {
  const isYouTube = video.platform === 'youtube';
  const platformLabel = isYouTube ? 'YouTube' : 'Instagram';

  // Engagement rate bar width (capped at 100% for visual)
  const barWidth = Math.min(video.engagement_rate * 10, 100);

  return (
    <div className="glass-card video-card animate-slide-up" id={`video-card-${label.toLowerCase().replace(' ', '-')}`}>
      {/* Thumbnail Header */}
      <div className="video-card-header">
        {video.thumbnail_url ? (
          <img
            src={video.thumbnail_url}
            alt={video.title || 'Video thumbnail'}
            className="video-thumbnail"
            onError={(e) => {
              (e.target as HTMLImageElement).style.display = 'none';
              (e.target as HTMLImageElement).parentElement!.classList.add('video-thumbnail-placeholder');
              (e.target as HTMLImageElement).parentElement!.textContent = isYouTube ? 'YouTube Thumbnail' : 'Instagram Thumbnail';
            }}
          />
        ) : (
          <div className="video-thumbnail-placeholder">
            {isYouTube ? 'YouTube' : 'Instagram'}
          </div>
        )}

        <span className={`platform-badge ${isYouTube ? 'youtube' : 'instagram'}`}>
          {platformLabel}
        </span>
        <span className="video-label">{label}</span>
        {video.duration && (
          <span className="duration-badge">{video.duration}</span>
        )}
      </div>

      {/* Card Body */}
      <div className="video-card-body">
        <h3 className="video-title">{video.title || 'Untitled Video'}</h3>

        <div className="video-creator">
          <span className="creator-avatar">
            {video.creator_name.charAt(0).toUpperCase()}
          </span>
          {video.creator_name}
          {video.followers_count && (
            <span style={{ color: 'var(--text-tertiary)', fontSize: '0.7rem' }}>
              · {formatNumber(video.followers_count)} followers
            </span>
          )}
        </div>

        {video.upload_date && (
          <div className="video-upload-date">Uploaded: {video.upload_date}</div>
        )}

        <div className="metrics-grid">
          <div className="metric-item">
            <div className="metric-icon" style={{ color: 'var(--color-views)', display: 'flex', alignItems: 'center', gap: '4px' }}>
              <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/></svg>
            </div>
            <div className="metric-value" style={{ color: 'var(--color-views)' }}>
              {formatNumber(video.views)}
            </div>
            <div className="metric-label">Views</div>
          </div>

          <div className="metric-item">
            <div className="metric-icon" style={{ color: 'var(--color-likes)', display: 'flex', alignItems: 'center', gap: '4px' }}>
              <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>
            </div>
            <div className="metric-value" style={{ color: 'var(--color-likes)' }}>
              {formatNumber(video.likes)}
            </div>
            <div className="metric-label">Likes</div>
          </div>

          <div className="metric-item">
            <div className="metric-icon" style={{ color: 'var(--color-comments)', display: 'flex', alignItems: 'center', gap: '4px' }}>
              <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
            </div>
            <div className="metric-value" style={{ color: 'var(--color-comments)' }}>
              {formatNumber(video.comments_count)}
            </div>
            <div className="metric-label">Comments</div>
          </div>

          <div className="metric-item">
            <div className="metric-icon" style={{ color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: '4px' }}>
              <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
            </div>
            <div className="metric-value">{video.duration || '—'}</div>
            <div className="metric-label">Duration</div>
          </div>
        </div>

        <div className="engagement-section">
          <div className="engagement-header">
            <span className="engagement-label">Engagement Rate</span>
            <span className="engagement-value">{video.engagement_rate.toFixed(2)}%</span>
          </div>
          <div className="engagement-bar-track">
            <div
              className="engagement-bar-fill"
              style={{ width: `${barWidth}%` }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
