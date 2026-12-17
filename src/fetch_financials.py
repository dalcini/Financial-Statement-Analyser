import yfinance as yf
import pandas as pd
import os

os.makedirs('data', exist_ok=True)

companies = {
    "RELIANCE.NS": "Reliance Industries",
    "TCS.NS": "Tata Consultancy Services",
    "HDFCBANK.NS": "HDFC Bank",
    "INFY.NS": "Infosys",
    "ITC.NS": "ITC Limited"
}

def get_val(df, col, keys):
    for k in keys:
        if k in df.index:
            val = df.loc[k, col]
            if pd.notna(val):
                return float(val)
    return 0.0

print("1. Fetching 5 years of financial statements from Yahoo Finance...")

income_rows, balance_rows, cashflow_rows = [], [], []

for ticker, name in companies.items():
    print(f"   -> Downloading {ticker} ({name})...")
    stock = yf.Ticker(ticker)

    # --- INCOME STATEMENT ---
    is_df = stock.income_stmt
    if not is_df.empty:
        is_df = is_df.iloc[:, :5]
        for col in is_df.columns:
            year = pd.to_datetime(col).year
            revenue = get_val(is_df, col, ["Total Revenue", "Operating Revenue", "Gross Profit"])
            gross_profit = get_val(is_df, col, ["Gross Profit"])
            operating_income = get_val(is_df, col, ["Operating Income", "EBIT"])
            net_income = get_val(is_df, col, ["Net Income Common Stockholders", "Net Income", "Net Income From Continuing Operation Net Minority Interest"])

            # Bank fallback: if no operating income/gross profit, use net income
            if operating_income == 0:
                operating_income = net_income
            if gross_profit == 0:
                gross_profit = revenue

            if revenue == 0 and net_income == 0:
                continue  # skip empty year

            income_rows.append({
                "ticker": ticker, "fiscal_year": year,
                "revenue": revenue, "gross_profit": gross_profit,
                "operating_income": operating_income, "net_income": net_income
            })

    # --- BALANCE SHEET ---
    bs_df = stock.balance_sheet
    if not bs_df.empty:
        bs_df = bs_df.iloc[:, :5]
        for col in bs_df.columns:
            year = pd.to_datetime(col).year
            total_assets = get_val(bs_df, col, ["Total Assets"])
            total_liabilities = get_val(bs_df, col, ["Total Liabilities Net Minority Interest", "Total Liabilities"])
            total_equity = get_val(bs_df, col, ["Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest"])
            total_debt = get_val(bs_df, col, ["Total Debt", "Long Term Debt", "Long Term Debt And Capital Lease Obligation"])
            cash = get_val(bs_df, col, ["Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments"])

            if total_assets == 0:
                continue

            balance_rows.append({
                "ticker": ticker, "fiscal_year": year,
                "total_assets": total_assets, "total_liabilities": total_liabilities,
                "total_equity": total_equity, "total_debt": total_debt,
                "cash_and_equivalents": cash
            })

    # --- CASH FLOW ---
    cf_df = stock.cashflow
    if not cf_df.empty:
        cf_df = cf_df.iloc[:, :5]
        for col in cf_df.columns:
            year = pd.to_datetime(col).year
            ocf = get_val(cf_df, col, ["Operating Cash Flow", "Cash Flow From Continuing Operating Activities"])
            investing = get_val(cf_df, col, ["Investing Cash Flow", "Cash Flow From Continuing Investing Activities"])
            financing = get_val(cf_df, col, ["Financing Cash Flow", "Cash Flow From Continuing Financing Activities"])
            capex = get_val(cf_df, col, ["Capital Expenditure", "Purchase Of PPE"])
            fcf = get_val(cf_df, col, ["Free Cash Flow"])
            if fcf == 0 and ocf != 0:
                fcf = ocf + capex

            if ocf == 0 and investing == 0 and financing == 0:
                continue

            cashflow_rows.append({
                "ticker": ticker, "fiscal_year": year,
                "operating_cash_flow": ocf,
                "investing_cash_flow": investing,
                "financing_cash_flow": financing,
                "free_cash_flow": fcf
            })

pd.DataFrame(income_rows).to_csv("data/income_statements.csv", index=False)
pd.DataFrame(balance_rows).to_csv("data/balance_sheets.csv", index=False)
pd.DataFrame(cashflow_rows).to_csv("data/cash_flows.csv", index=False)

print("✅ Success! Saved CSVs to data/ folder.")
print(f"   Income rows: {len(income_rows)}")
print(f"   Balance rows: {len(balance_rows)}")
print(f"   Cashflow rows: {len(cashflow_rows)}")
