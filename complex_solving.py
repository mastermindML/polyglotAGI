"""Split a larger problem into steps before writing any code."""
from model import ask


def solve_complex_problem(problem_statement, domain):
    """A numbered plan with the assumptions it rests on."""
    return ask(f"Problem in {domain}: {problem_statement}\n\nList what you assume, then solve it in numbered steps. "
               "Say which steps need code and in which language.")
