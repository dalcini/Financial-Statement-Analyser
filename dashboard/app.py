import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Financial Statement Analyzer", layout="wide")
st.title("📊 5-Year Financial Statement Analyzer")

def get_data(query):
    conn = mysql.connector.connect(
        host="localhost", user="pattycakes",
        password="pattycakes123", database="finance_project"
    )
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# Load data
companies = get_data("SELECT * FROM fs_companies")
ratios = get_data("SELECT * FROM fs_ratios")
income = get_data("SELECT * FROM fs_income_statement")
balance = get_data("SELECT * FROM fs_balance_sheet")
cashflow = get_data("SELECT * FROM fs_cash_flow")

# Merge everything for convenience
df = income.merge(balance, on=["ticker", "fiscal_year"]) \
           .merge(cashflow, on=["ticker", "fiscal_year"]) \
           .merge(ratios, on=["ticker", "fiscal_year"]) \
           .merge(companies, on="ticker")

df = df.sort_values(["ticker", "fiscal_year"])

# --- SIDEBAR ---
st.sidebar.header("Filters")
ticker_list = companies["ticker"].tolist()
selected_ticker = st.sidebar.selectbox("Select Company", ticker_list)

company_df = df[df["ticker"] == selected_ticker].sort_values("fiscal_year")
company_name = company_df["company_name"].iloc[0]
sector = company_df["sector"].iloc[0]

st.subheader(f"{company_name} ({selected_ticker}) — {sector}")

# --- KPI METRICS (latest year) ---
latest = company_df.iloc[-1]
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Revenue (₹ Cr)", f"₹{latest['revenue']/1e7:,.0f}")
col2.metric("Net Income (₹ Cr)", f"₹{latest['net_income']/1e7:,.0f}")
col3.metric("ROE %", f"{latest['roe_pct']:.2f}%")
col4.metric("ROA %", f"{latest['roa_pct']:.2f}%")
col5.metric("Debt / Equity", f"{latest['debt_to_equity']:.2f}")

st.divider()

# --- CHART 1: REVENUE & NET INCOME TREND ---
st.subheader("📈 Revenue vs Net Income (₹ Crores)")
fig1 = go.Figure()
fig1.add_trace(go.Bar(x=company_df["fiscal_year"], y=company_df["revenue"]/1e7, name="Revenue", marker_color="#636EFA"))
fig1.add_trace(go.Bar(x=company_df["fiscal_year"], y=company_df["net_income"]/1e7, name="Net Income", marker_color="#00CC96"))
fig1.update_layout(barmode="group", xaxis_title="Fiscal Year", yaxis_title="₹ Crores")
st.plotly_chart(fig1, use_container_width=True)

# --- CHART 2: PROFITABILITY RATIOS ---
st.subheader("💰 Profitability Ratios Over Time")
fig2 = px.line(company_df, x="fiscal_year", y=["roe_pct", "roa_pct", "net_margin_pct", "operating_margin_pct"],
               markers=True, labels={"value": "Percentage (%)", "fiscal_year": "Year", "variable": "Metric"})
st.plotly_chart(fig2, use_container_width=True)

# --- CHART 3: BALANCE SHEET COMPOSITION ---
st.subheader("🏦 Balance Sheet Composition (₹ Crores)")
fig3 = go.Figure()
fig3.add_trace(go.Bar(x=company_df["fiscal_year"], y=company_df["total_assets"]/1e7, name="Total Assets", marker_color="#EF553B"))
fig3.add_trace(go.Bar(x=company_df["fiscal_year"], y=company_df["total_liabilities"]/1e7, name="Total Liabilities", marker_color="#FFA15A"))
fig3.add_trace(go.Bar(x=company_df["fiscal_year"], y=company_df["total_equity"]/1e7, name="Total Equity", marker_color="#19D3F3"))
fig3.update_layout(barmode="group", xaxis_title="Fiscal Year", yaxis_title="₹ Crores")
st.plotly_chart(fig3, use_container_width=True)

# --- CHART 4: CASH FLOW ---
st.subheader("💵 Cash Flow Statement (₹ Crores)")
fig4 = px.bar(company_df, x="fiscal_year",
              y=["operating_cash_flow", "investing_cash_flow", "financing_cash_flow"],
              barmode="group", labels={"value": "₹ Crores", "fiscal_year": "Year", "variable": "Cash Flow Type"})
fig4.update_yaxes(tickformat=",.0f")
for trace in fig4.data:
    trace.y = [v/1e7 for v in trace.y]
st.plotly_chart(fig4, use_container_width=True)

# --- CHART 5: CROSS-COMPANY COMPARISON ---
st.divider()
st.subheader("🏆 Cross-Company Comparison (Latest Year)")
latest_all = df.sort_values("fiscal_year").groupby("ticker").last().reset_index()

col_a, col_b = st.columns(2)
with col_a:
    fig5 = px.bar(latest_all, x="company_name", y="roe_pct", color="sector",
                  title="ROE Comparison (%)", text_auto=".1f")
    st.plotly_chart(fig5, use_container_width=True)
with col_b:
    fig6 = px.bar(latest_all, x="company_name", y="debt_to_equity", color="sector",
                  title="Debt-to-Equity Comparison", text_auto=".2f")
    st.plotly_chart(fig6, use_container_width=True)

# --- RAW DATA TABLE ---
st.divider()
st.subheader("📋 Raw Financial Ratios Table")
st.dataframe(company_df[["fiscal_year", "roe_pct", "roa_pct", "debt_to_equity", "net_margin_pct", "operating_margin_pct", "fcf_margin_pct"]])
