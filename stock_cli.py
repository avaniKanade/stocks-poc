#!/usr/bin/env python3
"""
CLI for stock tools. Requires yfinance (pip install yfinance).
"""

from __future__ import annotations

import argparse
import json
import sys

from stock_tools import (
    get_stock_dividends,
    get_stock_history,
    get_stock_info,
    get_stock_price,
)


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Stock info via yfinance (price, history, info, dividends)"
    )
    sub = ap.add_subparsers(dest="command", required=True)

    p = sub.add_parser("price", help="Current price and quote")
    p.add_argument("symbol", help="Ticker symbol (e.g. AAPL, MSFT)")

    h = sub.add_parser("history", help="Historical OHLCV")
    h.add_argument("symbol", help="Ticker symbol")
    h.add_argument(
        "--period",
        default="1mo",
        help="1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max (default: 1mo)",
    )

    i = sub.add_parser("info", help="Company profile (sector, industry, market cap)")
    i.add_argument("symbol", help="Ticker symbol")

    d = sub.add_parser("dividends", help="Dividend history")
    d.add_argument("symbol", help="Ticker symbol")
    d.add_argument("--period", default="1y", help="Period label (default: 1y)")

    args = ap.parse_args()
    out = None

    if args.command == "price":
        out = get_stock_price(args.symbol)
    elif args.command == "history":
        out = get_stock_history(args.symbol, args.period)
    elif args.command == "info":
        out = get_stock_info(args.symbol)
    elif args.command == "dividends":
        out = get_stock_dividends(args.symbol, args.period)
    else:
        ap.print_help()
        sys.exit(1)

    print(json.dumps(out, indent=2, default=str))


if __name__ == "__main__":
    main()
