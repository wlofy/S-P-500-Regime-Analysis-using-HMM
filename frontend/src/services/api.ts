/**
 * API Client for communicating with HMM backend
 */

import axios, { AxiosInstance } from 'axios';

// Default to same-origin /api path so Vite proxy handles backend routing in dev.
const API_BASE_URL = (import.meta.env.VITE_API_URL as string) || '/api/v1';

// Types
export interface SimulationParams {
  n_states?: number;
  risk_free_rate?: number;
  trading_cost_bps?: number;
}

export interface SimulationRequest {
  params?: SimulationParams;
}

export interface PriceData {
  date: string;
  close: number;
}

export interface HMMResult {
  date: string;
  regime: number;
  probability: number;
}

export interface MetricPoint {
  date: string;
  cumulative_return: number;
  daily_return: number;
  equity_value: number;
  drawdown: number;
  rolling_volatility?: number;
}

export interface SimulationOutput {
  simulation_id: string;
  start_date: string;
  end_date: string;
  price_timeline: PriceData[];
  regime_timeline: HMMResult[];
  metrics: MetricPoint[];
  total_return: number;
  annualized_return: number;
  annualized_volatility: number;
  sharpe_ratio: number;
  max_drawdown: number;
  win_rate: number;
  initial_capital: number;
  final_capital: number;
  n_states: number;
  training_days: number;
  params: SimulationParams;
}

export interface DataPreview {
  total_records: number;
  date_range: {
    start: string;
    end: string;
  };
  recent_prices: PriceData[];
  latest_close: number;
}

class APIClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  async healthCheck(): Promise<any> {
    const response = await this.client.get('/health');
    return response.data;
  }

  async runSimulation(params?: SimulationParams): Promise<SimulationOutput> {
    const payload: SimulationRequest = { params };
    const response = await this.client.post<SimulationOutput>('/simulate', payload);
    return response.data;
  }

  async getDataPreview(): Promise<DataPreview> {
    const response = await this.client.get<DataPreview>('/simulate/preview');
    return response.data;
  }
}

export const apiClient = new APIClient();
