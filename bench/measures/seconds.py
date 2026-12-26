"""Median time of one answer."""

from measures import med

HEADER = "seconds"
ORDER = 70


def column(group):
    return med(r["seconds"] for r in group["rows"])
