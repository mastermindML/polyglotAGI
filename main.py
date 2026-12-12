"""polyglotAGI on the command line."""
import argparse
import json
import sys
from pathlib import Path

import environments
import mcp_server
import skills
import tool
from adaptation_merging import merge_languages
from agent import PolyglotAgent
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


def build(goal, skill, target, folder):
    """Run the agent and save what it wrote in a new folder."""
    folder = Path(folder)
    if folder.exists() and (not folder.is_dir() or any(folder.iterdir())):
        raise ValueError(f"{folder} already has something in it. Name a new folder.")
    r = PolyglotAgent(skill, target, on_step=lambda text: print(text, file=sys.stderr)).run(goal)
    for path, text in r["files"].items():
        (folder / path).parent.mkdir(parents=True, exist_ok=True)
        (folder / path).write_text(text, encoding="utf-8")
    if not r["files"]:
        raise ValueError(f"The agent wrote nothing. {r['stopped']}")
    for path in r["files"]:
        print(f"{folder / path}: {'accepted' if path in r['accepted'] else 'REJECTED' if path in r['rejected'] else 'not checked'}")
    for p in r["open_problems"]:
        print(f"Still open in {p['path']}: {p['problem']}")
    if r["missing"]:
        print(f"Not written: {', '.join(r['missing'])}")
    if r["stopped"]:
        print(f"Stopped early: {r['stopped']}")
    print(f"{'Finished' if r['finished'] else 'Not finished'} after {r['model_calls']} model calls. Nothing has been run: read it and test it.")
    return 0 if r["finished"] else 1


def main(argv=None):
    p = argparse.ArgumentParser(prog="polyglotAGI", description="Complete code in any language.")
    sub = p.add_subparsers(dest="do", required=True)
    c = sub.add_parser("write", help="write a program")
    c.add_argument("language")
    c.add_argument("task")
    c.add_argument("-o", "--out", help="save to this file")
    c.add_argument("--skill", choices=skills.names(), metavar="NAME", help="follow an industry's rules (see: skills)")
    c.add_argument("--target", choices=environments.TARGETS, default="universal", metavar="PLATFORM", help="where it must run (default: universal)")
    c.add_argument("--refine", action="store_true", help="make the task more specific first")
    c = sub.add_parser("merge", help="merge two source files into one program")
    c.add_argument("language")
    c.add_argument("files", nargs=2)
    c.add_argument("-o", "--out", help="save to this file")
    c.add_argument("--skill", choices=skills.names(), metavar="NAME", help="follow an industry's rules (see: skills)")
    c.add_argument("--target", choices=environments.TARGETS, default="universal", metavar="PLATFORM", help="where it must run (default: universal)")
    c = sub.add_parser("explain", help="explain a source file")
    c.add_argument("language")
    c.add_argument("file")
    c = sub.add_parser("solve", help="plan a larger problem")
    c.add_argument("domain")
    c.add_argument("problem")
    c = sub.add_parser("learn", help="summarize web pages into w3/")
    c.add_argument("urls", nargs="+")
    sub.add_parser("languages", help="list the languages this machine can check")
    c = sub.add_parser("agent", help="give the agent a goal; it writes a small project")
    c.add_argument("goal")
    c.add_argument("-o", "--out", required=True, help="a new folder for the files")
    c.add_argument("--skill", choices=skills.names(), metavar="NAME", help="follow an industry's rules (see: skills)")
    c.add_argument("--target", choices=environments.TARGETS, default="universal", metavar="PLATFORM", help="where it must run (default: universal)")
    c = sub.add_parser("tools", help="print the tool definitions for a model")
    c.add_argument("--style", choices=["mcp", "anthropic", "openai"], default="mcp")
    c.add_argument("--only", choices=["steps", "agent"], help="the single steps, or the agent as a tool")
    c = sub.add_parser("tool", help="call one tool; the arguments are JSON on standard input")
    c.add_argument("name", choices=list(tool.TOOLS))
    sub.add_parser("mcp", help="serve the tools to an MCP client")
    c = sub.add_parser("environments", help="list programming environments and combinations")
    c.add_argument("--language")
    c.add_argument("--target", choices=environments.TARGETS, default="universal", metavar="PLATFORM")
    c.add_argument("--page", action="store_true", help="print docs/ENVIRONMENTS.md")
    c = sub.add_parser("skills", help="list the industry skills, or show one")
    c.add_argument("name", nargs="?")
    a = p.parse_args(argv)
    load_env()
    try:
        if a.do == "write":
            return finish(write_code(refine_prompt(a.task) if a.refine else a.task, a.language, a.skill, target=a.target), a.out)
        if a.do == "merge":
            return finish(merge_languages(*(Path(f).read_text(encoding="utf-8") for f in a.files), a.language, a.skill, target=a.target), a.out)
        if a.do == "explain":
            print(understand_language_syntax(Path(a.file).read_text(encoding="utf-8"), a.language))
        elif a.do == "solve":
            print(solve_complex_problem(a.problem, a.domain))
        elif a.do == "learn":
            for url, summary in update_knowledge_base(a.urls).items():
                print(f"{url}\n{summary}\n")
        elif a.do == "agent":
            return build(a.goal, a.skill, a.target, a.out)
        elif a.do == "environments" and a.page:
            print(environments.page(), end="")
        elif a.do == "environments":
            found = environments.find(a.language, a.target)
            print(f"This machine: {found['machine']['system']} on {found['machine']['processor']}\n")
            for e in found["environments"]:
                print(f"{e['name']:20} {e['state']:18} runs on {', '.join(e['runs_on'])}")
            for c in found["combinations"]:
                print(f"\n{c['name']}{' (ready here)' if c['ready_here'] else ''}\n  {', '.join(c['languages'])}: {' + '.join(c['environments'])}")
        elif a.do == "tools":
            print(json.dumps(tool.definitions(a.style, {"steps": tool.STEPS, "agent": tool.AGENT}.get(a.only)), indent=2))
        elif a.do == "tool":
            print(json.dumps(tool.call(a.name, json.loads(sys.stdin.read() or "{}")), ensure_ascii=False))
        elif a.do == "mcp":
            mcp_server.serve()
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
