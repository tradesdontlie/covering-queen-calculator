# Day Trading Risk Management Tools

A suite of Streamlit applications for day traders to manage risk and validate trading strategies against prop firm rules.

## Applications

### 1. Covering the Queen Calculator (`app.py`)

Calculate optimal contract exit points for risk-free trading using two methods.

```bash
streamlit run app.py
```

**Features:**
- 6 Futures Contracts: ES, MES, NQ, MNQ, YM, MYM
- Two Calculation Methods:
  - **Covering the Queen:** Close contracts to make remaining position risk-free
  - **Initial Balance Coverage:** Close contracts to recover entire dollar risk
- Cash Flow Target: Optional additional profit target
- Flexible Views: Table view or Card view
- Export Results: Download calculations as CSV

### 2. Monte Carlo Trading Simulator (`monte_carlo.py`)

Run Monte Carlo simulations to validate trading strategies against prop firm rules before risking real capital.

```bash
streamlit run monte_carlo.py
```

**Features:**
- Run 100 to 10,000+ simulations
- Accurate trailing drawdown modeling (EOD, Real-Time, Static)
- High Water Mark mechanics with trailing stop points
- Pre-built prop firm presets (Apex, Topstep, Earn2Trade)
- Comprehensive analytics (VaR, CVaR, Profit Factor, Survival Rates)
- Interactive Plotly visualizations
- Strategy comparison tools
- Export results to CSV/JSON

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run your preferred application:
```bash
# For Covering the Queen Calculator
streamlit run app.py

# For Monte Carlo Simulator
streamlit run monte_carlo.py
```

## Monte Carlo Simulator Details

### Account Configuration

- **Starting Balance:** $1,000 - $1,000,000
- **Max Drawdown:** Total allowed drawdown before breach
- **Daily Drawdown Limit:** Optional daily loss limit (for Topstep-style rules)
- **Trailing Drawdown Types:**
  - Static: Drawdown never moves
  - End-of-Day Trailing: Floor updates based on EOD equity highs
  - Real-Time Trailing: Floor updates tick-by-tick with equity peaks
- **Trailing Stop Point:** Profit level where trailing drawdown locks

### Trade Configuration

- **Risk Per Trade:** Fixed dollar or percentage of equity
- **Trades Per Day:** Range of daily trade count
- **Win Rate:** Expected percentage of winners (20-80%)
- **Average Win/Loss Points:** Expected move sizes

### Supported Assets

| Symbol | Name | Tick Value | Point Value |
|--------|------|------------|-------------|
| NQ | E-mini NASDAQ-100 | $5.00 | $20.00 |
| ES | E-mini S&P 500 | $12.50 | $50.00 |
| MNQ | Micro NASDAQ-100 | $0.50 | $2.00 |
| MES | Micro S&P 500 | $1.25 | $5.00 |
| GC | Gold Futures | $10.00 | $100.00 |
| CL | Crude Oil Futures | $10.00 | $1,000.00 |
| YM | E-mini Dow | $5.00 | $5.00 |
| MYM | Micro Dow | $0.50 | $0.50 |

### Pre-Built Prop Firm Presets

- **Apex:** 50K, 100K, 150K, 250K, 300K accounts
- **Topstep:** 50K, 100K, 150K (with daily drawdown limits)
- **Earn2Trade:** 50K, 100K accounts
- **Custom:** Build your own configuration

### Key Metrics Calculated

**Survival Analysis:**
- Account Survival/Failure Rate
- Mean/Median Time to Failure
- Survival Probability Over Time (Kaplan-Meier curve)

**Profitability:**
- Profit Factor
- Expected Value Per Trade
- Profit Target Hit Rate
- Final Equity Distribution

**Risk Metrics:**
- Value at Risk (VaR) - 95th & 99th percentile
- Conditional VaR (CVaR)
- Maximum Drawdown Distribution
- Consecutive Loss Analysis

### Visualizations

- Monte Carlo Equity Fan Charts (with percentile bands)
- Survival Probability Curves
- Final Balance Histograms
- Drawdown Distributions
- Breach Timing Analysis
- Win Rate Distributions
- Sample Path Viewer

## Example Usage

### Validate a Scalping Strategy

1. Select **Apex 50K** preset
2. Configure trade settings:
   - Risk: $100/trade
   - Win Rate: 55%
   - Avg Win: 6 points
   - Avg Loss: 5 points
   - 3-5 trades/day
3. Run 1,000 simulations over 60 days
4. Analyze survival rate and profit target hit rate

### Compare Two Strategies

1. Run simulation with Strategy A settings
2. Add results to comparison (Strategy Comparison tab)
3. Modify settings for Strategy B
4. Run simulation and add to comparison
5. View side-by-side metrics and charts

## Running Tests

```bash
# Test Covering the Queen Calculator
python test_calculations.py

# Test Monte Carlo Simulator
pytest test_monte_carlo.py -v
```

## Technical Details

- **Frontend:** Streamlit
- **Simulation Engine:** NumPy (vectorized calculations)
- **Data Handling:** Pandas
- **Visualization:** Plotly
- **Architecture:** Dataclass-based configuration models

## Performance

- 1,000 simulations x 60 days: ~2-3 seconds
- 10,000 simulations x 252 days: ~30-60 seconds

## Why This Matters

Prop trading firms use Monte Carlo simulations to engineer their rules for profitability. This tool gives traders the same analytical capabilities to:

- Understand the mathematical implications of trailing drawdowns
- Identify optimal risk-per-trade for account survival
- Validate strategies before risking real capital
- Build strategies that survive within prop firm constraints

## License

MIT
