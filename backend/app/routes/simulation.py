"""Simulation routes."""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from datetime import datetime
import pandas as pd
from app.models.schemas import SimulationRequest, SimulationOutput, SimulationParams, PriceData, HMMResult, MetricPoint
from app.services.fred_client import FREDClient
from app.services.simulator import SimulationEngine
from app.services.metrics import MetricsEngine
from app.config import settings


router = APIRouter(prefix="/api/v1", tags=["simulation"])


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "HMM S&P 500 Analysis",
        "version": settings.app_version,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.post("/simulate")
async def run_simulation(request: SimulationRequest):
    """
    Run HMM backtest simulation.
    
    Returns:
        SimulationOutput with results
    """
    try:
        # Get parameters or use defaults
        params = request.params or SimulationParams()
        
        # Fetch data from FRED
        fred_client = FREDClient()
        prices_df = fred_client.get_historical_data(years=settings.lookback_years)
        
        # Validate data
        is_valid, message = fred_client.validate_data(prices_df)
        if not is_valid:
            raise HTTPException(status_code=400, detail=f"Data validation failed: {message}")
        
        # Convert to series with date index
        prices_df.set_index('date', inplace=True)
        prices_series = prices_df['close']
        
        # Run simulation
        sim_engine = SimulationEngine(
            n_states=params.n_states,
            risk_free_rate=params.risk_free_rate,
            trading_cost_bps=params.trading_cost_bps,
            initial_capital=settings.initial_capital,
            random_state=settings.hmm_random_state
        )
        
        sim_results = sim_engine.run_backtest(prices_series)
        
        if not sim_results.get('success'):
            raise HTTPException(status_code=500, detail="Simulation failed")
        
        # Build response objects
        price_timeline = [
            PriceData(date=date.date(), close=float(price))
            for date, price in zip(sim_results['test_dates'], sim_results['test_prices'])
        ]
        
        regime_timeline = [
            HMMResult(
                date=date.date(),
                regime=int(regime),
                probability=float(conf)
            )
            for date, regime, conf in zip(
                sim_results['test_dates'],
                sim_results['test_regimes'],
                sim_results['test_confidence']
            )
        ]
        
        # Compute metrics timeline
        metrics_list = MetricsEngine.compute_metrics_timeline(
            sim_results['equity_curve'],
            sim_results['daily_returns'],
            sim_results['test_dates'],
            risk_free_rate=params.risk_free_rate
        )
        
        metrics_timeline = [
            MetricPoint(
                date=pd.to_datetime(m['date']).date(),
                cumulative_return=m['cumulative_return'],
                daily_return=m['daily_return'],
                equity_value=m['equity_value'],
                drawdown=m['drawdown'],
                rolling_volatility=m['rolling_volatility']
            )
            for m in metrics_list
        ]
        
        # Build response
        response = SimulationOutput(
            simulation_id=sim_results['simulation_id'],
            start_date=sim_results['test_dates'][0].date(),
            end_date=sim_results['test_dates'][-1].date(),
            price_timeline=price_timeline,
            regime_timeline=regime_timeline,
            metrics=metrics_timeline,
            total_return=sim_results['total_return'],
            annualized_return=sim_results['annualized_return'] * 100,
            annualized_volatility=sim_results['annualized_volatility'] * 100,
            sharpe_ratio=sim_results['sharpe_ratio'],
            max_drawdown=sim_results['max_drawdown'] * 100,
            win_rate=sim_results['win_rate'],
            initial_capital=settings.initial_capital,
            final_capital=sim_results['final_capital'],
            n_states=params.n_states,
            training_days=sim_results['training_days'],
            params=params
        )
        
        return response
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=f"Service error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Unexpected error: {str(e)}")


@router.get("/simulate/preview")
async def get_data_preview():
    """
    Get a preview of available data from FRED.
    
    Returns:
        Preview of recent prices and data range
    """
    try:
        fred_client = FREDClient()
        prices_df = fred_client.get_historical_data(years=1)
        
        return {
            "total_records": len(prices_df),
            "date_range": {
                "start": prices_df['date'].min().isoformat(),
                "end": prices_df['date'].max().isoformat()
            },
            "recent_prices": [
                {
                    "date": row['date'].isoformat(),
                    "close": float(row['close'])
                }
                for _, row in prices_df.tail(10).iterrows()
            ],
            "latest_close": float(prices_df['close'].iloc[-1])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching preview: {str(e)}")
