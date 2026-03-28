"""API request and response schemas."""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import date


class SimulationParams(BaseModel):
    """Parameters for HMM simulation run."""
    n_states: int = Field(default=3, ge=2, le=5, description="Number of market regimes")
    risk_free_rate: float = Field(default=0.04, ge=0.0, le=0.1, description="Annual risk-free rate")
    trading_cost_bps: float = Field(default=2.0, ge=0.0, le=10.0, description="Transaction costs in basis points")


class PriceData(BaseModel):
    """Historical price data point."""
    date: date
    close: float = Field(description="Closing price")
    
    
class HMMResult(BaseModel):
    """HMM inference result for a date."""
    date: date
    regime: int = Field(description="Inferred regime (0=bullish, 1=neutral, 2=bearish)")
    probability: float = Field(description="Confidence in chosen regime")
    
    
class MetricPoint(BaseModel):
    """Time-series metric point."""
    date: date
    cumulative_return: float = Field(description="Cumulative return from start")
    daily_return: Optional[float] = Field(description="Daily strategy return")
    equity_value: float = Field(description="Portfolio equity at this date")
    drawdown: float = Field(description="Current drawdown from high water mark")
    rolling_volatility: Optional[float] = Field(description="Rolling 30-day annualized volatility")
    

class SimulationOutput(BaseModel):
    """Complete simulation output."""
    simulation_id: str = Field(description="Unique simulation identifier")
    start_date: date = Field(description="Backtest start date")
    end_date: date = Field(description="Backtest end date")
    
    # Prices and regimes
    price_timeline: List[PriceData] = Field(description="Historical S&P 500 prices")
    regime_timeline: List[HMMResult] = Field(description="Inferred regimes over time")
    
    # Metrics timeline
    metrics: List[MetricPoint] = Field(description="Daily metrics over backtest period")
    
    # Summary statistics
    total_return: float = Field(description="Total cumulative return")
    annualized_return: float = Field(description="Annualized return (%)")
    annualized_volatility: float = Field(description="Annualized volatility (%)")
    sharpe_ratio: float = Field(description="Sharpe ratio (risk-free rate adjusted)")
    max_drawdown: float = Field(description="Maximum drawdown (%)")
    win_rate: float = Field(description="Percentage of positive days")
    initial_capital: float = Field(description="Starting portfolio value")
    final_capital: float = Field(description="Ending portfolio value")
    
    # Model info
    n_states: int = Field(description="Number of regimes used")
    training_days: int = Field(description="Days used to train HMM model")
    params: SimulationParams = Field(description="Parameters used in simulation")


class SimulationRequest(BaseModel):
    """Request body for running a simulation."""
    params: Optional[SimulationParams] = None
    

class ErrorResponse(BaseModel):
    """Error response structure."""
    error: str = Field(description="Error message")
    detail: Optional[str] = Field(description="Additional details")
