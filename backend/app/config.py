"""Application configuration and settings."""
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings from environment variables."""
    
    # API Configuration
    app_name: str = "HMM S&P 500 Analysis"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # FRED API Configuration
    fred_api_key: str = ""  # Must be set via .env
    fred_base_url: str = "https://api.stlouisfed.org/fred"
    fred_sp500_series: str = "SP500"  # S&P 500 Index
    
    # HMM Model Configuration
    hmm_n_states: int = 3  # Number of market regimes
    hmm_n_iter: int = 1000  # EM iteration limit
    hmm_random_state: int = 42  # Deterministic seed
    hmm_min_history_days: int = 252  # Minimum training window (1 year)
    
    # Simulation Configuration
    initial_capital: float = 10000.0
    risk_free_rate: float = 0.04  # Annual risk-free rate
    trading_cost_bps: float = 2.0  # Transaction costs in basis points
    
    # Data Configuration
    cache_dir: str = "./data/cache"
    lookback_years: int = 5  # Years of historical data to fetch
    
    # Server Configuration
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    cors_origins: list = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]
    
    class Config:
        # Load env from repository root first, then backend/.env if present.
        env_file = [
            str(Path(__file__).resolve().parents[2] / ".env"),
            str(Path(__file__).resolve().parents[1] / ".env"),
        ]
        case_sensitive = False


settings = Settings()
