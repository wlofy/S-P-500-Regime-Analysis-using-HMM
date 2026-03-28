"""Metrics computation for performance analysis."""
import numpy as np
import pandas as pd
from typing import List, Dict


class MetricsEngine:
    """Engine for computing performance metrics over time."""
    
    @staticmethod
    def compute_rolling_return(
        returns: np.ndarray,
        window: int = 30
    ) -> np.ndarray:
        """
        Compute rolling return.
        
        Args:
            returns: Daily returns
            window: Rolling window in days
            
        Returns:
            Rolling returns
        """
        rolling_ret = pd.Series(returns).rolling(window).apply(
            lambda x: np.prod(1 + x) - 1,
            raw=False
        ).values
        return np.concatenate([np.full(window - 1, np.nan), rolling_ret])
    
    @staticmethod
    def compute_rolling_volatility(
        returns: np.ndarray,
        window: int = 30,
        annualization: float = 252.0
    ) -> np.ndarray:
        """
        Compute rolling volatility.
        
        Args:
            returns: Daily returns
            window: Rolling window
            annualization: Annualization factor
            
        Returns:
            Rolling annualized volatility
        """
        rolling_vol = pd.Series(returns).rolling(window).std().values * np.sqrt(annualization)
        return rolling_vol
    
    @staticmethod
    def compute_metrics_timeline(
        equity_curve: np.ndarray,
        returns: np.ndarray,
        dates: pd.DatetimeIndex,
        risk_free_rate: float = 0.04,
        rolling_window: int = 30
    ) -> List[Dict]:
        """
        Compute time-series metrics for each date.
        
        Args:
            equity_curve: Portfolio value over time
            returns: Daily returns
            dates: Corresponding dates
            risk_free_rate: Annual risk-free rate
            rolling_window: Window for rolling metrics
            
        Returns:
            List of metric dictionaries
        """
        metrics_list = []
        
        # Prepare series
        cumulative_returns = (equity_curve / equity_curve[0]) - 1
        drawdown_series = pd.Series(equity_curve)
        running_max = drawdown_series.cummax()
        drawdown = (equity_curve - running_max) / running_max
        
        # Rolling metrics
        rolling_vol = MetricsEngine.compute_rolling_volatility(
            returns[1:],  # Skip first 0
            window=rolling_window
        )
        
        # Sharpe rolling
        risk_free_daily = risk_free_rate / 252
        rolling_sharpe = []
        for i in range(len(returns)):
            if i >= rolling_window:
                window_returns = returns[i-rolling_window+1:i+1]
                excess = window_returns - risk_free_daily
                if np.std(excess) > 0:
                    sharpe = (np.mean(excess) / np.std(excess)) * np.sqrt(252)
                else:
                    sharpe = 0
                rolling_sharpe.append(sharpe)
            else:
                rolling_sharpe.append(np.nan)
        
        # Build metrics timeline
        for i, date in enumerate(dates):
            if i < len(equity_curve):
                metric = {
                    'date': date.strftime('%Y-%m-%d'),
                    'cumulative_return': float(cumulative_returns[i+1]) if i+1 < len(cumulative_returns) else float(cumulative_returns[-1]),
                    'daily_return': float(returns[i+1]) if i+1 < len(returns) else 0.0,
                    'equity_value': float(equity_curve[i+1]) if i+1 < len(equity_curve) else float(equity_curve[-1]),
                    'drawdown': float(drawdown[i+1]) if i+1 < len(drawdown) else float(drawdown[-1]),
                    'rolling_volatility': float(rolling_vol[i]) if not np.isnan(rolling_vol[i]) else None,
                }
                metrics_list.append(metric)
        
        return metrics_list
    
    @staticmethod
    def compute_summary_stats(
        equity_curve: np.ndarray,
        returns: np.ndarray,
        risk_free_rate: float = 0.04
    ) -> Dict:
        """
        Compute summary statistics.
        
        Args:
            equity_curve: Portfolio values over time
            returns: Daily returns
            risk_free_rate: Annual risk-free rate
            
        Returns:
            Dictionary of summary statistics
        """
        total_return = (equity_curve[-1] - equity_curve[0]) / equity_curve[0]
        n_trading_days = len(returns) - 1
        annualized_return = (1 + total_return) ** (252 / n_trading_days) - 1
        
        # Volatility
        annualized_vol = np.std(returns[1:]) * np.sqrt(252)
        
        # Sharpe
        risk_free_daily = risk_free_rate / 252
        excess_returns = returns[1:] - risk_free_daily
        sharpe = (np.mean(excess_returns) / np.std(excess_returns)) * np.sqrt(252) if np.std(excess_returns) > 0 else 0
        
        # Max drawdown
        running_max = np.maximum.accumulate(equity_curve)
        drawdown = (equity_curve - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Win rate
        win_rate = np.sum(returns[1:] > 0) / len(returns[1:])
        
        return {
            'total_return': float(total_return),
            'annualized_return': float(annualized_return),
            'annualized_volatility': float(annualized_vol),
            'sharpe_ratio': float(sharpe),
            'max_drawdown': float(max_drawdown),
            'win_rate': float(win_rate),
        }
