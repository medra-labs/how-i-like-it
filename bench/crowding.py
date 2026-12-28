#!/usr/bin/env python3
"""How many wishes can a file hold before agents stop following them?

  crowding.py run [--agent haiku]    twelve questions with every size and form
  crowding.py report                 the table

The same six wishes are counted in every file. The rest only make it longer. "lines" has one wish in each line and
"packed" has four. The bar is in docs/research/9-following.md.
"""

import argparse
import json
import random
import re

import core
import following
import scoring

FORMS = {"lines": 1, "packed": 4}


def plan():
    return json.loads((core.BENCH / "crowding.json").read_text())


def broken(check, text):
    body = following.prose(text).strip()
    if check == "exclamation":
        return "!" in body
    if check == "summary":
        return not re.match(r"[\W_]*in short\b", body, re.I)
    if check == "sure":  # another wish asks for small numbers as words
        number = r"(10|\d(\.\d)?|zero|one|two|three|four|five|six|seven|eight|nine|ten)"
        end = "\n".join(body.splitlines()[-3:])
        return not re.search(rf"\b{number}\s*(/|out of)\s*(10|ten)\b|\b(sure|confiden\w*|certain\w*)\b[^\n]{{0,40}}\b{number}\b|\b{number} sure\b", end, re.I)
    return following.broken(check, text, "en")


def person_file(size, form):
    """The counted wishes and the first others, mixed always in the same way."""
    wishes = [*plan()["counted"].values(), *plan()["others"][:size - len(plan()["counted"])]]
    random.Random(size).shuffle(wishes)
    step = FORMS[form]
    lines = [" ".join(wishes[n:n + step]) for n in range(0, len(wishes), step)]
    return "# How to treat me\n\n## Always\n\n" + "".join(f"- {line}\n" for line in lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("run", "report"))
    parser.add_argument("--agent", action="append", choices=("haiku", "sonnet"))
    args = parser.parse_args(argv)
    questions, checks, table = json.loads((core.BENCH / "fading.json").read_text())["questions"], list(plan()["counted"]), []
    for agent in args.agent or ["haiku", "sonnet"]:
        jobs = [(agent, core.out_dir() / "crowding" / agent / f"{form}-{size}-{n}.json", core.digest(following.AGENTS[agent], person_file(size, form), question),
                 {"form": form, "size": size}, (agent, person_file(size, form), question))
                for size in plan()["sizes"] for form in FORMS for n, question in enumerate(questions)]
        if args.step == "run":
            core.run_jobs(jobs, following.ask)
        rows = [row for _, path, *_ in jobs if (row := core.read_json(path))]
        for size in plan()["sizes"]:
            for form in FORMS:
                mine = [r["text"] for r in rows if (r["size"], r["form"]) == (size, form)]
                counts = [sum(broken(c, text) for text in mine) for c in checks]
                table.append((agent, size, form, *counts, f"{sum(counts)} of {len(mine) * len(checks)}"))
    print("Times that each wish is broken:\n")
    print(scoring.table(table, ("model", "wishes", "form", *checks, "all")))


if __name__ == "__main__":
    main()
