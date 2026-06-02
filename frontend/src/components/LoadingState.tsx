/**
 * LoadingState component - Full-screen loading overlay with progress steps.
 * Shows animated spinner and step-by-step pipeline status.
 */

import { useState, useEffect } from 'react';

const LOADING_STEPS = [
  { label: 'Extracting YouTube data...', delay: 0 },
  { label: 'Extracting Instagram Reel data...', delay: 2000 },
  { label: 'Processing transcripts...', delay: 5000 },
  { label: 'Generating embeddings...', delay: 8000 },
  { label: 'Storing in vector database...', delay: 11000 },
  { label: 'Initializing RAG pipeline...', delay: 14000 },
];

export default function LoadingState() {
  const [activeStep, setActiveStep] = useState(0);

  useEffect(() => {
    const timers = LOADING_STEPS.map((step, idx) =>
      setTimeout(() => setActiveStep(idx), step.delay)
    );
    return () => timers.forEach(clearTimeout);
  }, []);

  return (
    <div className="loading-overlay" id="loading-overlay">
      <div className="glass-card loading-card">
        <div className="loading-spinner" />
        <div className="loading-text">Analyzing Videos</div>
        <div className="loading-subtext">
          This may take 15–30 seconds depending on video length
        </div>

        <div className="loading-steps">
          {LOADING_STEPS.map((step, idx) => (
            <div
              key={idx}
              className={`loading-step ${
                idx < activeStep ? 'done' : idx === activeStep ? 'active' : ''
              }`}
            >
              <span className="loading-step-icon" style={{ display: 'inline-flex', alignItems: 'center', justifyContent: 'center', width: 16, height: 16 }}>
                {idx < activeStep ? (
                  <svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#10b981" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
                ) : idx === activeStep ? (
                  <span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', backgroundColor: 'var(--brand-primary)', animation: 'pulse-dot 1.5s infinite' }} />
                ) : (
                  <span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', border: '1.5px solid var(--text-tertiary)' }} />
                )}
              </span>
              {step.label}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
