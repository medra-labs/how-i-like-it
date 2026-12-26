"""Answers where no line answers the request."""

from measures import first_line

HEADER = "no answer line"
ORDER = 40


def needs_grade(case):
    return "answer" not in case


def column(group):
    return str(sum(first_line(r) is None for r in group["rows"]))
