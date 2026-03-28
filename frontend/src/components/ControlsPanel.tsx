/**
 * Controls Panel Component
 */

import React, { useState } from 'react';
import { SimulationParams } from '../services/api';

interface ControlsPanelProps {
  loading: boolean;
  onRun: (params: SimulationParams) => void;
}

export const ControlsPanel: React.FC<ControlsPanelProps> = ({ loading, onRun }) => {
  const [n_states, setNStates] = useState(3);
  const [risk_free_rate, setRiskFreeRate] = useState(0.04);
  const [trading_cost_bps, setTradingCostBps] = useState(2.0);

  const handleRun = () => {
    onRun({
      n_states,
      risk_free_rate,
      trading_cost_bps,
    });
  };

  return (
    <div className="card">
      <h2 className="card-title">Simulation Controls</h2>

      <div style={{ marginBottom: '24px' }}>
        <label className="label" htmlFor="n_states">
          Number of Regimes
        </label>
        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <input
            id="n_states"
            type="range"
            min="2"
            max="5"
            value={n_states}
            onChange={(e) => setNStates(parseInt(e.target.value))}
            disabled={loading}
            className="input"
            style={{ flex: 1 }}
          />
          <span style={{ minWidth: '30px', textAlign: 'center', fontWeight: '600' }}>{n_states}</span>
        </div>
        <p style={{ fontSize: '0.825rem', color: '#9ca3af', marginTop: '4px' }}>
          Number of market regimes to detect (2-5)
        </p>
      </div>

      <div style={{ marginBottom: '24px' }}>
        <label className="label" htmlFor="risk_free_rate">
          Risk-Free Rate (Annual)
        </label>
        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <input
            id="risk_free_rate"
            type="range"
            min="0.01"
            max="0.10"
            step="0.01"
            value={risk_free_rate}
            onChange={(e) => setRiskFreeRate(parseFloat(e.target.value))}
            disabled={loading}
            className="input"
            style={{ flex: 1 }}
          />
          <span style={{ minWidth: '50px', textAlign: 'center', fontWeight: '600' }}>
            {(risk_free_rate * 100).toFixed(1)}%
          </span>
        </div>
      </div>

      <div style={{ marginBottom: '24px' }}>
        <label className="label" htmlFor="trading_cost_bps">
          Trading Costs (Basis Points)
        </label>
        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <input
            id="trading_cost_bps"
            type="range"
            min="0"
            max="10"
            step="0.5"
            value={trading_cost_bps}
            onChange={(e) => setTradingCostBps(parseFloat(e.target.value))}
            disabled={loading}
            className="input"
            style={{ flex: 1 }}
          />
          <span style={{ minWidth: '50px', textAlign: 'center', fontWeight: '600' }}>
            {trading_cost_bps.toFixed(1)} bps
          </span>
        </div>
        <p style={{ fontSize: '0.825rem', color: '#9ca3af', marginTop: '4px' }}>
          Transaction costs per trade
        </p>
      </div>

      <button
        className="btn btn-primary"
        onClick={handleRun}
        disabled={loading}
        style={{ width: '100%', fontSize: '1rem', padding: '12px' }}
      >
        {loading ? (
          <>
            <span className="loading" style={{ marginRight: '8px' }}></span>
            Running Simulation...
          </>
        ) : (
          'Run Simulation'
        )}
      </button>

      <div style={{ marginTop: '16px', padding: '12px', backgroundColor: '#ecfdf5', borderRadius: '6px', border: '1px solid #a7f3d0' }}>
        <p style={{ fontSize: '0.825rem', color: '#065f46', margin: 0 }}>
          💡 Strategy: Long/Cash based on regime. Hold S&P 500 in bullish regimes, move to cash otherwise.
        </p>
      </div>
    </div>
  );
};
