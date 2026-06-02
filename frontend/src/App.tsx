/**
 * CompiSMART — Main Application Component
 * 
 * AI-powered social media video comparison platform.
 * Orchestrates the full UI: header, URL form, video cards,
 * chat interface, suggested questions, and transcript viewer.
 */

import { useAnalysis } from './hooks/useAnalysis';
import { useChat } from './hooks/useChat';
import { useTheme } from './hooks/useTheme';

import Header from './components/Header';
import AnalyzeForm from './components/AnalyzeForm';
import VideoCard from './components/VideoCard';
import ChatInterface from './components/ChatInterface';
import SuggestedQuestions from './components/SuggestedQuestions';
import TranscriptViewer from './components/TranscriptViewer';
import LoadingState from './components/LoadingState';
import ExportButton from './components/ExportButton';

import type { AnalyzeRequest } from './types';

export default function App() {
  const { theme, toggleTheme } = useTheme();
  const analysis = useAnalysis();
  const chat = useChat();

  const handleAnalyze = async (request: AnalyzeRequest) => {
    try {
      await analysis.analyze(request);
      // Chat is ready after analysis completes
    } catch {
      // Error is handled in the hook
    }
  };

  return (
    <>
      {/* Background Mesh Gradient */}
      <div className="bg-mesh" />

      {/* Header */}
      <Header theme={theme} onToggleTheme={toggleTheme} />

      {/* Main Content */}
      <main className="main-container">
        {/* URL Input Form */}
        <AnalyzeForm onSubmit={handleAnalyze} isLoading={analysis.isLoading} />

        {/* Error Banner */}
        {analysis.error && (
          <div className="error-banner" id="error-banner">
            ⚠️ {analysis.error}
          </div>
        )}

        {/* Loading Overlay */}
        {analysis.isLoading && <LoadingState />}

        {/* Video Comparison Section (shown after analysis) */}
        {analysis.isAnalyzed && analysis.videoA && analysis.videoB && (
          <>
            {/* Side-by-side Video Cards */}
            <div className="comparison-grid" id="comparison-grid">
              <VideoCard video={analysis.videoA} label="Video A" />
              <VideoCard video={analysis.videoB} label="Video B" />
            </div>

            {/* Chat + Suggested Questions */}
            <div className="chat-section" id="chat-section">
              <div>
                {/* Export Report Button */}
                <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                  <ExportButton
                    videoA={analysis.videoA}
                    videoB={analysis.videoB}
                    messages={chat.messages}
                  />
                </div>

                {/* Chat Interface */}
                <ChatInterface
                  messages={chat.messages}
                  isLoading={chat.isLoading}
                  onSendMessage={chat.sendMessage}
                  onClearChat={chat.clearMessages}
                />
              </div>

              {/* Suggested Questions Sidebar */}
              <SuggestedQuestions
                onSelect={chat.sendMessage}
                disabled={chat.isLoading}
              />
            </div>

            {/* Transcript Viewer */}
            <TranscriptViewer
              transcriptA={analysis.videoA.transcript}
              transcriptB={analysis.videoB.transcript}
              creatorA={analysis.videoA.creator_name}
              creatorB={analysis.videoB.creator_name}
            />
          </>
        )}
      </main>

      {/* Footer */}
      <footer style={{
        textAlign: 'center',
        padding: '2rem 1rem',
        color: 'var(--text-tertiary)',
        fontSize: '0.75rem',
        borderTop: '1px solid var(--border-secondary)',
        marginTop: '2rem',
      }}>
        <p>
          <strong style={{ color: 'var(--text-secondary)' }}>CompiSMART by Dev singh</strong> — AI-Powered Social Media Video Comparison
        </p>
      </footer>
    </>
  );
}
