/**
 * TranscriptViewer component - Searchable transcript viewer with tabs.
 * Supports highlighting search terms and switching between video transcripts.
 */

import { useState, useMemo } from 'react';

interface TranscriptViewerProps {
  transcriptA: string | null;
  transcriptB: string | null;
  creatorA: string;
  creatorB: string;
}

export default function TranscriptViewer({
  transcriptA,
  transcriptB,
  creatorA,
  creatorB,
}: TranscriptViewerProps) {
  const [activeTab, setActiveTab] = useState<'a' | 'b'>('a');
  const [searchQuery, setSearchQuery] = useState('');

  const currentTranscript = activeTab === 'a' ? transcriptA : transcriptB;

  // Highlight search terms in transcript
  const highlightedContent = useMemo(() => {
    if (!currentTranscript) return '<em>No transcript available.</em>';
    if (!searchQuery.trim()) return currentTranscript;

    const regex = new RegExp(`(${searchQuery.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
    return currentTranscript.replace(regex, '<span class="highlight">$1</span>');
  }, [currentTranscript, searchQuery]);

  if (!transcriptA && !transcriptB) return null;

  return (
    <div className="transcript-viewer" id="transcript-viewer">
      <div className="glass-card transcript-panel">
        <h3 style={{ fontSize: '0.9rem', fontWeight: 700, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          Transcript Viewer
        </h3>

        {/* Tabs */}
        <div className="transcript-tabs">
          <button
            className={`transcript-tab ${activeTab === 'a' ? 'active' : ''}`}
            onClick={() => setActiveTab('a')}
            id="transcript-tab-a"
          >
            {creatorA} (Video A)
          </button>
          <button
            className={`transcript-tab ${activeTab === 'b' ? 'active' : ''}`}
            onClick={() => setActiveTab('b')}
            id="transcript-tab-b"
          >
            {creatorB} (Video B)
          </button>
        </div>

        {/* Search */}
        <div className="transcript-search">
          <span className="search-icon">
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          </span>
          <input
            type="text"
            placeholder="Search in transcript..."
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            id="transcript-search-input"
          />
        </div>

        {/* Content */}
        <div
          className="transcript-content"
          dangerouslySetInnerHTML={{ __html: highlightedContent }}
          id="transcript-content"
        />
      </div>
    </div>
  );
}
