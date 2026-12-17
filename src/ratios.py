import pandas as pd
import mysql.connector
from mysql.connector import Error

print("1. Connecting to MySQL and loading financial statements...")

conn = mysql.connector.connect(
    host="localhost", user="pattycakes",
    password="pattycakes123", database="finance_project"
)

income = pd.read_sql("SELECT * FROM fs_income_statement", conn)
balance = pd.read_sql("SELECT * FROM fs_balance_sheet", conn)
cashflow = pd.read_sql("SELECT * FROM fs_cash_flow", conn)

# Merge all three statements on ticker + fiscal_year
df = income.merge(balance, on=["ticker", "fiscal_year"]) \
           .merge(cashflow, on=["ticker", "fiscal_year"])

print(f"   -> Merged {len(df)} company-year records.")

print("2. Calculating financial ratios...")

# ROE = Net Income / Total Equity * 100
df["roe_pct"] = (df["net_income"] / df["total_equity"]) * 100

# ROA = Net Income / Total Assets * 100
df["roa_pct"] = (df["net_income"] / df["total_assets"]) * 100

# Debt-to-Equity
df["debt_to_equity"] = df["total_debt"] / df["total_equity"]

# Net Margin = Net Income / Revenue * 100
df["net_margin_pct"] = (df["net_income"] / df["revenue"]) * 100

# Operating Margin = Operating Income / Revenue * 100
df["operating_margin_pct"] = (df["operating_income"] / df["revenue"]) * 100

# FCF Margin = Free Cash Flow / Revenue * 100
df["fcf_margin_pct"] = (df["free_cash_flow"] / df["revenue"]) * 100

# Replace inf / -inf from division by zero with NaN, then fill with 0
df = df.replace([float("inf"), float("-inf")], pd.NA)
ratio_cols = ["roe_pct", "roa_pct", "debt_to_equity", "net_margin_pct", "operating_margin_pct", "fcf_margin_pct"]
df[ratio_cols] = df[ratio_cols].fillna(0)

print(df[["ticker", "fiscal_year", "roe_pct", "roa_pct", "debt_to_equity", "net_margin_pct", "operating_margin_pct"]].to_string(index=False))

print("3. Uploading ratios to MySQL...")

cursor = conn.cursor()
cursor.execute("TRUNCATE TABLE fs_ratios")

sql = """
    INSERT INTO fs_ratios 
    (ticker, fiscal_year, roe_pct, roa_pct, debt_to_equity, net_margin_pct, operating_margin_pct, fcf_margin_pct)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
"""

rows = []
for _, r in df.iterrows():
    rows.append((
        r["ticker"], int(r["fiscal_year"]),
        round(float(r["roe_pct"]), 2),
        round(float(r["roa_pct"]), 2),
        round(float(r["debt_to_equity"]), 2),
        round(float(r["net_margin_pct"]), 2),
        round(float(r["operating_margin_pct"]), 2),
        round(float(r["fcf_margin_pct"]), 2),
    ))

cursor.executemany(sql, rows)
conn.commit()
conn.close()

print(f"✅ Success! {len(rows)} ratio records loaded into fs_ratios.")
