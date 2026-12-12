"""Turn a rough idea into a clear request."""
from model import ask


def generate_initial_prompt(problem_context):
    return ask(f"Write a clear prompt for a programming model about this. Answer with the prompt only.\n\n{problem_context}")


def refine_prompt(initial_prompt):
    return ask(f"Make this prompt more specific: inputs, outputs, limits, edge cases. Answer with the prompt only.\n\n{initial_prompt}")
