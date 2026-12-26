"""Median length in words."""

from measures import count_words, med

HEADER = "words"
ORDER = 20


def column(group):
    return med(count_words(r["text"]) for r in group["rows"])
