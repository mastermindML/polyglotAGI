"""Programming environments, combinations of them, and the platform this program runs on (environments.json).

The preference is global and universal: choose what runs on the most platforms and serves people everywhere,
unless the caller names one platform.
"""
import json
import platform
import shutil
from pathlib import Path

DATA = json.loads((Path(__file__).parent / "environments.json").read_text(encoding="utf-8"))
ENVIRONMENTS, COMBINATIONS = DATA["environments"], DATA["combinations"]
TARGETS = ["universal", *sorted({p for e in ENVIRONMENTS.values() for p in e["runs_on"]})]
GLOBAL = """Write for people everywhere: UTF-8 text, times stored in UTC and shown in local time, dates, numbers and currencies formatted for the reader's locale, and messages kept together so that they can be translated."""
UNIVERSAL = """Write for every platform: prefer open standards and the standard library, build paths with the language's path functions, do not assume one operating system, shell, processor or screen size, and keep anything that needs one platform in one named place."""
ONE = """Write for {target}. Use what is normal there, and keep the parts tied to it in one named place."""


def here():
    """This machine, as far as the code it writes needs to know."""
    system = {"Darwin": "macos"}.get(platform.system(), platform.system().lower())
    return {"system": system, "processor": platform.machine().lower()}


def reach(name):
    """Sort key: the widest reach first."""
    e = ENVIRONMENTS[name]
    return -len(e["runs_on"]), -len(e["develop_on"])


def state(name):
    """Whether this machine can use it. "found" means the command exists; it has not been tried."""
    e = ENVIRONMENTS[name]
    if here()["system"] not in e["develop_on"]:
        return "needs " + " or ".join(e["develop_on"])
    if e["tool"] is None:
        return "not looked for"             # it is installed per project, or has no command to look for
    if not e["tool"]:
        return "nothing to install"
    return "found" if shutil.which(e["tool"]) else f"needs {e['tool']}"


def rules(target="universal"):
    if target not in TARGETS:
        raise ValueError(f"There is no target called {target}. Choose from: {', '.join(TARGETS)}.")
    return (UNIVERSAL if target == "universal" else ONE.format(target=target)) + "\n" + GLOBAL


def find(language=None, target="universal"):
    """Environments and combinations that fit, the widest reach first."""
    rules(target)
    wanted = (language or "").lower()
    fits = lambda row: not wanted or wanted in [x.lower() for x in row["languages"]]
    serves = lambda name: target == "universal" or target in ENVIRONMENTS[name]["runs_on"]
    names = sorted((n for n, e in ENVIRONMENTS.items() if fits(e) and serves(n)), key=reach)
    return {"machine": here(), "target": target,
            "environments": [{"name": n, "state": state(n), **ENVIRONMENTS[n]} for n in names],
            "combinations": [{"name": n, "ready_here": all(state(x) in ("found", "nothing to install") for x in c["environments"]), **c}
                             for n, c in COMBINATIONS.items() if fits(c) and any(map(serves, c["environments"]))]}


def summary(target="universal"):
    """What a planner should know, in a few lines."""
    m = here()
    ready = [n for n in sorted(ENVIRONMENTS, key=reach) if state(n) == "found"]
    return (f"{rules(target)}\nThis machine is {m['system']} on {m['processor']}. Environments found on it, widest reach first: "
            f"{', '.join(ready) or 'none'}. Prefer one of these when it serves the goal and the target equally well.")


def page():
    """docs/ENVIRONMENTS.md, so that the page cannot drift from the data."""
    rows = "\n".join(f"| {n} | {', '.join(e['languages'])} | {', '.join(e['develop_on'])} | {', '.join(e['runs_on'])} | {e['use']} |"
                     for n, e in sorted(ENVIRONMENTS.items(), key=lambda x: (reach(x[0]), x[0].lower())))
    mixes = "\n".join(f"| {n} | {', '.join(c['languages'])} | {' + '.join(c['environments'])} |" for n, c in COMBINATIONS.items())
    return f"""# Environments and combinations

A language needs somewhere to run. polyglotAGI knows {len(ENVIRONMENTS)} programming environments and {len(COMBINATIONS)} combinations that work well together, and it looks at the machine it runs on to see which are there.

```bash
python3 main.py environments                      # everything, with what this machine has
python3 main.py environments --language Rust
python3 main.py write Python "Rename photos by date" --target windows
```

## Global and universal first

Unless you name a target, the code is written for every platform and for people everywhere.

**Universal.** {UNIVERSAL}

**Global.** {GLOBAL}

Name a target, and the code may use what is normal there: {', '.join(TARGETS[1:])}.

## Environments

Sorted by reach: what runs in the most places comes first.

| Environment | Languages | Develop on | Runs on | Used for |
|---|---|---|---|---|
{rows}

## Combinations

| For | Languages | Environments |
|---|---|---|
{mixes}

"Found" means the command exists on this machine. It has not been tried. The lists are a starting point: a language or environment that is missing here can still be asked for by name.

This page is made from `environments.json` by `python3 main.py environments --page`. Change the data, then make the page again.
"""
