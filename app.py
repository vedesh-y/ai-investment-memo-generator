import time
import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from data import fetch_stock_snapshot
from agents import generate_investment_memo

st.set_page_config(page_title="AI Investment Memo", page_icon="📊", layout="wide")

st.title("📊 Multi-Agent Investment Memo Generator")
st.caption("Educational research tool — not financial advice. All numbers are pulled live via yfinance.")

ticker = st.text_input("Enter Stock Ticker (e.g., AAPL, MSFT, NVDA, SAN.MC)", value="AAPL")
run_btn = st.button("Generate Investment Memo", type="primary")

if run_btn and ticker:
    start = time.time()
    try:
        with st.spinner(f"Fetching market data for {ticker.upper()}..."):
            snapshot = fetch_stock_snapshot(ticker)

        with st.spinner("Running Fundamentals, Bull, Bear & Risk Agents..."):
            memo = generate_investment_memo(snapshot)

        elapsed = round(time.time() - start, 2)

        # Header KPIs
        st.subheader(f"{snapshot['company_name']} ({snapshot['ticker']}) — Rating: **{memo.rating}**")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Price", f"{snapshot['current_price']} {snapshot['currency']}")
        col2.metric("1Y Return", f"{snapshot['one_year_return_pct']}%")
        col3.metric("Volatility (Ann.)", f"{snapshot['annualized_volatility_pct']}%")
        col4.metric("Max Drawdown (1Y)", f"{snapshot['max_drawdown_pct']}%")

        # 1-Year Price Chart
        hist = yf.Ticker(snapshot["ticker"]).history(period="1y")
        fig = go.Figure(go.Scatter(x=hist.index, y=hist["Close"], mode="lines", name="Close"))
        fig.update_layout(title=f"{snapshot['ticker']} 1-Year Price History", height=320, margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig, use_container_width=True)

        # Committee Output
        st.markdown("### Executive Summary")
        st.write(memo.executive_summary)

        st.markdown("### Fundamentals Analyst")
        st.info(memo.fundamentals_verdict)

        b_col, br_col = st.columns(2)
        with b_col:
            st.markdown("### 🐂 Bull Case")
            for point in memo.bull_case:
                st.markdown(f"- {point}")
        with br_col:
            st.markdown("### 🐻 Bear Case")
            for point in memo.bear_case:
                st.markdown(f"- {point}")

        st.markdown("### ⚖️ Risk Manager Verdict")
        st.warning(memo.risk_manager_verdict)
        st.caption(f"**Data / Uncertainty Note:** {memo.confidence_note} | **Run time:** {elapsed}s")

        # Downloadable Memo
        md_report = f"""# Investment Memo: {snapshot['company_name']} ({snapshot['ticker']})
**Rating:** {memo.rating} | **Price:** {snapshot['current_price']} {snapshot['currency']} | **1Y Return:** {snapshot['one_year_return_pct']}%

## Executive Summary
{memo.executive_summary}

## Fundamentals Verdict
{memo.fundamentals_verdict}

## Bull Case
""" + "\n".join([f"- {p}" for p in memo.bull_case]) + """

## Bear Case
""" + "\n".join([f"- {p}" for p in memo.bear_case]) + f"""

## Risk Manager Verdict
{memo.risk_manager_verdict}

*Disclaimer: {memo.confidence_note} Educational tool, not financial advice.*
"""
        st.download_button("⬇️ Download Memo (.md)", data=md_report, file_name=f"{snapshot['ticker']}_memo.md", mime="text/markdown")

    except Exception as e:
        st.error(f"Could not complete analysis: {e}")
