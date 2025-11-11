# Covering the Queen Calculator

A Streamlit application for calculating optimal contract exit points in futures trading using two proven methods: Position Risk-Free and Dollar Risk-Free.

## Features

- **6 Futures Contracts Supported:** ES, MES, NQ, MNQ, YM, MYM
- **Two Calculation Methods:**
  - **Position Risk-Free (Proportional):** Close contracts to make remaining position risk-free
  - **Dollar Risk-Free (Full Recovery):** Close contracts to recover entire dollar risk
- **Cash Flow Target:** Optional additional profit target
- **Flexible Views:** Table view or Card view
- **Smart Filtering:** Filter by contract ranges or use quick presets (25%, 50%, 75%)
- **Export Results:** Download calculations as CSV

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the app:
```bash
streamlit run app.py
```

## How to Use

### Sidebar Controls

1. **Asset Selection:** Choose your futures contract (ES, MES, NQ, MNQ, YM, MYM)
2. **Position Details:**
   - Enter total number of contracts
   - Enter stop loss in points
   - View calculated total risk
3. **Calculation Mode:** Select method or compare both
4. **Cash Flow (Optional):** Enable and set target profit
5. **View Options:** Choose Table or Card view

### Understanding the Results

#### Position Risk-Free Method
Calculates points needed to close X contracts proportionally to make remaining position risk-free.

**Formula:** `Points = (Contracts_to_Close / Total_Contracts) × Stop_Loss`

**Example:** 15 MNQ contracts, 6 point stop
- Close 5 contracts (33%) at **2 points** → remaining 10 contracts are risk-free

#### Dollar Risk-Free Method
Calculates points needed to recover the entire dollar amount at risk.

**Formula:** `Points = Total_Risk_$ / (Contracts_to_Close × Value_Per_Point)`

**Example:** 15 MNQ contracts, 6 point stop, $180 risk
- Close 5 contracts at **18 points** → recovered full $180

### Filtering Results

- **Slider:** Adjust range of contracts to display
- **Quick Presets:** Jump to common position sizes (25%, 50%, 75%)

### Exporting Data

Click "Download Results as CSV" to save current filtered results for record-keeping.

## Example Scenarios

### Scenario 1: Quick Exit Strategy
- **Asset:** MNQ (Micro NASDAQ)
- **Position:** 10 contracts
- **Stop Loss:** 4 points
- **Method:** Position Risk-Free
- **Result:** Close 5 contracts at 2 points → risk-free

### Scenario 2: Full Recovery + Cash Flow
- **Asset:** NQ (E-mini NASDAQ)
- **Position:** 5 contracts
- **Stop Loss:** 8 points
- **Cash Flow:** $100
- **Method:** Dollar Risk-Free
- **Result:** Close 2 contracts at 21 points → $400 recovered + $100 profit

## Contract Specifications

| Symbol | Name | Tick Value | Ticks/Point | Value/Point |
|--------|------|------------|-------------|-------------|
| ES | E-mini S&P 500 | $12.50 | 4 | $50.00 |
| MES | Micro E-mini S&P 500 | $1.25 | 4 | $5.00 |
| NQ | E-mini NASDAQ-100 | $5.00 | 4 | $20.00 |
| MNQ | Micro E-mini NASDAQ-100 | $0.50 | 4 | $2.00 |
| YM | E-mini Dow | $5.00 | 1 | $5.00 |
| MYM | Micro E-mini Dow | $0.50 | 1 | $0.50 |

## Tips

- **Green scenarios** (≤2x stop loss) are most realistic targets
- **Yellow scenarios** (2-4x stop loss) are moderate difficulty
- **Red scenarios** (>4x stop loss) require significant price movement
- Use card view for quick visual scanning
- Use table view for detailed comparison and CSV export
- Enable "Both Methods" to compare strategies side-by-side

## Troubleshooting

- **Minimum 2 contracts required:** Can't close all contracts
- **Stop loss must be > 0:** Positive values only
- **Cash flow must be ≥ 0:** Zero disables cash flow feature

## Future Enhancements

- Additional futures contracts
- Position sizing calculator
- Risk/reward ratio visualization
- Historical tracking
- Alerts for target prices
