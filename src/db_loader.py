import pandas as pd
import mysql.connector
from mysql.connector import Error

def load_csv(table, csv_path, columns):
    print(f"   -> Loading {csv_path} into {table}...")
    df = pd.read_csv(csv_path)
    df = df[columns]
    
    conn = mysql.connector.connect(
        host="localhost", user="pattycakes",
        password="pattycakes123", database="finance_project"
    )
    cursor = conn.cursor()
    
    cursor.execute(f"TRUNCATE TABLE {table}")
    
    cols_str = ", ".join(columns)
    placeholders = ", ".join(["%s"] * len(columns))
    sql = f"INSERT INTO {table} ({cols_str}) VALUES ({placeholders})"
    
    data = [tuple(None if pd.isna(v) else v for v in row) for row in df.itertuples(index=False, name=None)]
    cursor.executemany(sql, data)
    conn.commit()
    conn.close()
    print(f"   ✅ {table}: {cursor.rowcount} rows loaded.")

print("1. Loading financial statement CSVs into MySQL...")

load_csv("fs_income_statement", "data/income_statements.csv",
         ["ticker", "fiscal_year", "revenue", "gross_profit", "operating_income", "net_income"])

load_csv("fs_balance_sheet", "data/balance_sheets.csv",
         ["ticker", "fiscal_year", "total_assets", "total_liabilities", "total_equity", "total_debt", "cash_and_equivalents"])

load_csv("fs_cash_flow", "data/cash_flows.csv",
         ["ticker", "fiscal_year", "operating_cash_flow", "investing_cash_flow", "financing_cash_flow", "free_cash_flow"])

# Insert company master data
print("2. Inserting company master data...")
conn = mysql.connector.connect(
    host="localhost", user="pattycakes",
    password="pattycakes123", database="finance_project"
)
cursor = conn.cursor()
cursor.execute("TRUNCATE TABLE fs_companies")

companies = [
    ("RELIANCE.NS", "Reliance Industries", "Energy/Conglomerate"),
    ("TCS.NS", "Tata Consultancy Services", "IT Services"),
    ("HDFCBANK.NS", "HDFC Bank", "Banking"),
    ("INFY.NS", "Infosys", "IT Services"),
    ("ITC.NS", "ITC Limited", "FMCG")
]
cursor.executemany("INSERT INTO fs_companies (ticker, company_name, sector) VALUES (%s, %s, %s)", companies)
conn.commit()
conn.close()

print("✅ All financial statements loaded to MySQL!")
