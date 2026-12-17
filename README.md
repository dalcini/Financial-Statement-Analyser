<img width="1892" height="868" alt="Screenshot_20261217_134258-1" src="https://github.com/user-attachments/assets/8a67ae1a-b484-408c-925e-383628baf6d1" />
<img width="1920" height="558" alt="Screenshot_20261217_134417" src="https://github.com/user-attachments/assets/7271cbc1-f036-4b73-a5e4-03ca2a44a4df" />
<img width="1911" height="835" alt="Screenshot_20261217_134457" src="https://github.com/user-attachments/assets/c48caa5d-c914-42ca-bc3e-fad0a7c6819d" />
<img width="1909" height="616" alt="Screenshot_20261217_134523" src="https://github.com/user-attachments/assets/49e378fc-89c7-4978-ba8c-8b8a448e6d53" />
<img width="1912" height="613" alt="Screenshot_20261217_134537" src="https://github.com/user-attachments/assets/31d98cb4-4031-4175-a899-fba363e30edf" />
<img width="1554" height="312" alt="Screenshot_20261217_134551" src="https://github.com/user-attachments/assets/7ef44658-14b6-4db0-b480-abafd9b074ec" />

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
