"""polyglotAGI on the command line."""
import argparse
import sys
from pathlib import Path

import skills
from adaptation_merging import merge_languages
from algorithm_generation import write_code
from complex_solving import solve_complex_problem
from knowledge_integration import update_knowledge_base
from language_proficiency import LANGUAGES, checker, understand_language_syntax
from model import ModelError, load_env
from prompt_generation import refine_prompt


def finish(result, out):
    if out:
        Path(out).write_text(result.code, encoding="utf-8")
    else:
        print(result.code, end="")
    tries = f"{result.attempts} attempt{'s' if result.attempts > 1 else ''}"
    said = {True: f"The {result.language} checker accepted it after {tries}. It has not been run.",
            None: result.message,
            False: f"Still rejected after {tries}:\n{result.message}"}[result.checked]
    print(said, file=sys.stderr)
    return 1 if result.checked is False else 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="polyglotAGI", description="Complete code in any language.")
    sub = p.add_subparsers(dest="do", required=True)
    c = sub.add_parser("write", help="write a program")
    c.add_argument("language")
    c.add_argument("task")
    c.add_argument("-o", "--out", help="save to this file")
    c.add_argument("--skill", choices=skills.names(), metavar="NAME", help="follow an industry's rules (see: skills)")
    c.add_argument("--refine", action="store_true", help="make the task more specific first")
    c = sub.add_parser("merge", help="merge two source files into one program")
    c.add_argument("language")
    c.add_argument("files", nargs=2)
    c.add_argument("-o", "--out", help="save to this file")
    c.add_argument("--skill", choices=skills.names(), metavar="NAME", help="follow an industry's rules (see: skills)")
    c = sub.add_parser("explain", help="explain a source file")
    c.add_argument("language")
    c.add_argument("file")
    c = sub.add_parser("solve", help="plan a larger problem")
    c.add_argument("domain")
    c.add_argument("problem")
    c = sub.add_parser("learn", help="summarize web pages into w3/")
    c.add_argument("urls", nargs="+")
    sub.add_parser("languages", help="list the languages this machine can check")
    c = sub.add_parser("skills", help="list the industry skills, or show one")
    c.add_argument("name", nargs="?")
    a = p.parse_args(argv)
    load_env()
    try:
        if a.do == "write":
            return finish(write_code(refine_prompt(a.task) if a.refine else a.task, a.language, a.skill), a.out)
        if a.do == "merge":
            return finish(merge_languages(*(Path(f).read_text(encoding="utf-8") for f in a.files), a.language, a.skill), a.out)
        if a.do == "explain":
            print(understand_language_syntax(Path(a.file).read_text(encoding="utf-8"), a.language))
        elif a.do == "solve":
            print(solve_complex_problem(a.problem, a.domain))
        elif a.do == "learn":
            for url, summary in update_knowledge_base(a.urls).items():
                print(f"{url}\n{summary}\n")
        elif a.do == "skills" and a.name:
            print(skills.load(a.name)["text"])
        elif a.do == "skills":
            for s in map(skills.load, skills.names()):
                print(f"{s['name']:14} {s['description']}\n{'':14} {', '.join(s['languages'])}")
        else:
            for name in LANGUAGES:
                print(f"{name:12} {checker(name) or 'ready'}")
    except (ModelError, OSError, ValueError) as e:
        print(e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
