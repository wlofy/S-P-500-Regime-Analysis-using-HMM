# Architecture Overview

## High-Level Flow

```
1. User Interface (React Dashboard)
   ↓
2. API Client (Axios)
   ↓
3. FastAPI Backend
   ├── Route: /simulate
   ├── Data Fetch: FRED API
   ├── Feature Engineering: Log Returns + Volatility
   ├── HMM Training: 4-year training window
   ├── Regime Inference: 1-year test window
   ├── Strategy Simulation: Long/Cash positions
   ├── Metrics Computation: Return, Volatility, Sharpe, DD, WR
   └── Response: Plotly-ready JSON
   ↓
4. React Components (Visualization)
   ├── RegimePriceChart: Price + regime overlay
   ├── EquityCurveChart: Strategy vs buy-and-hold
   ├── MetricsPanel: Summary statistics
   └── ControlsPanel: Parameter adjustment
```

## Backend Modules

### `app/main.py` - FastAPI Application
- Sets up FastAPI app with CORS middleware
- Registers routes
- Handles global exceptions

### `app/config.py` - Configuration
- Loads environment variables
- Defines application settings
- Manages defaults

### `app/models/schemas.py` - Data Contracts
- Pydantic models for request/response validation
- Type safety across API boundaries

### `app/routes/simulation.py` - API Endpoints
- `/api/v1/health` - Health check
- `/api/v1/simulate` (POST) - Run backtest
- `/api/v1/simulate/preview` (GET) - Data preview

### `app/services/fred_client.py` - Data Retrieval
- Fetches historical S&P 500 from FRED API
- Implements local caching (24-hour TTL)
- Validates data quality

### `app/services/features.py` - Feature Engineering
- Computes log returns from prices
- Calculates rolling volatility (annualized)
- Standardizes features for HMM input

### `app/services/hmm_engine.py` - HMM Model
- Trains Gaussian HMM using hmmlearn
- Predicts hidden states (regimes)
- Returns state probabilities and characteristics

### `app/services/simulator.py` - Backtest Engine
- Splits data: 4 years training, 1 year testing
- Trains HMM on training data
- Applies Long/Cash strategy on test data
- Computes equity curve and performance metrics

### `app/services/metrics.py` - Performance Metrics
- Calculates time-series metrics (rolling return, volatility, Sharpe)
- Computes summary statistics (Sharpe, max DD, win rate)

## Frontend Architecture

### State Management (Zustand)
- `useSimulationStore`: Central store for simulation state
- Manages: loading, results, parameters, UI toggles
- Async action: `runSimulation()`

### Components
1. **App.tsx** - Main container, layout orchestration
2. **ControlsPanel** - Parameter input sliders, run button
3. **RegimePriceChart** - Plotly: price line + regime scatter markers
4. **EquityCurveChart** - Plotly: strategy vs benchmark equity lines
5. **MetricsPanel** - Text/number cards for KPIs

### Styling
- `theme.css` - CSS custom properties for white/clean palette
- Responsive grid system
- No framework dependencies (vanilla CSS)

## Data Flow

### Request Flow (Frontend → Backend)
1. User sets parameters in ControlsPanel
2. Clicks "Run Simulation"
3. `useSimulationStore.runSimulation(params)` called
4. `apiClient.runSimulation(params)` makes POST to `/api/v1/simulate`
5. Backend receives request

### Backend Execution
1. **Load Data**: FRED client fetches 5+ years SP500
2. **Validate**: Check data quality (duplicates, nulls, ordering)
3. **Engineer Features**: Compute log returns + rolling volatility
4. **Train HMM**: Fit Gaussian HMM to standardized training features
5. **Infer Regimes**: Predict states on test set + probabilities
6. **Compute Positions**: Map regimes to Long/Cash positions
7. **Simulate Strategy**: Daily returns * positions, apply costs
8. **Backtest Metrics**: Cumulative return, volatility, Sharpe, DD, WR
9. **Build Response**: Serialize results to JSON with chart traces

### Response Flow (Backend → Frontend)
1. Backend returns `SimulationOutput` JSON
2. API client resolves promise
3. Zustand store updates `simulationResult`
4. React components re-render with new data
5. Plotly charts update with traces and layout
6. Metrics panel displays KPIs

