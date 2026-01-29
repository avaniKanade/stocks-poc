"""
Modular stock tools using yfinance. Each function is self-contained and
tool-call ready (clear inputs, JSON-serializable outputs) for use with
Ollama tools, OpenAI function calling, or ReAct-style agents.
"""

from __future__ import annotations

import math
from typing import Any

import yfinance as yf


def _sanitize(obj: Any) -> Any:
    """Make values JSON-serializable (NaN, Inf -> None)."""
    if obj is None:
        return None
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_sanitize(v) for v in obj]
    return obj


def get_stock_price(symbol: str) -> dict[str, Any]:
    """Current price and basic quote info for a ticker."""
    t = yf.Ticker(symbol.upper())
    q = t.info
    price = q.get("regularMarketPrice") or q.get("currentPrice") or q.get("previousClose")
    out = {
        "symbol": symbol.upper(),
        "price": price,
        "currency": q.get("currency", "USD"),
        "previous_close": q.get("previousClose"),
        "open": q.get("open"),
        "day_high": q.get("dayHigh"),
        "day_low": q.get("dayLow"),
    }
    return _sanitize(out)


def get_stock_history(
    symbol: str,
    period: str = "1mo",
) -> dict[str, Any]:
    """Historical OHLCV for a ticker. period: 1d,5d,1mo,3mo,6mo,1y,2y,5y,max."""
    t = yf.Ticker(symbol.upper())
    df = t.history(period=period)
    if df.empty:
        return {"symbol": symbol.upper(), "period": period, "data": [], "error": "No data"}
    records = df.reset_index().to_dict(orient="records")
    for r in records:
        if "Date" in r and hasattr(r["Date"], "isoformat"):
            r["Date"] = r["Date"].isoformat()
    out = {"symbol": symbol.upper(), "period": period, "data": _sanitize(records)}
    return out


def get_stock_info(symbol: str) -> dict[str, Any]:
    """Company/profile info: name, sector, industry, market cap, etc."""
    t = yf.Ticker(symbol.upper())
    i = t.info
    out = {
        "symbol": symbol.upper(),
        "name": i.get("longName") or i.get("shortName"),
        "sector": i.get("sector"),
        "industry": i.get("industry"),
        "market_cap": i.get("marketCap"),
        "currency": i.get("currency", "USD"),
    }
    return _sanitize(out)


def get_stock_dividends(symbol: str, period: str = "1y") -> dict[str, Any]:
    """Dividend history for a ticker."""
    t = yf.Ticker(symbol.upper())
    hist = t.dividends
    if hist is None or hist.empty:
        return {"symbol": symbol.upper(), "period": period, "dividends": []}
    divs = [
        {"date": d.isoformat(), "amount": float(a)}
        for d, a in hist.tail(20).items()
    ]
    return {"symbol": symbol.upper(), "period": period, "dividends": _sanitize(divs)}


TOOLS = [
    {
        "name": "get_stock_price",
        "description": "Get current stock price and basic quote (open, high, low, previous close) for a ticker symbol.",
        "parameters": {
            "symbol": {"type": "string", "description": "Ticker symbol, e.g. AAPL, MSFT"},
        },
        "handler": get_stock_price,
    },
    {
        "name": "get_stock_history",
        "description": "Get historical OHLCV data for a ticker. Use for charts or past performance.",
        "parameters": {
            "symbol": {"type": "string", "description": "Ticker symbol"},
            "period": {
                "type": "string",
                "description": "1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max",
                "default": "1mo",
            },
        },
        "handler": get_stock_history,
    },
    {
        "name": "get_stock_info",
        "description": "Get company profile: name, sector, industry, market cap.",
        "parameters": {
            "symbol": {"type": "string", "description": "Ticker symbol"},
        },
        "handler": get_stock_info,
    },
    {
        "name": "get_stock_dividends",
        "description": "Get recent dividend history for a ticker.",
        "parameters": {
            "symbol": {"type": "string", "description": "Ticker symbol"},
            "period": {
                "type": "string",
                "description": "Label for period (data returns last 20 dividends)",
                "default": "1y",
            },
        },
        "handler": get_stock_dividends,
    },
]


def run_tool(name: str, **kwargs: Any) -> dict[str, Any]:
    """Dispatch a tool by name. Use for agent/tool-call loops."""
    for t in TOOLS:
        if t["name"] == name:
            return t["handler"](**kwargs)
    return {"error": f"Unknown tool: {name}"}
