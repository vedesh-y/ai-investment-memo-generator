import yfinance as yf
import numpy as np


def fetch_stock_snapshot(ticker: str) -> dict:
    symbol = ticker.strip().upper()
    stock = yf.Ticker(symbol)
    info = stock.info or {}
    hist = stock.history(period="1y")

    if hist.empty:
        raise ValueError(f"No price data found for ticker: {symbol}")

    # 1-year return, annualized volatility, and max drawdown
    close = hist["Close"].dropna()
    returns = close.pct_change().dropna()
    cum_max = close.cummax()
    drawdown = (close - cum_max) / cum_max

    market_cap = info.get("marketCap")
    rev_growth = info.get("revenueGrowth")
    profit_margin = info.get("profitMargins")

    snapshot = {
        "ticker": symbol,
        "company_name": info.get("longName", symbol),
        "sector": info.get("sector", "Unknown"),
        "current_price": round(float(close.iloc[-1]), 2),
        "currency": info.get("currency", "USD"),
        "market_cap_b": round(float(market_cap) / 1e9, 2) if market_cap else None,
        "pe_ratio": info.get("trailingPE"),
        "forward_pe": info.get("forwardPE"),
        "revenue_growth_pct": round(float(rev_growth) * 100, 2) if rev_growth is not None else None,
        "profit_margin_pct": round(float(profit_margin) * 100, 2) if profit_margin is not None else None,
        "debt_to_equity": info.get("debtToEquity"),
        "one_year_return_pct": round(float((close.iloc[-1] / close.iloc[0]) - 1) * 100, 2),
        "annualized_volatility_pct": round(float(returns.std() * np.sqrt(252) * 100), 2) if not returns.empty else None,
        "max_drawdown_pct": round(float(drawdown.min() * 100), 2) if not drawdown.empty else None,
    }

    # Grab up to 5 recent news headlines
    news_items = stock.news or []
    headlines = []
    for item in news_items[:5]:
        content = item.get("content", item) if isinstance(item, dict) else {}
        title = content.get("title")
        if title:
            headlines.append(title)
    snapshot["recent_headlines"] = headlines

    return snapshot
