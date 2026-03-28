/**
 * Zustand store for simulation state management
 */

import { create } from 'zustand';
import { SimulationOutput, SimulationParams } from './api';

export interface SimulationState {
  // Data
  simulationResult: SimulationOutput | null;
  isLoading: boolean;
  error: string | null;

  // Parameters
  params: SimulationParams;

  // UI state
  showChart: boolean;
  selectedMetric: 'return' | 'volatility' | 'sharpe';

  // Actions
  runSimulation: (params?: SimulationParams) => Promise<void>;
  setError: (error: string | null) => void;
  setParams: (params: SimulationParams) => void;
  setShowChart: (show: boolean) => void;
  setSelectedMetric: (metric: 'return' | 'volatility' | 'sharpe') => void;
  reset: () => void;
}

const initialParams: SimulationParams = {
  n_states: 3,
  risk_free_rate: 0.04,
  trading_cost_bps: 2.0,
};

export const useSimulationStore = create<SimulationState>((set) => ({
  simulationResult: null,
  isLoading: false,
  error: null,
  params: initialParams,
  showChart: false,
  selectedMetric: 'return',

  runSimulation: async (params?: SimulationParams) => {
    set({ isLoading: true, error: null });
    try {
      const { apiClient } = await import('./api');
      const result = await apiClient.runSimulation(params);
      set({ simulationResult: result, showChart: true });
    } catch (err: any) {
      const errorMessage = err.response?.data?.detail || err.message || 'Simulation failed';
      set({ error: errorMessage });
    } finally {
      set({ isLoading: false });
    }
  },

  setError: (error) => set({ error }),
  setParams: (params) => set({ params }),
  setShowChart: (show) => set({ showChart: show }),
  setSelectedMetric: (metric) => set({ selectedMetric: metric }),

  reset: () => set({
    simulationResult: null,
    isLoading: false,
    error: null,
    params: initialParams,
    showChart: false,
    selectedMetric: 'return',
  }),
}));
