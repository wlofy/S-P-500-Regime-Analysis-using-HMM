"""FRED API client for fetching historical S&P 500 data."""
import os
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
import requests
import pandas as pd
from app.config import settings


class FREDClient:
    """Client for fetching S&P 500 data from Federal Reserve Economic Data (FRED)."""
    
    def __init__(self):
        """Initialize FRED client with API key from settings."""
        self.api_key = settings.fred_api_key
        self.base_url = settings.fred_base_url
        self.series_id = settings.fred_sp500_series
        self.cache_dir = Path(settings.cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        if not self.api_key:
            raise ValueError("FRED_API_KEY not set in environment. Please set it in .env file.")
    
    def _get_cache_path(self) -> Path:
        """Get cache file path for S&P 500 data."""
        return self.cache_dir / "sp500_historical.json"
    
    def _cache_exists_and_recent(self, max_age_hours: int = 24) -> bool:
        """Check if cache exists and is recent."""
        cache_file = self._get_cache_path()
        if not cache_file.exists():
            return False
        
        file_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
        return file_age < timedelta(hours=max_age_hours)
    
    def _load_from_cache(self) -> Optional[pd.DataFrame]:
        """Load S&P 500 data from cache."""
        try:
            cache_file = self._get_cache_path()
            if cache_file.exists():
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                df = pd.DataFrame(data)
                df['date'] = pd.to_datetime(df['date'])
                return df.sort_values('date').reset_index(drop=True)
        except Exception as e:
            print(f"Cache load failed: {e}")
        return None
    
    def _save_to_cache(self, df: pd.DataFrame) -> None:
        """Save S&P 500 data to cache."""
        try:
            cache_file = self._get_cache_path()
            data = df.copy()
            data['date'] = data['date'].astype(str)
            with open(cache_file, 'w') as f:
                json.dump(data.to_dict('records'), f)
        except Exception as e:
            print(f"Cache save failed: {e}")
    
    def _fetch_from_fred(self, years: int = 5) -> pd.DataFrame:
        """Fetch S&P 500 data from FRED API."""
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=years * 365)
        
        params = {
            'api_key': self.api_key,
            'series_id': self.series_id,
            'observation_start': start_date.strftime('%Y-%m-%d'),
            'observation_end': end_date.strftime('%Y-%m-%d'),
            'file_type': 'json',
            'sort_order': 'asc'
        }
        
        try:
            response = requests.get(
                f"{self.base_url}/series/observations",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            
            if 'observations' not in data:
                raise ValueError("Invalid FRED API response: no observations found")
            
            # Parse observations
            records = []
            for obs in data['observations']:
                if obs['value'] != '.':  # Skip missing values
                    records.append({
                        'date': obs['date'],
                        'close': float(obs['value'])
                    })
            
            df = pd.DataFrame(records)
            df['date'] = pd.to_datetime(df['date'])
            
            return df.sort_values('date').reset_index(drop=True)
            
        except Exception as e:
            raise RuntimeError(f"Failed to fetch data from FRED: {e}")
    
    def get_historical_data(self, years: int = 5, use_cache: bool = True) -> pd.DataFrame:
        """
        Get historical S&P 500 data.
        
        Args:
            years: Number of years of historical data to fetch
            use_cache: Whether to use cached data if available
            
        Returns:
            DataFrame with columns: date, close
        """
        # Try cache first
        if use_cache and self._cache_exists_and_recent():
            df = self._load_from_cache()
            if df is not None and len(df) > 252:  # At least 1 year of trading days
                return df
        
        # Fetch from API
        df = self._fetch_from_fred(years=years)
        
        # Save to cache
        self._save_to_cache(df)
        
        return df
    
    def validate_data(self, df: pd.DataFrame) -> tuple[bool, str]:
        """
        Validate data quality.
        
        Returns:
            (is_valid, message)
        """
        if df.empty:
            return False, "Empty dataframe"
        
        if 'date' not in df.columns or 'close' not in df.columns:
            return False, "Missing required columns: date, close"
        
        if len(df) < 252:
            return False, f"Insufficient data: {len(df)} rows, minimum 252 required"
        
        # Check for duplicates
        if df['date'].duplicated().any():
            return False, "Duplicate dates found in data"
        
        # Check if sorted
        if not df['date'].is_monotonic_increasing:
            return False, "Data is not sorted chronologically"
        
        # Check for nulls
        if df.isnull().any().any():
            return False, "Data contains null values"
        
        # Check for negative or zero prices
        if (df['close'] <= 0).any():
            return False, "Data contains non-positive prices"
        
        return True, "Data validation passed"
