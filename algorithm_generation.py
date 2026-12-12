"""Write complete code in any language, check it, and have the model repair what the checker rejects."""
import re
from dataclasses import dataclass
from typing import Optional

import environments
import model
import skills
from language_proficiency import check

SYSTEM = ("You write complete programs. No placeholders, no TODO, nothing left out. "
          "Answer with one fenced code block that holds the whole file, and nothing else.")
UNFINISHED = re.compile(r"\b(TODO|FIXME)\b|rest of (the|your) code|your code here|implementation goes here|NotImplementedError", re.I)


@dataclass
class Result:
    code: str
    language: str
    checked: Optional[bool]     # True passed, False failed, None could not be checked
    message: str
    attempts: int


def extract(answer, language=""):
    """The longest fenced block, or the whole answer when there is none."""
    if language.lower() in ("markdown", "md"):              # its own fences belong to the file
        outer = re.fullmatch(r"\s*```(?:markdown|md)\n(.*)\n```\s*", answer, re.S)
        return (outer.group(1) if outer else answer).strip() + "\n"
    blocks = re.findall(r"^```[^\n]*\n(.*?)^```", answer, re.S | re.M)
    return (max(blocks, key=len) if blocks else answer).strip() + "\n"


def review(code, language, path=None, others=None):
    gap = UNFINISHED.search(code)
    return (False, f"The code is unfinished: it contains '{gap.group(0)}'.") if gap else check(code, language, path, others)


def write_code(task, language, skill=None, attempts=3, path=None, others=None, ask=None, target="universal"):
    """The whole file as a Result. `ask` lets a caller count or replace the model calls."""
    send = ask or model.ask
    system = SYSTEM + "\n\n" + environments.rules(target) + (f"\n\nFollow these rules of the field:\n\n{skills.load(skill)['text']}" if skill else "")
    prompt = f"Write this in {language}:\n\n{task}"
    for n in range(1, attempts + 1):
        code = extract(send(prompt, system), language)
        passed, message = review(code, language, path, others)
        if passed is not False:
            break
        prompt = (f"Write this in {language}:\n\n{task}\n\nThis attempt was rejected:\n\n```\n{code}```\n\n"
                  f"The reason:\n{message}\n\nSend the whole corrected file.")
    return Result(code, language, passed, message, n)


def generate_algorithm(problem_statement, language, skill=None, target="universal"):
    """An efficient algorithm for the problem, as a Result."""
    return write_code(f"An efficient algorithm for this problem. State its time and memory cost in a comment.\n{problem_statement}",
                      language, skill, target=target)
