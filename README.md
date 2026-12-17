# 📊 5-Year Financial Statement Analyzer (NSE Companies)

An end-to-end ETL pipeline and financial ratio dashboard analyzing 5 years of financial statements for 5 major NSE-listed companies across sectors.

## Companies Covered
- Reliance Industries (RELIANCE.NS) — Energy/Conglomerate
- TCS (TCS.NS) — IT Services
- HDFC Bank (HDFCBANK.NS) — Banking
- Infosys (INFY.NS) — IT Services
- ITC Limited (ITC.NS) — FMCG

## Pipeline Architecture
1. **Extract:** `src/fetch_financials.py` pulls Income Statement, Balance Sheet, and Cash Flow data via `yfinance`.
2. **Clean:** Drops empty fiscal years, handles bank-specific fallbacks (banks don't report Gross Profit/Operating Income the same way).
3. **Load:** `src/db_loader.py` loads normalized tables into MySQL (`fs_income_statement`, `fs_balance_sheet`, `fs_cash_flow`, `fs_companies`).
4. **Analyze:** `src/ratios.py` joins statements and computes:
   - Return on Equity (ROE)
   - Return on Assets (ROA)
   - Debt-to-Equity
   - Net Margin, Operating Margin, FCF Margin
5. **Visualize:** `dashboard/app.py` is a Streamlit app with KPI cards, trend charts, balance sheet composition, cash flow breakdown, and cross-company comparison.

## Tech Stack
Python, Pandas, yFinance, MySQL, Streamlit, Plotly

## How to Run
```bash
# Activate environment
source ~/project_env/bin/activate

# Fetch data
python3 src/fetch_financials.py

# Load to MySQL
python3 src/db_loader.py

# Calculate ratios
python3 src/ratios.py

# Launch dashboard
streamlit run dashboard/app.py
