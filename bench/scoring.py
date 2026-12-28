"""Pairs, points and the Markdown table."""

import itertools


def pairs(arm_ids):
    return list(itertools.combinations(arm_ids, 2))


def scores(verdicts, arm_ids):
    """verdicts: [(arm_a, arm_b, 'a'|'b'|'tie')]. Share of points per arm, ties count half."""
    points = {a: 0.0 for a in arm_ids}
    played = {a: 0 for a in arm_ids}
    for a, b, winner in verdicts:
        played[a] += 1
        played[b] += 1
        points[a] += {"a": 1, "b": 0, "tie": 0.5}[winner]
        points[b] += {"a": 0, "b": 1, "tie": 0.5}[winner]
    return {a: (points[a] / played[a] if played[a] else None) for a in arm_ids}


def table(rows, header):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)
