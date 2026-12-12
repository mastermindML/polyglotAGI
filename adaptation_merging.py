"""Bring code from two languages or frameworks together in one program."""
from algorithm_generation import write_code


def merge_languages(code1, code2, language, skill=None, target="universal"):
    """One program in `language` that does what both pieces do, as a Result."""
    return write_code(f"One program that does what both of these do.\n\nFirst:\n{code1}\n\nSecond:\n{code2}", language, skill, target=target)
