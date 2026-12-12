"""Skills: docs/skills/*.md, each a group of languages by industry and the rules its code must follow."""
from pathlib import Path

FOLDER = Path(__file__).parent / "docs" / "skills"


def names():
    return sorted(p.stem for p in FOLDER.glob("*.md"))


def load(name):
    """{"name", "description", "languages": [...], "text"}"""
    if name not in names():
        raise ValueError(f"There is no skill called {name}. Choose from: {', '.join(names())}.")
    _, head, text = (FOLDER / f"{name}.md").read_text(encoding="utf-8").split("---\n", 2)
    fields = dict(line.split(": ", 1) for line in head.strip().splitlines())
    return {**fields, "languages": fields["languages"].split(", "), "text": text.strip()}
