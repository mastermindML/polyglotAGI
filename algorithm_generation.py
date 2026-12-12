"""Write complete code in any language, check it, and have the model repair what the checker rejects."""
import re
from dataclasses import dataclass
from typing import Optional

import skills
from language_proficiency import check
from model import ask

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


def extract(answer):
    """The longest fenced block, or the whole answer when there is none."""
    blocks = re.findall(r"^```[^\n]*\n(.*?)^```", answer, re.S | re.M)
    return (max(blocks, key=len) if blocks else answer).strip() + "\n"


def review(code, language):
    gap = UNFINISHED.search(code)
    return (False, f"The code is unfinished: it contains '{gap.group(0)}'.") if gap else check(code, language)


def write_code(task, language, skill=None, attempts=3):
    system = SYSTEM + (f"\n\nFollow these rules of the field:\n\n{skills.load(skill)['text']}" if skill else "")
    prompt = f"Write this in {language}:\n\n{task}"
    for n in range(1, attempts + 1):
        code = extract(ask(prompt, system))
        passed, message = review(code, language)
        if passed is not False:
            break
        prompt = (f"Write this in {language}:\n\n{task}\n\nThis attempt was rejected:\n\n```\n{code}```\n\n"
                  f"The reason:\n{message}\n\nSend the whole corrected file.")
    return Result(code, language, passed, message, n)


def generate_algorithm(problem_statement, language, skill=None):
    """An efficient algorithm for the problem, as a Result."""
    return write_code(f"An efficient algorithm for this problem. State its time and memory cost in a comment.\n{problem_statement}",
                      language, skill)
