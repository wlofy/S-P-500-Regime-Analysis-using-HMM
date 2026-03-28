"""Hidden Markov Model for regime detection."""
import numpy as np
from hmmlearn import hmm
from typing import Tuple, Dict


class HMMEngine:
    """HMM engine for market regime detection."""
    
    def __init__(self, n_states: int = 3, random_state: int = 42, n_iter: int = 1000):
        """
        Initialize HMM engine.
        
        Args:
            n_states: Number of hidden states (regimes)
            random_state: Random seed for reproducibility
            n_iter: Maximum iterations for EM algorithm
        """
        self.n_states = n_states
        self.random_state = random_state
        self.n_iter = n_iter
        self.model = None
        self.converged = False
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, covariance_type: str = "diag") -> Dict[str, any]:
        """
        Fit Gaussian HMM to data.
        
        Args:
            X: Feature matrix (n_samples, n_features)
            covariance_type: Type of covariance matrix ("diag" or "full")
            
        Returns:
            Dictionary with fit metrics
        """
        if X.shape[0] < self.n_states:
            raise ValueError(f"Need at least {self.n_states} samples, got {X.shape[0]}")
        
        # Create and fit model
        self.model = hmm.GaussianHMM(
            n_components=self.n_states,
            covariance_type=covariance_type,
            n_iter=self.n_iter,
            random_state=self.random_state,
            verbose=0
        )
        
        self.model.fit(X)
        self.converged = self.model.monitor_.converged
        self.is_fitted = True
        
        return {
            'converged': self.converged,
            'iterations': self.model.monitor_.iter,
            'loglikelihood': self.model.score(X),
            'n_states': self.n_states,
            'n_features': X.shape[1],
            'n_samples': X.shape[0]
        }
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predict hidden states (regimes).
        
        Args:
            X: Feature matrix (n_samples, n_features)
            
        Returns:
            Array of state indices (0 to n_states-1)
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")
        
        return self.model.predict(X)
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """
        Predict state probabilities.
        
        Args:
            X: Feature matrix (n_samples, n_features)
            
        Returns:
            Array of shape (n_samples, n_states) with probabilities
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")
        
        return self.model.predict_proba(X)
    
    def get_max_probability(self, proba: np.ndarray) -> np.ndarray:
        """
        Get maximum probability for each sample.
        
        Args:
            proba: State probability matrix (n_samples, n_states)
            
        Returns:
            Array of maximum probabilities
        """
        return proba.max(axis=1)
    
    def get_transition_matrix(self) -> np.ndarray:
        """
        Get transition matrix.
        
        Returns:
            Transition probability matrix (n_states, n_states)
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")
        
        return self.model.transmat_
    
    def get_means(self) -> np.ndarray:
        """
        Get mean vectors for each state.
        
        Returns:
            Array of shape (n_states, n_features) with state means
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")
        
        return self.model.means_
    
    def get_state_characteristics(self) -> Dict[int, Dict]:
        """
        Get characterization of each state based on mean features.
        
        Returns:
            Dictionary mapping state index to characteristics
        """
        if not self.is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")
        
        means = self.get_means()
        characteristics = {}
        
        for i in range(self.n_states):
            # Assuming features are [returns, volatility]
            characteristics[i] = {
                'mean_returns': means[i, 0] if means.shape[1] > 0 else 0,
                'mean_volatility': means[i, 1] if means.shape[1] > 1 else 0,
            }
        
        return characteristics
