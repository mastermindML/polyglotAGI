"""polyglotAGI as tools another program or model can call.

A tool does one step and returns data. polyglot_agent is the agent as a tool: one call, a whole project back.
Nothing here writes files, runs the code it handles, or reads the web. The caller decides what to keep.
"""
from dataclasses import asdict

import environments
import skills
from adaptation_merging import merge_languages
from agent import PolyglotAgent
from algorithm_generation import write_code
from language_proficiency import LANGUAGES, check, checker, understand_language_syntax

TEXT = {"type": "string"}
LANGUAGE = {"type": "string", "description": "Any programming language, by its usual name"}
SKILL = {"type": "string", "enum": skills.names(), "description": "Follow the rules of this industry"}

TARGET = {"type": "string", "enum": environments.TARGETS,
          "description": "Where the code must run. The default, universal, means every platform"}


def _check(code, language):
    passed, message = check(code, language)
    return {"checked": passed, "message": message}


def _agent(goal, skill=None, target="universal", max_files=8, on_step=None):
    return PolyglotAgent(skill, target, max_files=max_files, on_step=on_step).run(goal)


def _skills(name=None):
    if name:
        return skills.load(name)
    return {"skills": [{k: s[k] for k in ("name", "description", "languages")} for s in map(skills.load, skills.names())]}


# name: (what it does, {parameter: schema}, required parameters, function)
STEPS = {
    "check_code": ("Check source code with the language's own compiler or parser, without running it. `checked` is true, false, or null "
                   "when this machine cannot check the language. True means valid syntax, not a correct program. Uses no model.",
                   {"code": TEXT, "language": LANGUAGE}, ["code", "language"], _check),
    "write_code": ("Write one complete source file. It is checked, and repaired up to twice if the checker rejects it.",
                   {"task": TEXT, "language": LANGUAGE, "skill": SKILL, "target": TARGET}, ["task", "language"],
                   lambda task, language, skill=None, target="universal": asdict(write_code(task, language, skill, target=target))),
    "merge_code": ("Write one program that does what two pieces of code do, in the language you name.",
                   {"code1": TEXT, "code2": TEXT, "language": LANGUAGE, "skill": SKILL, "target": TARGET}, ["code1", "code2", "language"],
                   lambda code1, code2, language, skill=None, target="universal":
                   asdict(merge_languages(code1, code2, language, skill, target))),
    "explain_code": ("Explain the syntax of a piece of code.", {"code": TEXT, "language": LANGUAGE}, ["code", "language"],
                     lambda code, language: {"explanation": understand_language_syntax(code, language)}),
    "list_languages": ("List the languages this machine can check, and what the others need. Uses no model.", {}, [],
                       lambda: {"languages": {n: checker(n) or "ready" for n in LANGUAGES}}),
    "find_environments": ("Find programming environments and proven combinations for a language or a platform, the most portable first, with "
                          "what this machine has. Uses no model.", {"language": LANGUAGE, "target": TARGET}, [], environments.find),
    "get_skill": ("List the industry skills, or read one: its languages and the rules its code must follow. Uses no model.",
                  {"name": SKILL}, [], _skills),
}
AGENT = {
    "polyglot_agent": ("Hand over a whole goal. The agent plans a small project, writes every file, checks each one among the others, reviews "
                       "the result against the goal and repairs it once. Takes minutes. Returns the files as data with what was accepted, not "
                       "checked, rejected and left open. It does not save or run anything.",
                       {"goal": TEXT, "skill": SKILL, "target": TARGET, "max_files": {"type": "integer", "minimum": 1, "maximum": 12}}, ["goal"], _agent),
}
TOOLS = {**STEPS, **AGENT}
MAX_TEXT = 100_000


def definitions(style="mcp", tools=None):
    """The same tools as MCP, Anthropic or OpenAI expect them."""
    out = []
    for name, (text, properties, required, _) in (tools or TOOLS).items():
        schema = {"type": "object", "properties": properties, "required": required, "additionalProperties": False}
        if style == "openai":
            out.append({"type": "function", "function": {"name": name, "description": text, "parameters": schema}})
        else:
            out.append({"name": name, "description": text, {"mcp": "inputSchema", "anthropic": "input_schema"}[style]: schema})
    return out


def call(name, arguments=None, on_step=None):
    """Run one tool. Raises ValueError when the call itself is wrong."""
    if name not in TOOLS:
        raise ValueError(f"There is no tool called {name}. Choose from: {', '.join(TOOLS)}.")
    _, properties, required, run = TOOLS[name]
    arguments = {} if arguments is None else arguments
    if not isinstance(arguments, dict):
        raise ValueError("The arguments must be a JSON object.")
    for key in required:
        if not arguments.get(key):
            raise ValueError(f"{name} needs {key}.")
    for key, value in arguments.items():
        rule = properties.get(key)
        if rule is None:
            raise ValueError(f"{name} does not take {key}.")
        if rule["type"] == "string" and (not isinstance(value, str) or len(value) > MAX_TEXT):
            raise ValueError(f"{key} must be text of at most {MAX_TEXT} characters.")
        if rule["type"] == "integer" and (type(value) is not int or not rule["minimum"] <= value <= rule["maximum"]):
            raise ValueError(f"{key} must be a whole number from {rule['minimum']} to {rule['maximum']}.")
        if "enum" in rule and value not in rule["enum"]:
            raise ValueError(f"{key} must be one of: {', '.join(rule['enum'])}.")
    return run(**arguments, **({"on_step": on_step} if name in AGENT else {}))
