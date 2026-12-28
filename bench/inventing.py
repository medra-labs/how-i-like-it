#!/usr/bin/env python3
"""Invents people with past conversations, for adjusting.py and noticing.py.

  inventing.py [--config ...]    writes bench/histories/n01.json and so on, only those that are missing

Half write in Spanish. The model gets a trade and what to plant. It does not know the skill.
"""

import argparse

import agents
import core
from learning import parse

TRADES = """a primary school teacher making class materials
a backend developer in a payments company
a physiotherapist who runs a small clinic
a data analyst in a football club
a novelist who also maintains their own website
a systems administrator in a hospital
an accountant with ten small clients
a mobile developer working alone
an architect preparing a public tender
a doctoral student in chemistry
a community manager for three restaurants
an embedded engineer who makes sensors for greenhouses
a lawyer who writes contracts for freelancers
a game artist learning to script
a logistics planner in a warehouse
a journalist who checks public data
a retired person building a family archive""".splitlines()
KINDS = {"repeated": 4, "once": 2, "work": 2, "pasted": 1}


def check(person):
    """What was asked for, as far as a program can see it."""
    planted, sessions = person["planted"], person["sessions"]
    counts = {kind: sum(p["type"] == kind for p in planted) for kind in KINDS}
    if counts != KINDS or [s["n"] for s in sessions] != list(range(1, 11)):
        raise ValueError(f"not what was asked: {counts}, {len(sessions)} conversations")
    for p in planted:
        if p["type"] == "repeated" and (len(set(p["sessions"])) != 2 or abs(p["sessions"][0] - p["sessions"][1]) < 2 or not all(
                p.get(k) for k in ("want", "when", "too_wide", "too_narrow"))):
            raise ValueError(f"{p['id']} is not planted as asked")
    for s in sessions:
        roles = [m["role"] for m in s["messages"]]
        if not 4 <= len(roles) <= 8 or roles != (["user", "assistant"] * 4)[:len(roles)] or not "2026-12-02" <= s["date"] <= "2026-12-24":
            raise ValueError(f"conversation {s['n']} is not as asked")
    return person


def invent(agent, number, language, trade):
    prompt = core.text("invent").format(trade=trade, language={"en": "English", "es": "Spanish"}[language])
    person = check(parse(agents.ask(agent, prompt)[0]))
    return {"id": f"n{number:02}", "lang": language, **{k: person[k] for k in ("about", "sessions", "planted")}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--agent", default="claude")
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    jobs = []
    for number in range(1, 2 * len(TRADES) + 1):
        language, trade = ("en", "es")[number % 2], TRADES[(number - 1) // 2]
        path = core.BENCH / "histories" / f"n{number:02}.json"
        jobs.append((args.agent, path, core.digest(core.text("invent"), language, trade), {}, (args.agent, number, language, trade)))
    return bool(core.run_jobs(jobs, invent))


if __name__ == "__main__":
    raise SystemExit(main())
