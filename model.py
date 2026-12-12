"""One way to ask a model. Works with any server that has an OpenAI-style /chat/completions route."""
import json
import os
import urllib.error
import urllib.request
from pathlib import Path


class ModelError(RuntimeError):
    """The message says what to do about it."""


def load_env(path=Path(__file__).parent / ".env"):
    """Read KEY=value lines. Variables that are already set win."""
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                key, eq, value = line.strip().partition("=")
                if eq and value and not key.startswith("#"):
                    os.environ.setdefault(key.strip(), value.strip().strip("'\""))
    except FileNotFoundError:
        pass


def ask(prompt, system=""):
    base = os.environ.get("POLYGLOT_BASE_URL", "http://127.0.0.1:11434/v1").rstrip("/")
    name, key = os.environ.get("POLYGLOT_MODEL"), os.environ.get("POLYGLOT_API_KEY")
    if not name:
        raise ModelError("Set POLYGLOT_MODEL to the name of a model your server has.")
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    request = urllib.request.Request(
        base + "/chat/completions",
        json.dumps({"model": name, "messages": messages, "max_tokens": int(os.environ.get("POLYGLOT_MAX_TOKENS", "8000"))}).encode(),
        {"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})})
    try:
        with urllib.request.urlopen(request, timeout=600) as r:
            choice = json.load(r)["choices"][0]
    except urllib.error.HTTPError as e:
        raise ModelError(f"The model server answered {e.code}: {e.read(300).decode(errors='replace')}") from e
    except OSError as e:
        raise ModelError(f"No model server at {base}: {e}") from e
    except (ValueError, KeyError, IndexError, TypeError) as e:
        raise ModelError("The model server sent an answer this program cannot read.") from e
    text = (choice.get("message") or {}).get("content") or ""
    if choice.get("finish_reason") == "length":
        raise ModelError("The model ran out of room before it finished. Ask for something smaller or raise POLYGLOT_MAX_TOKENS.")
    if not text.strip():
        raise ModelError("The model sent an empty answer.")
    return text
