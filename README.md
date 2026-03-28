# HMM S&P 500 Regime Analysis Dashboard

A full-stack application for detecting market regimes using Hidden Markov Models (HMM) and backtesting a Long/Cash strategy on S&P 500 historical data. Features a clean, interactive React dashboard with real-time Plotly visualizations and an efficient FastAPI backend.

**Key Features:**
- 📊 HMM-based market regime detection (bullish, neutral, bearish)
- 📈 Interactive Plotly visualizations of price, regimes, and equity curves
- ⚡ FastAPI backend with FRED API integration for historical data
- 🎯 Long/Cash trading strategy simulation with performance metrics
- 🎨 Clean, white, professional UI with responsive design
- 🧪 Comprehensive unit and integration tests
- 📝 Deterministic simulations for reproducibility

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- FRED API Key (free from https://fred.stlouisfed.org)

### Installation

1. **Clone and navigate to project:**
   ```bash
   cd Quant_Analysis_HMM
   ```

2. **Set up backend:**
   ```bash
   cd backend
   python -m venv venv
   source venv/Scripts/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   
   # Create .env file
   cp ../.env.example ../.env
   # Edit .env and add your FRED API key:
   #   FRED_API_KEY=your_api_key_here
   cd ..
   ```

3. **Set up frontend:**
   ```bash
   cd frontend
   npm install
   ```

### Running Locally

### One Command (Windows)
From the project root, run:
```powershell
powershell -ExecutionPolicy Bypass -File .\run-dev.ps1
```

This starts backend and frontend in separate PowerShell windows.

**Terminal 1: Backend (FastAPI)**
```bash
cd backend
source venv/Scripts/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload --port 8000
```

Backend will be available at:
- API: http://localhost:8000/api/v1
- Docs: http://localhost:8000/api/v1/docs
- Health: http://localhost:8000/api/v1/health

**Terminal 2: Frontend (React)**
```bash
cd frontend
npm start
```

Frontend will open at http://localhost:3000

To stop everything, close both windows or press `Ctrl+C` in each one.

---

## 📋 Architecture

```
backend/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── config.py            # Configuration and settings
│   ├── models/
│   │   └── schemas.py       # Pydantic response models
│   ├── routes/
│   │   └── simulation.py     # API endpoints
│   ├── services/
│   │   ├── fred_client.py   # FRED API client
│   │   ├── features.py      # Feature engineering
│   │   ├── hmm_engine.py    # HMM model
│   │   ├── simulator.py     # Backtest simulator
│   │   └── metrics.py       # Performance metrics
│   ├── utils/
│   └── ml/
├── tests/
│   ├── test_metrics.py      # Unit tests for features/metrics
│   ├── test_simulation.py   # Unit tests for simulator
│   └── test_api.py          # Integration tests
└── requirements.txt

frontend/
├── src/
│   ├── components/
│   │   ├── RegimePriceChart.tsx    # Price + regime overlay
│   │   ├── EquityCurveChart.tsx    # Strategy vs benchmark
│   │   ├── MetricsPanel.tsx        # Performance metrics
│   │   └── ControlsPanel.tsx       # Parameter controls
│   ├── services/
│   │   ├── api.ts          # API client
│   │   └── store.ts        # Zustand state management
│   ├── styles/
│   │   └── theme.css       # White design system
│   ├── App.tsx             # Main app component
│   └── index.tsx           # React entry point
├── package.json
└── tsconfig.json
```

---

## 🔄 Workflow

1. **Data Retrieval**: Fetch 5+ years of S&P 500 data from FRED API
2. **Feature Engineering**: Compute log returns and rolling volatility
3. **Model Training**: Train Gaussian HMM on pre-backtest history (~4 years)
4. **Regime Inference**: Predict regimes on test period (~1 year)
5. **Strategy Simulation**: Apply Long/Cash policy based on regimes
6. **Metrics Computation**: Calculate return, volatility, Sharpe, drawdown, win rate
7. **Visualization**: Render interactive charts and metrics dashboard

---

## 📊 Key Metrics

| Metric | Description |
|--------|-------------|
| **Total Return** | Cumulative return over test period |
| **Annualized Return** | Return scaled to yearly basis |
| **Annualized Volatility** | Daily return volatility annualized |
| **Sharpe Ratio** | Return per unit of risk (adj. for risk-free rate) |
| **Max Drawdown** | Largest peak-to-trough decline |
| **Win Rate** | % of days with positive returns |

---

## ⚙️ Configuration

Edit `.env` to customize:
```bash
# FRED API
FRED_API_KEY=your_key_here

# HMM Model
HMM_N_STATES=3           # Number of regimes (2-5)
HMM_RANDOM_STATE=42      # Seed for reproducibility

# Simulation
INITIAL_CAPITAL=10000.0
RISK_FREE_RATE=0.04      # Annual rate
TRADING_COST_BPS=2.0     # Transaction costs

# Server
DEBUG=False
```

---

## 🧪 Testing

### Run Backend Tests
```bash
cd backend
pytest tests/ -v

# Run specific test
pytest tests/test_metrics.py -v
pytest tests/test_simulation.py -v
pytest tests/test_api.py -v
```

### Run Frontend Tests
```bash
cd frontend
npm test
```

---

## 📚 API Reference

### `/api/v1/health`
Health check endpoint.
```bash
curl http://localhost:8000/api/v1/health
```

### `/api/v1/simulate` (POST)
Run backtest simulation.
**Request:**
```json
{
  "params": {
    "n_states": 3,
    "risk_free_rate": 0.04,
    "trading_cost_bps": 2.0
  }
}
```

**Response:**
```json
{
  "simulation_id": "uuid",
  "price_timeline": [...],
  "regime_timeline": [...],
  "metrics": [...],
  "total_return": 0.15,
  "annualized_return": 12.5,
  "annualized_volatility": 14.2,
  "sharpe_ratio": 0.88,
  "max_drawdown": -0.23,
  "win_rate": 0.58
}
```

### `/api/v1/simulate/preview` (GET)
Preview available data.
```bash
curl http://localhost:8000/api/v1/simulate/preview
```

---

## 🤔 FAQ

**Q: How is the strategy defined?**
A: Long/Cash regime-based strategy. Holds S&P 500 during bullish regimes, moves to cash during neutral/bearish periods. Costs include trading fees per rebalance.

**Q: Is this investment advice?**
A: No. This is for research and educational purposes only. Historical performance does not guarantee future results.

**Q: Why 3 regimes?**
A: Default is 3 (bullish, neutral, bearish). Adjustable via `n_states` parameter (2-5). More regimes = more complexity; fewer = more simplification.

**Q: How is data validated?**
A: Checks for duplicates, null values, non-positive prices, chronological ordering, and minimum 1-year data requirement.

**Q: What if FRED API is unavailable?**
A: Currently would fail. Future enhancement: add Alpha Vantage fallback.

---

## 🛠 Development

### Add a New Endpoint
1. Create route in `backend/app/routes/new_feature.py`
2. Add schema in `backend/app/models/schemas.py`
3. Include router in `backend/app/main.py`
4. Add tests in `backend/tests/test_new_feature.py`

### Extend the Strategy
1. Edit `backend/app/services/simulator.py` and `_compute_positions_from_regimes()`
2. Add parameter to `SimulationParams` in schemas
3. Update frontend controls in `ControlsPanel.tsx`

### Deploy

**Docker (Backend):**
```bash
cd backend
docker build -t hmm-backend .
docker run -p 8000:8000 -e FRED_API_KEY=your_key hmm-backend
```

**Docker (Frontend):**
```bash
cd frontend
docker build -t hmm-frontend .
docker run -p 3000:3000 hmm-frontend
```

**Docker Compose:**
```bash
docker-compose up
```

---

## 📖 References

- [hmmlearn Documentation](https://hmmlearn.readthedocs.io/)
- [FastAPI Guide](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)
- [Plotly.js Guide](https://plotly.com/javascript/)
- [FRED API Docs](https://fred.stlouisfed.org/docs/api/)

---

## 📝 License

This project is provided as-is for educational and research purposes.

---

## 💡 Future Enhancements

- [ ] Multi-asset portfolio optimization
- [ ] Rolling multi-year backtests with visual timeline
- [ ] Live data refresh with WebSocket updates
- [ ] Export backtest results to CSV/PDF
- [ ] Sensitivity analysis for parameters
- [ ] Comparison with benchmark strategies
- [ ] Walk-forward optimization framework
- [ ] Risk parity and other regime-based rules
