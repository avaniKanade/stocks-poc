# Ollama POC – local model access

Small Python script to query **Ollama** models (e.g. Qwen) running locally. No extra dependencies; uses only the standard library.

## Prerequisites

1. **Python 3.8+**, **pip**, and **venv** installed (standard at [python.org](https://www.python.org/)).
2. **Ollama** installed and running:
   - [ollama.com](https://ollama.com) → install
   - Start the server: `ollama serve` (often runs by default)
3. **A model pulled locally**, e.g.:
   ```bash
   ollama pull qwen
   ```

## Setup and run (recommended)

`setup_and_run.ps1` checks that Python, pip, and venv are installed, creates a `.venv` if needed, and then runs `query_ollama.py`:

```powershell
cd c:\pocs\stocks
.\setup_and_run.ps1
```

Any `query_ollama.py` options are passed through:

```powershell
.\setup_and_run.ps1 --list
.\setup_and_run.ps1 -p "Explain recursion in one sentence."
.\setup_and_run.ps1 -m qwen3:1.7b -p "Hello!"
```

**Check environment only** (no Ollama script run):

```powershell
.\setup_and_run.ps1 --check-only
```

## Run the script directly

If you already have a configured venv:

```powershell
.\.venv\Scripts\Activate.ps1
python query_ollama.py
python query_ollama.py -p "Explain recursion in one sentence."
python query_ollama.py --list
```

## query_ollama.py options

| Flag | Description |
|------|-------------|
| `-m`, `--model` | Model name (default: `qwen3:1.7b`) |
| `-p`, `--prompt` | User prompt |
| `--list` | List locally available models and exit |

Ollama must be running on `http://localhost:11434`.  
The first reply per model can be slow while it loads.

## Troubleshooting

- **"ollama" not recognized**  
  Install [Ollama](https://ollama.com). On Windows, the app often runs in the background without adding the CLI to PATH. The Python script talks to the app over `localhost:11434`, so you can use it as long as the Ollama app is running. To use `ollama serve` / `ollama pull` in a terminal, add the Ollama install folder to your PATH.

- **HTTP 404 when chatting**  
  The requested model isn’t installed. Run `query_ollama.py --list`, then use `-m <model>` with an exact name (e.g. `-m qwen3:1.7b`).

---

## Stock tools (yfinance)

Modular stock helpers in `stock_tools.py` (price, history, info, dividends). Each function is tool-call ready for use with Ollama tools or other agents. The CLI `stock_cli.py` exposes them.

**Install deps:** `pip install -r requirements.txt` (or `pip install yfinance`) in your venv.

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python stock_cli.py price AAPL
python stock_cli.py info MSFT
python stock_cli.py history GOOGL --period 1mo
python stock_cli.py dividends AAPL
```

| Command    | Description                                |
|------------|--------------------------------------------|
| `price`    | Current price, open, high, low, close      |
| `info`     | Company profile (sector, industry, cap)    |
| `history`  | OHLCV history (`--period`: 1d, 5d, 1mo…)   |
| `dividends`| Recent dividend history                    |

Use `run_tool(name, **kwargs)` and the `TOOLS` registry in `stock_tools` when wiring these as tools for an LLM.

---

## Web app (React + Flask)

A React UI for stock lookup is in `frontend/`. The Flask app serves it when the build exists.

**1. Build the React app**

```powershell
cd frontend
npm install
npm run build
cd ..
```

**2. Run the backend**

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt   # flask, yfinance
python app.py
```

**3. Open** [http://localhost:5000](http://localhost:5000)

You’ll see the Stocks UI: symbol search, price (+ sparkline), company info, history table, and dividends. The API is at `/api/stock/*`.

**Dev mode (optional):** Run Flask (`python app.py`) and Vite (`cd frontend && npm run dev`) separately. Use [http://localhost:5173](http://localhost:5173) for the React app; it proxies `/api` to port 5000.
