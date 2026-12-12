"""What each language needs: a file name, a command that checks code without running it, and a sample (languages.json)."""
import json
import shutil
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

from model import ask

LANGUAGES = json.loads((Path(__file__).parent / "languages.json").read_text(encoding="utf-8"))
NAMES = {alias: name for name, row in LANGUAGES.items() for alias in [name, *row.get("also", [])]}


def _run(code, row, path=None, others=None):
    path = path or row["file"]
    with tempfile.TemporaryDirectory() as folder:
        for name, text in {**(others or {}), path: code}.items():
            target = Path(folder) / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        command = [part.replace("{file}", path) for part in row["check"]]
        r = subprocess.run(command, cwd=folder, capture_output=True, text=True, errors="replace", timeout=60,
                           stdin=subprocess.DEVNULL)
    return r.returncode == 0, (r.stderr or r.stdout).strip()[:3000]


@lru_cache(maxsize=None)
def checker(name):
    """Why this machine cannot check the language, or "" when it can. A checker must accept its own sample first."""
    row = LANGUAGES.get(name)
    if row is None:
        return "there is no checker for it in languages.json"
    tool = row["check"][0]
    if not shutil.which(tool):
        return f"{tool} is not installed"
    try:
        return "" if _run(row["sample"], row)[0] else f"{tool} is installed but does not work"
    except (OSError, subprocess.TimeoutExpired):
        return f"{tool} does not respond"


def check(code, language, path=None, others=None):
    """(passed, message). passed is None when this machine cannot check the language.

    `path` and `others` ({path: text}) place the code among the files it refers to.
    """
    name = NAMES.get(language.strip().lower(), "")
    problem = checker(name)
    if problem:
        return None, f"{language} was not checked: {problem}."
    try:
        passed, message = _run(code, LANGUAGES[name], path, others)
    except (OSError, subprocess.TimeoutExpired):
        return None, f"{language} was not checked: the checker took longer than a minute."
    return passed, "" if passed else message


def understand_language_syntax(code_snippet, language):
    """An explanation of the snippet's syntax."""
    return ask(f"Explain the syntax of this {language} code:\n\n{code_snippet}")
