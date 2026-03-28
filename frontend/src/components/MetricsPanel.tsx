/**
 * Metrics Panel Component
 */

import React from 'react';
import { SimulationOutput } from '../services/api';

interface MetricsPanelProps {
  data: SimulationOutput | null;
}

export const MetricsPanel: React.FC<MetricsPanelProps> = ({ data }) => {
  if (!data) {
    return (
      <div className="card">
        <h2 className="card-title">Performance Metrics</h2>
        <p style={{ color: '#9ca3af' }}>Run a simulation to view metrics</p>
      </div>
    );
  }

  const formatPercent = (value: number) => `${value.toFixed(2)}%`;
  const formatCurrency = (value: number) => `$${value.toLocaleString('en-US', { maximumFractionDigits: 0 })}`;

  const metrics = [
    {
      label: 'Total Return',
      value: formatPercent(data.total_return * 100),
      color: data.total_return >= 0 ? '#10b981' : '#ef4444',
    },
    {
      label: 'Annualized Return',
      value: formatPercent(data.annualized_return),
      color: data.annualized_return >= 0 ? '#10b981' : '#ef4444',
    },
    {
      label: 'Annualized Volatility',
      value: formatPercent(data.annualized_volatility),
      color: '#6b7280',
    },
    {
      label: 'Sharpe Ratio',
      value: data.sharpe_ratio.toFixed(2),
      color: data.sharpe_ratio >= 0 ? '#10b981' : '#ef4444',
    },
    {
      label: 'Max Drawdown',
      value: formatPercent(data.max_drawdown),
      color: data.max_drawdown <= 0 ? '#10b981' : '#ef4444',
    },
    {
      label: 'Win Rate',
      value: formatPercent(data.win_rate * 100),
      color: data.win_rate >= 0.5 ? '#10b981' : '#ef4444',
    },
    {
      label: 'Initial Capital',
      value: formatCurrency(data.initial_capital),
      color: '#3b82f6',
    },
    {
      label: 'Final Capital',
      value: formatCurrency(data.final_capital),
      color: '#3b82f6',
    },
  ];

  return (
    <div className="card">
      <h2 className="card-title">Performance Metrics</h2>
      <div className="grid grid-cols-2" style={{ '--columns': 2 } as any}>
        {metrics.map((metric) => (
          <div key={metric.label} style={{ borderTop: '1px solid #e5e7eb', paddingTop: '12px', marginTop: '12px' }}>
            <div style={{ fontSize: '0.875rem', color: '#6b7280', marginBottom: '4px' }}>{metric.label}</div>
            <div style={{ fontSize: '1.25rem', fontWeight: '600', color: metric.color }}>
              {metric.value}
            </div>
          </div>
        ))}
      </div>

      <div style={{ marginTop: '24px', paddingTop: '16px', borderTop: '1px solid #e5e7eb' }}>
        <h3 style={{ fontSize: '0.875rem', color: '#6b7280', marginBottom: '8px' }}>Model Info</h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px', fontSize: '0.875rem' }}>
          <div>
            <span style={{ color: '#6b7280' }}>Regimes: </span>
            <span style={{ fontWeight: '500' }}>{data.n_states}</span>
          </div>
          <div>
            <span style={{ color: '#6b7280' }}>Training Days: </span>
            <span style={{ fontWeight: '500' }}>{data.training_days}</span>
          </div>
          <div>
            <span style={{ color: '#6b7280' }}>Test Period: </span>
            <span style={{ fontWeight: '500' }}>{data.start_date} to {data.end_date}</span>
          </div>
          <div>
            <span style={{ color: '#6b7280' }}>Risk-Free Rate: </span>
            <span style={{ fontWeight: '500' }}>{((data.params.risk_free_rate ?? 0) * 100).toFixed(1)}%</span>
          </div>
        </div>
      </div>
    </div>
  );
};
