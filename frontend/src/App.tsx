/**
 * Main App Component
 */

import React, { useEffect } from 'react';
import { useSimulationStore } from './services/store';
import { ControlsPanel } from './components/ControlsPanel';
import { RegimePriceChart } from './components/RegimePriceChart';
import { EquityCurveChart } from './components/EquityCurveChart';
import { MetricsPanel } from './components/MetricsPanel';
import './styles/theme.css';

const App: React.FC = () => {
  const { simulationResult, isLoading, error, runSimulation } = useSimulationStore();

  useEffect(() => {
    // Optional: Run initial simulation on load
    // runSimulation();
  }, []);

  return (
    <div style={{ minHeight: '100vh', backgroundColor: '#fafafa' }}>
      {/* Header */}
      <header style={{ backgroundColor: '#ffffff', borderBottom: '1px solid #e5e7eb', padding: '24px' }}>
        <div style={{ maxWidth: '1400px', margin: '0 auto' }}>
          <h1 style={{ margin: '0 0 8px 0' }}>HMM S&P 500 Regime Analysis</h1>
          <p style={{ margin: '0', color: '#6b7280', fontSize: '0.875rem' }}>
            Hidden Markov Model strategy backtesting with interactive analysis
          </p>
        </div>
      </header>

      {/* Main Content */}
      <main style={{ maxWidth: '1400px', margin: '0 auto', padding: '24px' }}>
        {/* Error Alert */}
        {error && (
          <div className="alert alert-error" style={{ marginBottom: '24px' }}>
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* Top Row: Controls and Key Metrics */}
        <div className="grid grid-cols-2" style={{ marginBottom: '24px', '--columns': 2 } as any}>
          <div>
            <ControlsPanel
              loading={isLoading}
              onRun={runSimulation}
            />
          </div>

          <div>
            <MetricsPanel data={simulationResult} />
          </div>
        </div>

        {/* Charts Row */}
        <div style={{ marginBottom: '24px' }}>
          <RegimePriceChart data={simulationResult} loading={isLoading} />
        </div>

        <div style={{ marginBottom: '24px' }}>
          <EquityCurveChart data={simulationResult} loading={isLoading} />
        </div>

        {/* Info Section */}
        <div className="card">
          <h2 className="card-title">About This Analysis</h2>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
            <div>
              <h3 style={{ fontSize: '1rem', fontWeight: '600', marginBottom: '8px' }}>Hidden Markov Model</h3>
              <p style={{ fontSize: '0.875rem', color: '#6b7280', margin: 0 }}>
                Uses HMM to identify market regimes (bullish, neutral, bearish) based on returns and volatility. 
                The model is trained on historical data and then used to infer regimes on recent data.
              </p>
            </div>
            <div>
              <h3 style={{ fontSize: '1rem', fontWeight: '600', marginBottom: '8px' }}>Long/Cash Strategy</h3>
              <p style={{ fontSize: '0.875rem', color: '#6b7280', margin: 0 }}>
                Holds S&P 500 during bullish regimes and moves to cash during neutral/bearish periods. 
                Costs include trading fees. Results are for analysis only, not investment advice.
              </p>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer style={{ backgroundColor: '#ffffff', borderTop: '1px solid #e5e7eb', padding: '24px', marginTop: '48px', textAlign: 'center' }}>
        <p style={{ margin: '0', fontSize: '0.875rem', color: '#6b7280' }}>
          All rights reserved, Saad Karim 2026, for research purposes only.
        </p>
      </footer>
    </div>
  );
};

export default App;
