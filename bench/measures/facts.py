"""Whether everything in `must` is there, so short does not drop what matters."""

import re

HEADER = "all facts"
ORDER = 50


def needs_grade(case):
    return "checks" not in case


def complete(row):
    """True, False, or None when nobody has read it yet."""
    case = row["case"]
    if "checks" in case:
        return all(re.search(c, row["text"], re.I | re.S) for c in case["checks"])
    present = (row["grade"] or {}).get("present")
    return None if present is None else all(present)


def column(group):
    values = [v for v in map(complete, group["rows"]) if v is not None]
    return f"{sum(values)}/{len(values)}"
