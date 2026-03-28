"""Tests for simulation engine."""
import pytest
import numpy as np
import pandas as pd
from app.services.simulator import SimulationEngine


class TestSimulationEngine:
    """Tests for HMM simulation."""
    
    @pytest.fixture
    def sample_price_series(self):
        """Generate sample price series with sufficient history."""
        np.random.seed(42)
        days = 1000  # 4+ years of trading days
        returns = np.random.randn(days) * 0.01
        prices = 100 * np.exp(np.cumsum(returns))
        dates = pd.date_range(end=pd.Timestamp.now(), periods=days, freq='D')
        return pd.Series(prices, index=dates)
    
    def test_engine_initialization(self):
        """Test engine initialization."""
        engine = SimulationEngine(
            n_states=3,
            risk_free_rate=0.04,
            trading_cost_bps=2.0,
            initial_capital=10000.0
        )
        
        assert engine.n_states == 3
        assert engine.risk_free_rate == 0.04
        assert engine.initial_capital == 10000.0
    
    def test_train_test_split(self, sample_price_series):
        """Test train/test split."""
        engine = SimulationEngine()
        train, test = engine._train_test_split(sample_price_series, test_days=252)
        
        assert len(train) + len(test) == len(sample_price_series)
        assert len(test) <= 252 + 1  # Account for index alignment
        assert len(train) > 252  # Sufficient training data
    
    def test_run_backtest(self, sample_price_series):
        """Test complete backtest run."""
        engine = SimulationEngine(n_states=3, random_state=42)
        results = engine.run_backtest(sample_price_series, test_size_days=252)
        
        # Check result structure
        assert 'success' in results
        assert results['success']
        assert 'simulation_id' in results
        assert 'equity_curve' in results
        assert 'total_return' in results
        assert 'sharpe_ratio' in results
        
        # Check values
        assert len(results['equity_curve']) > 0
        assert isinstance(results['total_return'], (int, float))
        assert isinstance(results['sharpe_ratio'], (int, float))
        assert results['final_capital'] > 0
    
    def test_deterministic_seed(self, sample_price_series):
        """Test that same seed produces same results (determinism)."""
        engine1 = SimulationEngine(n_states=3, random_state=42)
        results1 = engine1.run_backtest(sample_price_series, test_size_days=252)
        
        engine2 = SimulationEngine(n_states=3, random_state=42)
        results2 = engine2.run_backtest(sample_price_series, test_size_days=252)
        
        # Check that results are identical
        np.testing.assert_array_almost_equal(
            results1['equity_curve'],
            results2['equity_curve']
        )
        assert results1['total_return'] == results2['total_return']
        assert results1['sharpe_ratio'] == results2['sharpe_ratio']
    
    def test_insufficient_data_error(self):
        """Test error handling for insufficient data."""
        engine = SimulationEngine()
        
        # Create price series with insufficient data
        short_series = pd.Series(np.linspace(100, 110, 100))
        
        with pytest.raises(ValueError):
            engine.run_backtest(short_series, test_size_days=252)
