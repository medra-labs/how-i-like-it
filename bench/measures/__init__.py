"""Measures, one file each. Add or delete a file in this folder to add or remove one.

A measure module has:
  HEADER            column title
  ORDER             position in the table
  column(group)     text of the cell for one agent and style
  needs_grade(case) optional, True when the judge has to read this case first

`group` is {"rows": [{"case", "text", "seconds", "grade"}], "points": float or None}.
"""

import re
from statistics import median

import core


def installed():
    off = core.config()["disabled_measures"]
    found = core.pieces(__name__, __path__)
    return sorted((m for name, m in found.items() if name not in off), key=lambda m: m.ORDER)


def lines(text):
    return [l for l in text.splitlines() if l.strip() and not l.strip().startswith("```")]


def count_words(text):
    return len(re.findall(r"\S*\w\S*", text))


def med(values):
    values = [v for v in values if v is not None]
    return "-" if not values else f"{median(values):g}"


def first_line(row):
    """Number of the first line that answers: the case regex, or else the judge's reading."""
    case = row["case"]
    if "answer" not in case:
        return (row["grade"] or {}).get("answer_line")
    for number, line in enumerate(lines(row["text"]), 1):
        if re.search(case["answer"], line, re.I):
            return number
    return None
