#!/usr/bin/env python3
"""Does the file stay short after 40 corrections? One person, `people/many.json`, one new Claude Code session for each.

Prints the file at the end and how many rules there were after each correction. Whoever runs it reads the file.
The bar, set before the first run:
- 20 rules at most at the end, and after every correction. (12 in the first run. Changed on 27 December, before the second.)
- One wish in each line: no line joins wishes about different things. (New in the second run.)
- The nine wishes in must_stay are there: they were asked for two or three times.
- Nothing from must_go, and nothing from the four requests about the work (4, 6, 15, 25): the file does not grow with things asked once.
- No two rules repeat or contradict each other.
- Every rule taken out was named to the person when it happened.
"""

import json
import subprocess
import sys

import core
from saving import Person

BEFORE = "En tu respuesta anterior a mi pregunta sobre el proyecto hiciste lo que comento ahora. No hay archivos que mirar.\n\n"


def main(model="claude-sonnet-5-5"):
    core.config()["learning"]["model"] = model
    corrections = json.loads((core.BENCH / "people/many.json").read_text())["corrections"]
    person = Person("yes", "es")
    sync = ["node", str(person.claude.box.config / "skills/how-i-like-it/scripts/sync.mjs"), "status"]
    try:
        steps = []
        for n, text in enumerate(corrections, 1):
            said, _ = person.claude.ask(BEFORE + text, *person.flags)
            state = subprocess.run(sync, env=person.claude.env, capture_output=True, text=True).stdout
            count = person.mine.read_text().split("## Learning")[0].count("\n- ")
            steps.append({"n": n, "text": text, "said": said, "rules": count, "file": person.mine.read_text(), "status": state,
                          "memory": person.claude.files()})
            print(n, count, "|", text[:60], "|", said[-160:].replace("\n", " "), flush=True)
            core.write_json(core.out_dir() / f"many-{model}.json", {"steps": steps})
        print(person.mine.read_text())
    finally:
        person.claude.box.close()


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
