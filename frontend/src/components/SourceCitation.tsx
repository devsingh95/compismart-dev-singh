/**
 * SourceCitation component - Displays source references for AI responses.
 * Shows video source, chunk number, and timestamp for each citation.
 */

import type { SourceCitation } from '../types';

interface SourceCitationProps {
  sources: SourceCitation[];
}

export default function SourceCitationComponent({ sources }: SourceCitationProps) {
  if (!sources || sources.length === 0) return null;

  // Deduplicate by video_source + chunk_number
  const unique = sources.filter(
    (s, i, arr) =>
      arr.findIndex(
        x => x.video_source === s.video_source && x.chunk_number === s.chunk_number
      ) === i
  );

  return (
    <div className="citations" id="source-citations">
      <div className="citations-title">Sources</div>
      {unique.map((source, idx) => (
        <div key={idx} className="citation-item">
          <span className="citation-icon" style={{ display: 'inline-flex', alignItems: 'center' }}>
            <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/></svg>
          </span>
          <span>
            {source.video_source} · Chunk {source.chunk_number}
            {source.timestamp && ` · ${source.timestamp}`}
          </span>
        </div>
      ))}
    </div>
  );
}
