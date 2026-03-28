"""Simulation engine for HMM-based strategy backtesting."""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from uuid import uuid4
from typing import Dict, Tuple, Optional
from app.services.features import FeatureEngine
from app.services.hmm_engine import HMMEngine
from app.config import settings


class SimulationEngine:
    """Engine for running HMM simulations on historical data."""
    
    # Regime definitions based on state characteristics
    REGIME_NAMES = {
        0: "Bullish",
        1: "Neutral",
        2: "Bearish"
    }
    
    def __init__(
        self,
        n_states: int = 3,
        risk_free_rate: float = 0.04,
        trading_cost_bps: float = 2.0,
        initial_capital: float = 10000.0,
        random_state: int = 42
    ):
        """
        Initialize simulation engine.
        
        Args:
            n_states: Number of HMM states
            risk_free_rate: Annual risk-free rate for Sharpe calculation
            trading_cost_bps: Trading costs in basis points
            initial_capital: Starting portfolio value
            random_state: Random seed for reproducibility
        """
        self.n_states = n_states
        self.risk_free_rate = risk_free_rate
        self.trading_cost_bps = trading_cost_bps
        self.initial_capital = initial_capital
        self.random_state = random_state
    
    def _train_test_split(
        self,
        prices: pd.Series,
        test_days: int = 252
    ) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
        """
        Split data into training and test sets.
        
        Args:
            prices: Full price series
            test_days: Number of days for test set (roughly 1 year)
            
        Returns:
            (train_prices, test_prices, train_features, test_features)
        """
        split_idx = len(prices) - test_days
        
        train_prices = prices.iloc[:split_idx]
        test_prices = prices.iloc[split_idx:]
        
        return train_prices, test_prices
    
    def _apply_trading_costs(
        self,
        returns: np.ndarray,
        positions: np.ndarray,
        cost_bps: float
    ) -> np.ndarray:
        """
        Apply trading costs to returns based on position changes.
        
        Args:
            returns: Daily returns
            positions: Position vector (1 or 0)
            cost_bps: Cost in basis points
            
        Returns:
            Adjusted returns
        """
        adjusted_returns = returns.copy()
        position_changes = np.diff(positions, prepend=0)
        costs = np.abs(position_changes) * (cost_bps / 10000)
        adjusted_returns[1:] -= costs[1:]  # Skip first day
        
        return adjusted_returns
    
    def _compute_positions_from_regimes(
        self,
        regimes: np.ndarray,
        bullish_state: Optional[int] = None
    ) -> np.ndarray:
        """
        Compute trading positions based on regime inference.
        Strategy: Long/Cash - hold in bullish regime, cash in defensive regimes.
        
        Args:
            regimes: Regime indices from HMM
            bullish_state: State index considered bullish (auto-detected if None)
            
        Returns:
            Position array (1 = long, 0 = cash)
        """
        if bullish_state is None:
            # Auto-detect bullish state: highest mean returns (state 0 by convention after sorting)
            bullish_state = 0
        
        positions = (regimes == bullish_state).astype(int)
        return positions
    
    def run_backtest(
        self,
        prices: pd.Series,
        test_size_days: int = 252
    ) -> Dict:
        """
        Run complete HMM backtest simulation.
        
        Args:
            prices: Historical S&P 500 prices (pd.Series with datetime index)
            test_size_days: Days in test set (default: 252 = ~1 year)
            
        Returns:
            Dictionary with simulation results
        """
        # Validate data
        if len(prices) < 252 + test_size_days:
            raise ValueError(
                f"Insufficient data: need {252 + test_size_days} days, "
                f"got {len(prices)}"
            )
        
        # Split into train/test
        train_prices, test_prices = self._train_test_split(prices, test_size_days)
        
        # Prepare features
        train_X, train_features = FeatureEngine.prepare_features_for_hmm(train_prices)
        test_X, test_features = FeatureEngine.prepare_features_for_hmm(test_prices)
        
        # Standardize features
        train_X_scaled, means, stds = FeatureEngine.standardize_features(train_X)
        test_X_scaled = (test_X - means) / stds
        
        # Train HMM
        hmm_engine = HMMEngine(
            n_states=self.n_states,
            random_state=self.random_state
        )
        fit_metrics = hmm_engine.fit(train_X_scaled)
        
        # Infer regimes on test set
        test_regimes = hmm_engine.predict(test_X_scaled)
        test_proba = hmm_engine.predict_proba(test_X_scaled)
        test_confidence = hmm_engine.get_max_probability(test_proba)
        
        # Compute positions (Long/Cash strategy)
        test_positions = self._compute_positions_from_regimes(test_regimes)
        
        # Align price returns to feature dates so arrays remain the same length.
        test_returns_series = FeatureEngine.compute_daily_returns_series(test_prices)
        test_returns_aligned = test_returns_series.reindex(test_features.index)
        test_returns = test_returns_aligned.values
        
        # Apply trading costs
        adjusted_returns = self._apply_trading_costs(
            test_returns,
            test_positions,
            self.trading_cost_bps
        )
        
        # Strategy returns are position-weighted adjusted returns.
        adjusted_returns_strategy = adjusted_returns * test_positions
        
        # Compute equity curve
        strategy_rets = np.concatenate([[0], adjusted_returns_strategy])
        cumulative_rets = np.cumprod(1 + strategy_rets)
        equity_curve = self.initial_capital * cumulative_rets
        
        # Buy-and-hold benchmark
        bnh_rets = np.concatenate([[0], test_returns])
        bnh_cumulative = np.cumprod(1 + bnh_rets)
        bnh_equity = self.initial_capital * bnh_cumulative
        
        # Dates/prices aligned to feature rows used for inference.
        test_dates = pd.DatetimeIndex(test_features.index)
        test_prices_aligned = test_prices.reindex(test_dates).values
        
        # Metrics computation
        total_return = (equity_curve[-1] - self.initial_capital) / self.initial_capital
        annualized_return = (1 + total_return) ** (252 / len(strategy_rets)) - 1
        annualized_vol = np.std(strategy_rets[1:]) * np.sqrt(252) if len(strategy_rets) > 1 else 0
        
        # Sharpe ratio
        risk_free_daily = (self.risk_free_rate / 252)
        excess_returns = strategy_rets[1:] - risk_free_daily
        sharpe = (np.mean(excess_returns) / np.std(excess_returns)) * np.sqrt(252) if np.std(excess_returns) > 0 else 0
        
        # Max drawdown
        running_max = np.maximum.accumulate(equity_curve)
        drawdown = (equity_curve - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Win rate
        win_rate = np.sum(strategy_rets[1:] > 0) / len(strategy_rets[1:]) if len(strategy_rets) > 1 else 0
        
        return {
            'simulation_id': str(uuid4()),
            'success': True,
            'test_dates': test_dates,
            'test_prices': test_prices_aligned,
            'test_regimes': test_regimes,
            'test_confidence': test_confidence,
            'equity_curve': equity_curve,
            'equity_dates': test_dates,
            'drawdown_series': drawdown,
            'daily_returns': strategy_rets,
            'total_return': total_return,
            'annualized_return': annualized_return,
            'annualized_volatility': annualized_vol,
            'sharpe_ratio': sharpe,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'final_capital': equity_curve[-1],
            'training_days': len(train_prices),
            'test_days': len(test_prices),
            'hmm_metrics': fit_metrics,
            'benchmark_equity': bnh_equity,
            'benchmark_total_return': (bnh_equity[-1] - self.initial_capital) / self.initial_capital,
        }
