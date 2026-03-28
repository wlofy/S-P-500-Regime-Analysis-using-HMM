# HMM Approach & Strategy

## Hidden Markov Model (HMM) Basics

### What is HMM?
A Hidden Markov Model is a probabilistic model that assumes the system is a Markov process with unobservable ("hidden") states. At each time step:
- System is in one of several discrete states (regimes)
- We observe noisy output (returns + volatility)
- We infer the true hidden state based on observations

**Example:** Market regimes (bullish, neutral, bearish) are hidden; we observe price movements and infer the regime.

### Why HMM for Markets?
1. **Regime Switching**: Markets exhibit distinct behavior patterns that shift over time
2. **Non-Stationary**: Mean returns and volatility change; HMM captures this
3. **Probabilistic**: Provides confidence in regime assignment
4. **Interpretable**: Each regime has mean returns and volatility characteristics

---

## Model Architecture

### Features
- **Log Returns**: Daily % change in prices; captures momentum
- **Rolling Volatility**: 30-day annualized volatility; captures risk environment

Both features are standardized (zero mean, unit variance) before HMM training.

### HMM Configuration
- **Type**: Gaussian HMM (assumes Normal distributed emissions)
- **States**: 3 (default; configurable 2-5)
- **Algorithm**: EM (Expectation-Maximization) with 1000 iterations max
- **Covariance**: Diagonal (elements vary independently)

### Training vs Testing
- **Training Window**: All data except last 252 trading days (~4 years)
- **Test Window**: Last 252 trading days (~1 year)
- **Reason**: Avoid look-ahead bias; test on out-of-sample period

---

## Strategy: Long/Cash

### Rule
```
if regime == bullish:
    position = long (100% S&P 500)
else:
    position = cash (0% S&P 500)
```

### Execution
1. Predict regime for each day in test period
2. If bullish → hold, if not → cash
3. Rebalance daily (costs applied for position changes)
4. Track equity curve daily

### Why This Strategy?
- **Simple**: Easy to implement and understand
- **Intuitive**: Matches regime interpretation (bullish=hold, bearish=avoid)
- **Implementable**: No leverage, no shorting, minimal friction
- **Realistic**: Transaction costs included (2 bps default)

---

## Metrics

### Daily Metrics
- **Daily Return**: (Price_t - Price_t-1) / Price_t-1
- **Cumulative Return**: Product of (1 + daily_return) - 1
- **Equity Value**: Initial_Capital × (1 + cumulative_return)
- **Drawdown**: (current_value - peak_value) / peak_value

### Summary Metrics
| Metric | Formula | Interpretation |
|--------|---------|-----------------|
| **Total Return** | (Final - Initial) / Initial | Overall profit/loss |
| **Annualized Return** | (1 + total_ret)^(252/days) - 1 | Yearly return |
| **Annualized Vol** | std(daily_returns) × √252 | Yearly volatility |
| **Sharpe Ratio** | (ret - rfr) / vol × √252 | Return per unit risk (risk-free adjusted) |
| **Max Drawdown** | min(drawdown_over_period) | Worst decline from peak |
| **Win Rate** | % positive days | Consistency |

---

## Assumptions & Caveats

### Assumptions
1. **No look-ahead bias**: Training data strictly before test data
2. **Fixed transaction costs**: Applied uniformly; real costs vary
3. **Full execution**: All orders filled at close price (no slippage modeled)
4. **No taxes**: Tax implications not included
5. **Regime persistence**: Recent regimes predict future regimes (Markov assumption)
6. **Normal distribution**: Returns roughly normal (violated in tail events)

### Caveats
1. **Past performance ≠ Future results**: Historical data doesn't guarantee future returns
2. **Regime misspecification**: True number of regimes may differ from 3
3. **Overfitting**: HMM may fit historical noise rather than true regimes
4. **Data availability**: Strategy depends on continuous data; gaps not handled
5. **Non-causal**: Correlation ≠ causation; regimes may coincide with external shocks
6. **Simulation only**: Backtest assumes perfect foresight of regimes; real system adds delay

---

## Interpretation Guide

### Reading the Charts

**Price + Regimes Chart**
- Blue line: S&P 500 closing price
- Green dots: Bullish regime (hold)
- Gray dots: Neutral regime (cash)
- Red dots: Bearish regime (cash)
- Interpretation: Should see clustering of colors aligned with market moves

**Equity Curve Chart**
- Blue line: HMM strategy equity
- Gray dashed line: Buy-and-hold benchmark
- Above benchmark: Strategy outperformed
- Max drawdown: Deepest valley
- Interpretation: Compare strategy to simple buy-and-hold

**Metrics Panel**
- Green values: Favorable (positive return, high Sharpe, low DD)
- Red values: Unfavorable (negative return, low Sharpe, high DD)
- Win rate > 50%: More up days than down days

---

## Sensitivity & Robustness

### Parameter Effects

**N_States (2-5)**
- 2: Simplistic (binary bullish/bearish)
- 3: Balanced; captures neutral regime
- 4-5: Complex; may overfit

**Risk-Free Rate (1%-10%)**
- Higher rate: Lower Sharpe ratio (higher hurdle for strategy returns)
- Used for: Sharpe ratio calculation, not actual trading

**Trading Costs (0-10 bps)**
- Higher costs: More drag on frequent rebalancing
- 2 bps ≈ $0.20 per $10K on $10K position

---

## Improvements & Extensions

### Near-Term
1. **Multi-regime features**: Add mean-reversion, momentum, volatility skew
2. **Rolling walk-forward**: Test strategy in multiple 1-year windows
3. **Comparison bench**: Long/Equal-weight stocks, 60/40 portfolio
4. **Risk management**: Stop-loss, max position size, VAR limits

### Medium-Term
1. **Machine learning**: Gradient boosting, neural networks for regime prediction
2. **Multi-asset**: Extend to multiple indices, bonds, commodities
3. **Risk parity**: Position sizing by inverse volatility
4. **Live trading**: Real-time regime inference + execution

### Long-Term
1. **Multi-period**: Joint optimization of strategy across regimes
2. **Causal discovery**: Identify drivers of regime switches
3. **Adaptive HMM**: Online learning as new data arrives
4. **Systematic backtest framework**: Monte Carlo, sensitivity tables, stress tests

---

## References

- Murphy, K. P. (2012). *Machine Learning: A Probabilistic Perspective*. MIT Press. [HMM fundamentals]
- Rabiner, L. R. (1989). "A tutorial on Hidden Markov Models...". *Proceedings of the IEEE*. [Classic HMM tutorial]
- Hamilton, J. D. (1989). "A new approach to the economic analysis of nonstationary time series...". *Econometrica*. [Seminal regime-switching work]
- Guidolin, M., & Timmermann, A. (2007). "Asset allocation under multivariate regime switching". *Journal of Economic Dynamics and Control*. [Regime models in finance]
