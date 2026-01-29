#!/usr/bin/env python3
"""
Query Ollama models running locally. Uses only stdlib (no pip install).
Ensure Ollama is running (ollama serve) and you've pulled a model (e.g. ollama pull qwen).
"""

import json
import urllib.error
import urllib.request


OLLAMA_BASE = "http://localhost:11434"
DEFAULT_MODEL = "qwen3:1.7b"


def chat(model: str, prompt: str, stream: bool = False) -> str:
    """Send a user message to the model and return the assistant reply."""
    url = f"{OLLAMA_BASE}/api/chat"
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": stream,
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise SystemExit(
                f"Model '{model}' not found. Run with --list to see available models,\n"
                f"then use -m <model> (e.g. -m qwen3:1.7b)."
            ) from e
        raise SystemExit(f"Ollama API error: HTTP {e.code} – {e.reason}") from e
    except urllib.error.URLError as e:
        raise SystemExit(
            "Cannot reach Ollama. Is it running? Install from https://ollama.com and\n"
            "start the app (or run 'ollama serve' if the CLI is on PATH).\n"
            f"Error: {e}"
        ) from e

    msg = data.get("message")
    if not msg:
        raise SystemExit(f"Unexpected response: {data}")
    return msg.get("content", "").strip()


def list_models() -> list[dict]:
    """Return list of available models from Ollama."""
    url = f"{OLLAMA_BASE}/api/tags"
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Ollama API error: HTTP {e.code} – {e.reason}") from e
    except urllib.error.URLError as e:
        raise SystemExit(
            "Cannot reach Ollama. Is it running? Install from https://ollama.com and\n"
            "start the app (or run 'ollama serve' if the CLI is on PATH).\n"
            f"Error: {e}"
        ) from e
    return data.get("models", [])


if __name__ == "__main__":
    import argparse
    import sys

    ap = argparse.ArgumentParser(description="Query a local Ollama model")
    ap.add_argument(
        "-m", "--model",
        default=DEFAULT_MODEL,
        help=f"Model name (default: {DEFAULT_MODEL})",
    )
    ap.add_argument(
        "-p", "--prompt",
        default="Say hello in one short sentence.",
        help="User prompt to send",
    )
    ap.add_argument(
        "--list",
        action="store_true",
        help="List available models and exit",
    )
    args = ap.parse_args()

    if args.list:
        models = list_models()
        if not models:
            print("No models found. Pull a model via the Ollama app or: ollama pull qwen")
        else:
            for m in models:
                name = m.get("name", "?")
                print(name)
        sys.exit(0)

    print(f"Model: {args.model}\nPrompt: {args.prompt}\n")
    reply = chat(args.model, args.prompt)
    print("Reply:\n" + reply)
