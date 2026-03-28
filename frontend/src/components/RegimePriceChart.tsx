/**
 * Price and Regime Chart Component
 */

import React from 'react';
import Plot from 'react-plotly.js';
import { SimulationOutput } from '../services/api';

interface RegimePriceChartProps {
  data: SimulationOutput | null;
  loading?: boolean;
}

const REGIME_COLORS: Record<number, string> = {
  0: '#10b981', // Bullish - green
  1: '#6b7280', // Neutral - gray
  2: '#ef4444', // Bearish - red
};

const REGIME_NAMES: { [key: number]: string } = {
  0: 'Bullish',
  1: 'Neutral',
  2: 'Bearish',
};

export const RegimePriceChart: React.FC<RegimePriceChartProps> = ({ data, loading }) => {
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
        <p>Run a simulation to view price and regime chart</p>
      </div>
    );
  }

  const dates = data.price_timeline.map((p) => p.date);
  const prices = data.price_timeline.map((p) => p.close);
  const regimes = data.regime_timeline.map((r) => r.regime);

  // Create traces for each regime
  const uniqueRegimes = Array.from(new Set(regimes)).sort();
  const regimeTraces = uniqueRegimes.map((regime) => ({
    x: dates.filter((_, i) => regimes[i] === regime),
    y: prices.filter((_, i) => regimes[i] === regime),
    mode: 'markers' as const,
    name: REGIME_NAMES[regime],
    marker: {
      size: 6,
      color: REGIME_COLORS[regime],
      opacity: 0.7,
    },
    type: 'scatter' as const,
  }));

  // Price line trace
  const priceTrace = {
    x: dates,
    y: prices,
    mode: 'lines' as const,
    name: 'S&P 500 Price',
    line: {
      color: 'rgba(59, 130, 246, 0.5)',
      width: 2,
    },
    type: 'scatter' as const,
  };

  const traces = [priceTrace, ...regimeTraces];

  const layout = {
    title: 'S&P 500 Price with Inferred Regimes',
    xaxis: { title: 'Date' },
    yaxis: { title: 'Price (USD)' },
    height: 500,
    plot_bgcolor: '#fafafa',
    paper_bgcolor: '#ffffff',
    hovermode: 'x unified' as const,
    margin: { t: 50, r: 50, b: 50, l: 60 },
  };

  return (
    <div className="card">
      <Plot
        data={traces as any}
        layout={layout as any}
        style={{ width: '100%' }}
      />
    </div>
  );
};
