/**
 * Custom hook for managing analysis state.
 * Handles video URL submission, loading states, and error management.
 */

import { useState, useCallback } from 'react';
import type { AnalysisState, AnalyzeRequest } from '../types';
import { analyzeVideos } from '../services/api';

const initialState: AnalysisState = {
  isLoading: false,
  isAnalyzed: false,
  videoA: null,
  videoB: null,
  error: null,
  chunksStored: 0,
};

export function useAnalysis() {
  const [state, setState] = useState<AnalysisState>(initialState);

  const analyze = useCallback(async (request: AnalyzeRequest) => {
    setState(prev => ({ ...prev, isLoading: true, error: null }));

    try {
      const response = await analyzeVideos(request);

      setState({
        isLoading: false,
        isAnalyzed: true,
        videoA: response.video_a_data,
        videoB: response.video_b_data,
        error: null,
        chunksStored: response.chunks_stored,
      });

      return response;
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Analysis failed';
      setState(prev => ({
        ...prev,
        isLoading: false,
        error: message,
      }));
      throw error;
    }
  }, []);

  const reset = useCallback(() => {
    setState(initialState);
  }, []);

  return { ...state, analyze, reset };
}
