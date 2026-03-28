"""Unit tests for features and metrics."""
import pytest
import numpy as np
import pandas as pd
from app.services.features import FeatureEngine
from app.services.metrics import MetricsEngine


class TestFeatureEngine:
    """Tests for feature engineering."""
    
    @pytest.fixture
    def sample_prices(self):
        """Generate sample price series."""
        np.random.seed(42)
        prices = 100 * np.exp(np.cumsum(np.random.randn(252) * 0.01))
        return pd.Series(prices)
    
    def test_compute_log_returns(self, sample_prices):
        """Test log returns computation."""
        returns = FeatureEngine.compute_log_returns(sample_prices)
        
        assert len(returns) == len(sample_prices) - 1
        assert np.isfinite(returns).all()
        assert isinstance(returns, pd.Series)
    
    def test_rolling_volatility(self, sample_prices):
        """Test rolling volatility."""
        returns = FeatureEngine.compute_log_returns(sample_prices)
        vol = FeatureEngine.compute_rolling_volatility(returns, window=30)
        
        # Check length
        assert len(vol) == len(returns)
        
        # Check values
        assert (vol >= 0).all()
        assert np.isfinite(vol).all()
    
    def test_prepare_features_for_hmm(self, sample_prices):
        """Test HMM feature preparation."""
        X, feature_df = FeatureEngine.prepare_features_for_hmm(sample_prices)
        
        assert X.shape[1] == 2  # [returns, volatility]
        assert len(feature_df) == X.shape[0]
        assert np.isfinite(X).all()
    
    def test_standardize_features(self, sample_prices):
        """Test feature standardization."""
        X, _ = FeatureEngine.prepare_features_for_hmm(sample_prices)
        X_scaled, means, stds = FeatureEngine.standardize_features(X)
        
        # Check shape
        assert X_scaled.shape == X.shape
        
        # Check standardization
        assert np.allclose(X_scaled.mean(axis=0), 0, atol=1e-10)
        assert np.allclose(X_scaled.std(axis=0), 1, atol=1e-10)


class TestMetricsEngine:
    """Tests for metrics calculation."""
    
    @pytest.fixture
    def sample_equity_curve(self):
        """Generate sample equity curve."""
        initial = 10000
        returns = np.random.randn(252) * 0.01
        curve = initial * np.cumprod(1 + returns)
        return np.concatenate([[initial], curve])
    
    def test_rolling_volatility_metrics(self, sample_equity_curve):
        """Test rolling volatility computation."""
        returns = np.diff(sample_equity_curve) / sample_equity_curve[:-1]
        vol = MetricsEngine.compute_rolling_volatility(returns)
        
        assert len(vol) == len(returns)
        assert (vol >= 0).all()
    
    def test_compute_rolling_return(self):
        """Test rolling return."""
        returns = np.array([0.01, -0.005, 0.02, 0.01, -0.01] * 50)
        rolling = MetricsEngine.compute_rolling_return(returns, window=30)
        
        assert len(rolling) == len(returns)
    
    def test_compute_summary_stats(self, sample_equity_curve):
        """Test summary statistics."""
        returns = np.diff(sample_equity_curve) / sample_equity_curve[:-1]
        
        stats = MetricsEngine.compute_summary_stats(sample_equity_curve, returns)
        
        # Check required fields
        assert 'total_return' in stats
        assert 'annualized_return' in stats
        assert 'annualized_volatility' in stats
        assert 'sharpe_ratio' in stats
        assert 'max_drawdown' in stats
        assert 'win_rate' in stats
        
        # Check value ranges
        assert isinstance(stats['total_return'], float)
        assert isinstance(stats['sharpe_ratio'], float)
        assert -1 <= stats['max_drawdown'] <= 0
        assert 0 <= stats['win_rate'] <= 1
