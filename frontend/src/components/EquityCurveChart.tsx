/**
 * Equity Curve and Benchmark Chart Component
 */

import React from 'react';
import Plot from 'react-plotly.js';
import { SimulationOutput } from '../services/api';

interface EquityCurveChartProps {
  data: SimulationOutput | null;
  loading?: boolean;
}

export const EquityCurveChart: React.FC<EquityCurveChartProps> = ({ data, loading }) => {
  if (loading) {
    return (
      <div className="card" style={{ height: '500px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="loading"></div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="card" style={{ height: '500px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <p>Run a simulation to view equity curve</p>
      </div>
    );
  }

  const dates = data.metrics.map((m) => m.date);
  const equityValues = data.metrics.map((m) => m.equity_value);

  // Strategy trace
  const strategyTrace = {
    x: dates,
    y: equityValues,
    mode: 'lines' as const,
    name: 'HMM Strategy',
    line: {
      color: '#3b82f6',
      width: 3,
    },
    fill: 'tozeroy' as const,
    fillcolor: 'rgba(59, 130, 246, 0.1)',
    type: 'scatter' as const,
  };

  // Benchmark trace
  const firstPrice = data.price_timeline[0]?.close ?? 1;
  const benchmarkValues = data.price_timeline.map(
    (p) => data.initial_capital * (p.close / firstPrice)
  );

  const benchmarkTrace = {
    x: dates,
    y: benchmarkValues,
    mode: 'lines' as const,
    name: 'Buy & Hold',
    line: {
      color: '#6b7280',
      width: 2,
      dash: 'dash' as const,
    },
    type: 'scatter' as const,
  };

  const layout = {
    title: 'Portfolio Equity Curve - HMM Strategy vs Buy & Hold',
    xaxis: { title: 'Date' },
    yaxis: { title: 'Portfolio Value (USD)' },
    height: 500,
    plot_bgcolor: '#fafafa',
    paper_bgcolor: '#ffffff',
    hovermode: 'x unified' as const,
    margin: { t: 50, r: 50, b: 50, l: 60 },
  };

  return (
    <div className="card">
      <Plot
        data={[strategyTrace, benchmarkTrace] as any}
        layout={layout as any}
        style={{ width: '100%' }}
      />
    </div>
  );
};