## Key Design Decisions

### 1. Train/Test Split
- **Why**: Avoid look-ahead bias and overfitting
- **Implementation**: Fixed 252-day test window (1 year), rest for training minimum 252 days (1 year) required
- **Deterministic**: Same data + same seed = same partition

### 2. Regime Detection via HMM
- **Why**: Captures mean-reverting regime behavior; flexible state count
- **Implementation**: Gaussian HMM, log-returns + volatility features
- **Advantages**: Probabilistic state transitions; interpretable regimes

### 3. Long/Cash Strategy
- **Why**: Simple, implementable, avoids shorting complexity
- **Rule**: Hold S&P 500 in bullish regime, cash otherwise
- **Costs**: Trading costs (bps) applied on position changes

### 4. Feature Standardization
- **Why**: HMM expects normalized features for stable EM convergence
- **Fit on Train Only**: Prevents test-set leakage

### 5. Caching in FRED Client
- **Why**: Reduces API calls, speeds up repeated simulations
- **TTL**: 24 hours (configurable); invalidate manually if needed

### 6. Stateless API
- **Why**: Horizontal scalability, no session management overhead
- **Each Request**: Self-contained; includes all parameters

### 7. Zustand for Frontend State
- **Why**: Lightweight, no boilerplate, easy async/side-effects
- **Alternative**: Redux, Context API, Recoil (not needed for this scope)

## Testing Strategy

### Unit Tests (Backend)
- **Features**: Log returns, volatility, standardization correctness
- **Simulator**: Determinism check, train/test split, position logic
- **Metrics**: Calculation formulas, edge cases

### Integration Tests (Backend)
- **API Contracts**: Request/response schemas
- **Error Handling**: Missing API key, bad params, insufficient data
- **Endpoint Availability**: Health, preview, simulate

### Component Tests (Frontend)
- **Chart Rendering**: Data mapping, trace generation
- **UI States**: Loading, empty, error, success
- **Button Interactions**: Disable during load, enable on completion

## Performance Considerations

### Backend
1. **FRED API Rate Limits**: 120 requests/min; caching mitigates
2. **HMM Training**: ~250 days data, 3 states = <1 second
3. **Memory**: Holds ~5 years × 252 days prices = ~1260 rows = < 1 MB

### Frontend
1. **Plotly Bundle**: ~3MB gzipped; acceptable for this use case
2. **Chart Rendering**: 252 data points + axis labels responsive
3. **State Updates**: Zustand batches changes; no unnecessary re-renders

## Error Handling

### Backend
- **FRED API Down**: 503 Service Unavailable with detail
- **Missing API Key**: ValueError on init, caught as 500
- **Insufficient Data**: 400 Bad Request with message
- **HMM Convergence**: Warning logged; continues with partial fit

### Frontend
- **Network Error**: Error state in store; alert to user
- **Slow Response**: Loading spinner + "Running Simulation..." button state
- **Invalid Response**: Type guards in API client; alert on mismatch

## Security Notes

- **API Key**: Stored in `.env`, not in code or frontend
- **CORS**: Restricted to localhost (development); configure for production
- **Input Validation**: Pydantic models enforce types and ranges
- **No Authentication**: Single-user development; add JWT for multi-user

## Future Extensibility

### Adding a New Route
1. Define schema in `schemas.py`
2. Create handler in `routes/new_route.py`
3. Include router in `main.py`
4. Add tests

### Adding a New Strategy
1. Create method in `SimulationEngine` (e.g., `_compute_positions_vol_targeting()`)
2. Add parameter to `SimulationParams`
3. Add controlling endpoint or parameter switch
4. Test determinism under fixed seed

### Adding a New Data Source
1. Create client class in `services/` (e.g., `alpha_vantage_client.py`)
2. Implement same interface as `FREDClient` (get_historical_data, validate_data)
3. Add configuration option to switch providers
4. Ensure caching behavior is consistent

---

## Deployment Ready

- Docker files (backend/Dockerfile, frontend/Dockerfile) ready for container orchestration
- Environment-based configuration (no hardcoding)
- Stateless API design for horizontal scaling
- Comprehensive logging and error reporting
- Test coverage for regression prevention
