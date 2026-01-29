#!/usr/bin/env python3
"""
Web app for Ollama chat + stock tools. Run on localhost.
  python app.py
  Open http://localhost:5000
"""

from __future__ import annotations

import os
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request, send_from_directory

app = Flask(__name__)
REACT_DIST = Path(__file__).resolve().parent / "frontend" / "dist"
USE_REACT = REACT_DIST.is_dir()

# Optional: avoid importing ollama/stock deps until routes are hit
def _ollama_chat(model: str, prompt: str) -> str:
    from query_ollama import chat
    return chat(model=model, prompt=prompt)


def _ollama_list_models() -> list:
    from query_ollama import list_models
    return list_models()


def _stock_price(symbol: str):
    from stock_tools import get_stock_price
    return get_stock_price(symbol)


def _stock_info(symbol: str):
    from stock_tools import get_stock_info
    return get_stock_info(symbol)


def _stock_history(symbol: str, period: str = "1mo"):
    from stock_tools import get_stock_history
    return get_stock_history(symbol, period)


def _stock_dividends(symbol: str, period: str = "1y"):
    from stock_tools import get_stock_dividends
    return get_stock_dividends(symbol, period)


INDEX_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Stocks POC – Ollama &amp; yfinance</title>
  <style>
    :root { --bg: #0f0f12; --card: #18181c; --muted: #71717a; --accent: #a78bfa; --green: #22c55e; }
    * { box-sizing: border-box; }
    body { font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: #e4e4e7; margin: 0; padding: 1.5rem; min-height: 100vh; }
    h1 { font-size: 1.25rem; font-weight: 600; margin: 0 0 1rem; color: #fafafa; }
    .grid { display: grid; gap: 1rem; max-width: 900px; }
    @media (min-width: 700px) { .grid { grid-template-columns: 1fr 1fr; } }
    .card { background: var(--card); border-radius: 10px; padding: 1rem 1.25rem; border: 1px solid #27272a; }
    label { display: block; font-size: 0.8rem; color: var(--muted); margin-bottom: 0.35rem; }
    input, select, textarea { width: 100%; background: #27272a; border: 1px solid #3f3f46; border-radius: 6px; padding: 0.5rem 0.75rem; color: #fafafa; font-size: 0.9rem; }
    textarea { min-height: 80px; resize: vertical; }
    button { background: var(--accent); color: #0f0f12; border: none; border-radius: 6px; padding: 0.5rem 1rem; font-weight: 600; cursor: pointer; margin-top: 0.5rem; }
    button:hover { filter: brightness(1.1); }
    .out { margin-top: 0.75rem; font-size: 0.85rem; white-space: pre-wrap; word-break: break-word; background: #27272a; padding: 0.75rem; border-radius: 6px; max-height: 200px; overflow-y: auto; }
    .out.err { color: #f87171; }
    .out.ok { color: var(--green); }
  </style>
</head>
<body>
  <h1>Stocks POC – Ollama &amp; yfinance</h1>
  <div class="grid">
    <div class="card">
      <h2 style="font-size:1rem; margin:0 0 0.75rem;">Ollama chat</h2>
      <label>Model</label>
      <input id="chat-model" value="qwen3:1.7b" placeholder="e.g. qwen3:1.7b" />
      <label style="margin-top:0.5rem">Prompt</label>
      <textarea id="chat-prompt" placeholder="Say hello in one short sentence.">Say hello in one short sentence.</textarea>
      <button id="chat-btn">Send</button>
      <div id="chat-out" class="out" style="display:none;"></div>
    </div>
    <div class="card">
      <h2 style="font-size:1rem; margin:0 0 0.75rem;">Stock lookup</h2>
      <label>Symbol</label>
      <input id="stock-symbol" placeholder="e.g. AAPL, MSFT" />
      <label style="margin-top:0.5rem">Action</label>
      <select id="stock-action">
        <option value="price">Price</option>
        <option value="info">Info</option>
        <option value="history">History</option>
        <option value="dividends">Dividends</option>
      </select>
      <div id="history-opts" style="margin-top:0.5rem; display:none;">
        <label>Period</label>
        <input id="stock-period" value="1mo" placeholder="1d, 5d, 1mo, 1y" />
      </div>
      <button id="stock-btn">Fetch</button>
      <div id="stock-out" class="out" style="display:none;"></div>
    </div>
  </div>
  <script>
    const chatModel = document.getElementById('chat-model');
    const chatPrompt = document.getElementById('chat-prompt');
    const chatBtn = document.getElementById('chat-btn');
    const chatOut = document.getElementById('chat-out');
    const stockSymbol = document.getElementById('stock-symbol');
    const stockAction = document.getElementById('stock-action');
    const stockPeriod = document.getElementById('stock-period');
    const historyOpts = document.getElementById('history-opts');
    const stockBtn = document.getElementById('stock-btn');
    const stockOut = document.getElementById('stock-out');

    stockAction.addEventListener('change', () => { historyOpts.style.display = stockAction.value === 'history' || stockAction.value === 'dividends' ? 'block' : 'none'; });

    function show(el, text, isErr) {
      el.style.display = 'block';
      el.textContent = text;
      el.classList.toggle('err', !!isErr);
      el.classList.toggle('ok', !isErr);
    }

    chatBtn.addEventListener('click', async () => {
      chatBtn.disabled = true;
      chatOut.style.display = 'none';
      try {
        const r = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ model: chatModel.value.trim(), prompt: chatPrompt.value.trim() })
        });
        const j = await r.json();
        if (!r.ok) { show(chatOut, j.error || 'Request failed', true); return; }
        show(chatOut, j.reply || '', false);
      } catch (e) { show(chatOut, String(e), true); }
      finally { chatBtn.disabled = false; }
    });

    stockBtn.addEventListener('click', async () => {
      stockBtn.disabled = true;
      stockOut.style.display = 'none';
      const action = stockAction.value;
      const symbol = stockSymbol.value.trim();
      if (!symbol) { show(stockOut, 'Enter a symbol', true); stockBtn.disabled = false; return; }
      let url = '/api/stock/' + action + '?symbol=' + encodeURIComponent(symbol);
      if (action === 'history' || action === 'dividends') url += '&period=' + encodeURIComponent(stockPeriod.value || '1mo');
      try {
        const r = await fetch(url);
        const j = await r.json();
        if (!r.ok) { show(stockOut, j.error || 'Request failed', true); return; }
        show(stockOut, JSON.stringify(j, null, 2), false);
      } catch (e) { show(stockOut, String(e), true); }
      finally { stockBtn.disabled = false; }
    });
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    if USE_REACT:
        return send_from_directory(REACT_DIST, "index.html")
    return render_template_string(INDEX_HTML)


@app.route("/assets/<path:path>")
def react_assets(path: str):
    if not USE_REACT:
        return "", 404
    return send_from_directory(REACT_DIST / "assets", path)


@app.route("/vite.svg")
def react_favicon():
    if not USE_REACT:
        return "", 404
    return send_from_directory(REACT_DIST, "vite.svg")


@app.route("/api/chat", methods=["POST"])
def api_chat():
    try:
        data = request.get_json() or {}
        model = (data.get("model") or "qwen3:1.7b").strip()
        prompt = (data.get("prompt") or "").strip()
        if not prompt:
            return jsonify({"error": "prompt is required"}), 400
        reply = _ollama_chat(model, prompt)
        return jsonify({"reply": reply})
    except SystemExit as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/models")
def api_models():
    try:
        models = _ollama_list_models()
        names = [m.get("name", "?") for m in models]
        return jsonify({"models": names})
    except SystemExit as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stock/price")
def api_stock_price():
    try:
        symbol = (request.args.get("symbol") or "").strip()
        if not symbol:
            return jsonify({"error": "symbol is required"}), 400
        return jsonify(_stock_price(symbol))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stock/info")
def api_stock_info():
    try:
        symbol = (request.args.get("symbol") or "").strip()
        if not symbol:
            return jsonify({"error": "symbol is required"}), 400
        return jsonify(_stock_info(symbol))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stock/history")
def api_stock_history():
    try:
        symbol = (request.args.get("symbol") or "").strip()
        if not symbol:
            return jsonify({"error": "symbol is required"}), 400
        period = (request.args.get("period") or "1mo").strip()
        return jsonify(_stock_history(symbol, period))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/stock/dividends")
def api_stock_dividends():
    try:
        symbol = (request.args.get("symbol") or "").strip()
        if not symbol:
            return jsonify({"error": "symbol is required"}), 400
        period = (request.args.get("period") or "1y").strip()
        return jsonify(_stock_dividends(symbol, period))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def main():
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")
    print(f"Stocks POC app: http://{host}:{port}")
    print(f"  React UI: {'on' if USE_REACT else 'off'} ({REACT_DIST})")
    app.run(host=host, port=port, debug=False)


if __name__ == "__main__":
    main()
