"""Feature engineering for market data."""
import numpy as np
import pandas as pd
from typing import Tuple


class FeatureEngine:
    """Feature engineering for HMM analysis."""
    
    @staticmethod
    def compute_log_returns(prices: pd.Series) -> pd.Series:
        """
        Compute log returns from price series.
        
        Args:
            prices: Series of prices
            
        Returns:
            Series of log returns
        """
        return np.log(prices / prices.shift(1)).dropna()
    
    @staticmethod
    def compute_rolling_volatility(
        returns: pd.Series,
        window: int = 30,
        annualization_factor: float = 252.0
    ) -> pd.Series:
        """
        Compute rolling volatility.
        
        Args:
            returns: Series of log returns
            window: Rolling window in days
            annualization_factor: Trading days per year
            
        Returns:
            Series of rolling annualized volatility
        """
        daily_vol = returns.rolling(window=window).std()
        return daily_vol * np.sqrt(annualization_factor)
    
    @staticmethod
    def prepare_features_for_hmm(
        prices: pd.Series,
        returns_window: int = 1,
        volatility_window: int = 30
    ) -> Tuple[np.ndarray, pd.DataFrame]:
        """
        Prepare feature matrix for HMM model.
        
        Args:
            prices: Series of prices
            returns_window: Lookback window for returns averaging (default 1 = daily returns)
            volatility_window: Rolling window for volatility computation
            
        Returns:
            (feature_matrix, feature_df) where feature_matrix is (n, 2) array of [returns, volatility]
        """
        returns = FeatureEngine.compute_log_returns(prices)
        volatility = FeatureEngine.compute_rolling_volatility(returns, window=volatility_window)
        
        # Create feature DataFrame aligned after dropping NaNs
        feature_df = pd.DataFrame({
            'returns': returns,
            'volatility': volatility
        }).dropna()
        
        # Create feature matrix: [returns, volatility]
        feature_matrix = feature_df[['returns', 'volatility']].values
        
        return feature_matrix, feature_df
    
    @staticmethod
    def compute_daily_returns_series(prices: pd.Series) -> pd.Series:
        """
        Compute daily percent returns for performance tracking.
        
        Args:
            prices: Series of prices with matching index
            
        Returns:
            Series of daily percent returns
        """
        return (prices / prices.shift(1) - 1).dropna()
    
    @staticmethod
    def standardize_features(X: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Standardize feature matrix (zero mean, unit variance).
        
        Args:
            X: Feature matrix (n, d)
            
        Returns:
            (X_scaled, means, stds) for inverse transformation
        """
        means = X.mean(axis=0)
        stds = X.std(axis=0)
        
        # Avoid division by zero
        stds = np.where(stds == 0, 1, stds)
        
        X_scaled = (X - means) / stds
        return X_scaled, means, stds
