"""Builds the self-contained page where a person picks between two answers blind."""

import json
from pathlib import Path

import core

TEMPLATE = Path(__file__).with_name("page.html")


def build(cases, styles, answers, path):
    data = {
        "cases": {c["id"]: {"lang": c["lang"], "history": c["history"], "prompt": c["prompt"]}
                  for c in cases},
        "arms": [s["id"] for s in styles],
        "labels": {s["id"]: s.get("label", s["id"]) for s in styles},
        "round": core.config()["page_round"],
        "answers": [{"agent": a, "arm": r, "case": c, "text": d["text"]}
                    for (a, r, c), d in sorted(answers.items())],
    }
    # "<" is escaped so no answer can close the script element.
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(TEMPLATE.read_text().replace("__DATA__", blob))
    return path
