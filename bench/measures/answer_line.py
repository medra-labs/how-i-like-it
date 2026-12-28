"""On which line the answer shows up."""

from measures import first_line, med

HEADER = "answer line"
ORDER = 30


def needs_grade(case):
    return "answer" not in case


def column(group):
    return med(first_line(r) for r in group["rows"])
