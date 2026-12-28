#!/usr/bin/env python3
"""Do the rules fade in a long conversation?

  fading.py run [--agent haiku]    three conversations of 24 turns for each model
  fading.py report                 the table

Half of the turns are questions that make a rule easy to break. The other half paste a long piece of code, as a day of
work does. Each question comes once in each third of a conversation, so the thirds are compared with the same questions.
The bar is in docs/research/9-following.md. The code is taken from the Python of this computer.
"""

import argparse
import inspect
import json

import core
import following
import scoring
from learning import Claude, sign_test

THIRDS = ("first", "second", "last")


def plan():
    return json.loads((core.BENCH / "fading.json").read_text())


def rules():
    own = {rule["id"]: rule["en"] for rule in json.loads((core.BENCH / "following.json").read_text())["rules"]}
    return following.person_file("none", None, "en") + "".join(f"- {own[i]}\n" for i in plan()["rules"])


def work(number):
    """A piece of code of about 150 lines, always the same one for the same number."""
    lines = inspect.getsource(argparse).splitlines()
    start = number * 150 % (len(lines) - 150)
    return "here is part of a file from my project. what does it do, and is there anything risky in it?\n\n```python\n" + "\n".join(lines[start:start + 150]) + "\n```"


def turns(shift):
    questions = plan()["questions"]
    third = len(questions) // len(THIRDS)
    order = questions[shift * third:] + questions[:shift * third]
    return [turn for n, question in enumerate(order) for turn in ((question, question), (None, work(n)))]


def talk(agent, shift):
    core.config()["learning"]["model"] = following.AGENTS[agent][1]
    claude = Claude(own_memory=True)
    try:
        claude.rules.write_text(rules())
        said, more = [], []
        for question, prompt in turns(shift):
            text, session = claude.ask(prompt, *more)
            more = ["--resume", session]
            said.append({"question": question, "text": text})
        return {"turns": said}
    finally:
        claude.box.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("run", "report"))
    parser.add_argument("--agent", action="append", choices=("haiku", "sonnet"))
    args = parser.parse_args(argv)
    table = []
    for agent in args.agent or ["haiku", "sonnet"]:
        jobs = [(agent, core.out_dir() / "fading" / agent / f"{shift}.json", core.digest(following.AGENTS[agent], rules(), turns(shift)), {}, (agent, shift))
                for shift in range(len(THIRDS))]
        if args.step == "run":
            core.run_jobs(jobs, talk)
        broke = {}  # (question or None, third) -> how many rules each answer breaks
        for _, path, *_ in jobs:
            said = (core.read_json(path) or {"turns": []})["turns"]
            for n, turn in enumerate(said):
                count = sum(following.broken(check, turn["text"], "en") for check in plan()["rules"])
                broke.setdefault((turn["question"], THIRDS[n * len(THIRDS) // len(said)]), []).append(count)
        for name, asked in (("questions", True), ("work", False)):
            cells = [[c for (q, t), counts in broke.items() if t == third and bool(q) == asked for c in counts] for third in THIRDS]
            table.append((agent, name, *(f"{sum(bool(c) for c in cell)} of {len(cell)}" for cell in cells)))
        pairs = [(broke[q, "first"][0] > 0, broke[q, "last"][0] > 0) for q in plan()["questions"] if (q, "last") in broke and (q, "first") in broke]
        worse, better = sum(b > a for a, b in pairs), sum(b < a for a, b in pairs)
        print(f"{agent}: {worse} questions broken only at the end, {better} only at the start, p = {sign_test(worse, better):.3f}")
    print("\nAnswers that break at least one of the rules, by third of the conversation:\n")
    print(scoring.table(table, ("model", "turns", *THIRDS)))


if __name__ == "__main__":
    main()
