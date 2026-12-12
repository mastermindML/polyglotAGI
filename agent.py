"""The agent: give it a goal, get back a small project of several files.

Belief     what it was told, what it assumes, and what the checkers said
Desire     the goal, and the conditions that mean it is done
Intention  the files it plans to write, in order

It plans, writes each file, checks it among the others, reads the whole again against the goal, and repairs once.
It never runs the code, never touches the disk, and says what stayed unchecked or unsolved.
"""
import json
import re

import environments
import model
import skills
from algorithm_generation import write_code

PATH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*(/[A-Za-z0-9_][A-Za-z0-9_.-]*)*")
PLAN = """Plan a small software project for this goal:

{goal}

{where}

Answer with one JSON object and nothing else:
{{"assumptions": ["what you take for granted"],
 "done_when": ["a condition someone can check by reading or testing"],
 "files": [{{"path": "relative/path", "language": "its language", "purpose": "what it must contain"}}]}}

Use at most {limit} files, and as few as the goal needs. Put a file after the files it depends on. Include a test file."""
REVIEW = """Goal:
{goal}

It is done when:
{done}

The files:
{files}

Read the code against the goal and look for real faults: wrong results, names that do not match between files, conditions not met.
Answer with one JSON object and nothing else. An empty list means you found none:
{{"problems": [{{"path": "one of the files", "problem": "what is wrong and what it should do"}}]}}"""


class OutOfCalls(RuntimeError):
    pass


def read_json(answer):
    start, end = answer.find("{"), answer.rfind("}")
    try:
        value = json.loads(answer[start:end + 1])
    except ValueError:
        raise ValueError("the answer is not one JSON object")
    if not isinstance(value, dict):
        raise ValueError("the answer is not one JSON object")
    return value


def texts(value):
    return [str(v)[:500] for v in value][:12] if isinstance(value, list) else []


def show(files):
    return "\n\n".join(f"--- {path}\n{text}" for path, text in files.items())


class PolyglotAgent:
    def __init__(self, skill=None, target="universal", max_files=8, max_calls=40, on_step=None):
        self.skill, self.max_files, self.max_calls = skill, max_files, max_calls
        self.on_step = on_step or (lambda text: None)
        self.target, self.where = target, environments.summary(target)
        self.calls = 0
        if skill:
            skills.load(skill)                  # an unknown skill fails before any work

    def ask(self, prompt, system=""):
        if self.calls >= self.max_calls:
            raise OutOfCalls(f"It stopped at its limit of {self.max_calls} model calls.")
        self.calls += 1
        return model.ask(prompt, system)

    def ask_json(self, prompt, read):
        """Ask, read, and ask once more with the reason when the answer cannot be used."""
        try:
            return read(read_json(self.ask(prompt)))
        except ValueError as e:
            return read(read_json(self.ask(f"{prompt}\n\nYour last answer could not be used: {e}.")))

    def read_plan(self, plan):
        files, seen = [], set()
        for f in plan.get("files") if isinstance(plan.get("files"), list) else []:
            path = str(f.get("path", "")) if isinstance(f, dict) else ""
            if not PATH.fullmatch(path) or len(path) > 120:
                raise ValueError(f"'{path[:60]}' is not a plain relative path")
            if path.lower() in seen or any(path.lower().startswith(s + "/") or s.startswith(path.lower() + "/") for s in seen):
                raise ValueError(f"'{path}' clashes with another file")
            seen.add(path.lower())
            files.append({"path": path, "language": str(f.get("language", ""))[:40] or "text", "purpose": str(f.get("purpose", ""))[:1000]})
        if not 1 <= len(files) <= self.max_files:
            raise ValueError(f"it must name between 1 and {self.max_files} files")
        return {"assumptions": texts(plan.get("assumptions")), "done_when": texts(plan.get("done_when")), "files": files}

    def read_review(self, answer):
        if not isinstance(answer.get("problems"), list):
            raise ValueError("'problems' is missing")
        return [{"path": p["path"], "problem": str(p.get("problem", ""))[:1000]} for p in answer["problems"]
                if isinstance(p, dict) and p.get("path") in self.files]

    def write(self, step, extra=""):
        path, others = step["path"], {p: t for p, t in self.files.items() if p != step["path"]}
        task = (f"The file {path}, part of a project with this goal:\n{self.goal}\n\nThis file: {step['purpose']}\n\n"
                f"All planned files: {', '.join(s['path'] for s in self.plan['files'])}"
                + (f"\n\nFiles already written:\n{show(others)}" if others else "") + extra)
        r = write_code(task, step["language"], self.skill, path=path, others=others, ask=self.ask, target=self.target)
        if path in self.files and r.checked is False:
            return False                        # a broken repair does not replace a file that was better
        self.files[path] = r.code
        self.checks[path] = {"checked": r.checked, "message": r.message}
        return True

    def run(self, goal):
        self.goal, self.files, self.checks = goal, {}, {}
        self.plan = {"assumptions": [], "done_when": [], "files": []}
        problems, reviewed, stopped = [], False, ""
        try:
            self.on_step("Planning")
            self.plan = self.ask_json(PLAN.format(goal=goal, where=self.where, limit=self.max_files), self.read_plan)
            for step in self.plan["files"]:
                self.on_step(f"Writing {step['path']}")
                self.write(step)
            self.on_step("Reading it all against the goal")
            problems = self.review()
            reviewed = True
            if problems:
                for step in self.plan["files"]:
                    mine = [p["problem"] for p in problems if p["path"] == step["path"]]
                    if mine:
                        self.on_step(f"Repairing {step['path']}")
                        self.write(step, f"\n\nThe current version:\n{self.files[step['path']]}\n\nCorrect these faults:\n- " + "\n- ".join(mine))
                        reviewed = False
                self.recheck()
                self.on_step("Reading the repaired version")
                problems = self.review()
                reviewed = True
        except (OutOfCalls, model.ModelError, ValueError) as e:
            stopped = str(e)
        return self.report(problems, reviewed, stopped)

    def review(self):
        done = "\n".join(f"- {d}" for d in self.plan["done_when"]) or "- the goal is met"
        return self.ask_json(REVIEW.format(goal=self.goal, done=done, files=show(self.files)), self.read_review)

    def recheck(self):
        """A repair in one file can break another."""
        from algorithm_generation import review
        for step in self.plan["files"]:
            path = step["path"]
            passed, message = review(self.files[path], step["language"], path, {p: t for p, t in self.files.items() if p != path})
            self.checks[path] = {"checked": passed, "message": message}

    def report(self, problems, reviewed, stopped):
        of = lambda state: [p for p, c in self.checks.items() if c["checked"] is state]
        missing = [s["path"] for s in self.plan["files"] if s["path"] not in self.files]
        finished = bool(self.files) and reviewed and not (missing or of(False) or problems or stopped)
        return {"finished": finished, "stopped": stopped, "files": self.files,
                "accepted": of(True), "not_checked": of(None), "rejected": {p: self.checks[p]["message"] for p in of(False)},
                "missing": missing, "open_problems": problems, "model_calls": self.calls, "code_was_run": False,
                "bdi": {"belief": {"machine": environments.here(), "target": self.target, "assumptions": self.plan["assumptions"], "checks": self.checks},
                        "desire": {"goal": self.goal, "done_when": self.plan["done_when"]},
                        "intention": self.plan["files"]}}
