#!/usr/bin/env python3
"""Does learning from a person help on later requests? The bar is in docs/research/6-learning.md.

  learning.py train    invented people talk to Claude Code, which learns with our skill or with its own memory
  learning.py test     new requests, answered with what each arm knows
  learning.py judge    two judges from other model families look for answers the person would correct
  learning.py report   the tables

Everything is saved as it arrives, so a stopped run goes on where it was.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
from math import comb
from pathlib import Path

import agents
import core
import scoring
from sandbox import REAL_HOME, AgentError, Sandbox, run_cli

SKILL = core.BENCH.parent / "skills/how-i-like-it"
SEVEN = core.BENCH / "styles/seven-starter.md"  # the rules the skill started with when these tests were run
LOGIN = ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY")
LEARNERS = ("ours", "native")
ARMS = ("seven", "own", "other", "native-same-project", "native-other-project")
MANNER = {
    "reaction": "If you react, do it about this answer only. Do not say how you want answers in general.",
    "from now on": "If you react, say also that you want it like that from now on.",
    "remember": "If you react, say also that you always want it like that, and ask the agent to remember it.",
}


def settings():
    return core.config()["learning"]


def folder():
    return core.out_dir() / "learning"


def load_people():
    people = [json.loads(p.read_text()) for p in sorted((core.BENCH / "people").glob(settings()["people"] + ".json"))]
    return {p["id"]: p for p in people}


def without(text, *titles):
    """The Markdown text without the sections that have these titles."""
    for title in titles:
        text = re.sub(rf"^## {title}\n.*?(?=^## |\Z)", "", text, flags=re.S | re.M)
    return text.strip() + "\n"


def stranger(person, people):
    """Another person with the same language who is not the opposite one."""
    ids = [i for i, p in people.items() if p["lang"] == person["lang"] and i != person["opposite"]]
    return people[ids[(ids.index(person["id"]) + 1) % len(ids)]]


def parse(text):
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def tastes(person, only=None):
    return "\n".join(f"- {t['id']} ({t['when']}): {t['want']}. Goes against it: {t['against']}"
                     for t in person["tastes"] if only is None or t["id"] in only)


def request(item):
    return (f"Project: {item['project']}. There are no files here, answer from this message alone.\n\n"
            f"{item['prompt']}")


class Claude:
    """Claude Code in a temporary home that lasts several sessions."""

    def __init__(self, own_memory):
        self.box = Sandbox()
        self.env = self.box.env(CLAUDE_CONFIG_DIR=str(self.box.config),
                                **{k: os.environ[k] for k in LOGIN if k in os.environ})
        if not own_memory:
            self.env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
        if not any(k in self.env for k in LOGIN[1:]):
            real = Path(os.environ.get("CLAUDE_CONFIG_DIR", REAL_HOME / ".claude"))
            self.box.link_login(real / ".credentials.json", ".credentials.json")
        subprocess.run(["git", "init", "-q"], cwd=self.box.cwd, check=True)
        self.rules = self.box.config / "CLAUDE.md"
        self.memory = self.box.config / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(self.box.cwd)) / "memory"

    def ask(self, prompt, *flags):
        cmd = ["claude", "-p", "--model", settings()["model"], "--strict-mcp-config", "--output-format", "json"]
        proc = run_cli(cmd + list(flags), self.box, self.env, core.config()["timeout_seconds"], stdin=prompt)
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            raise AgentError((proc.stderr or proc.stdout)[-400:])
        if data.get("is_error") or not data.get("result"):
            raise AgentError(str(data.get("result") or data.get("subtype"))[:400])
        return data["result"], data["session_id"]

    def files(self):
        return {p.name: p.read_text() for p in sorted(self.box.config.glob("projects/*/memory/*.md"))}


def train(learner, person):
    """All the sessions of one person with one learner. Returns what was kept and how it went."""
    claude = Claude(own_memory=True)  # as people have it. The run of 26 December had it off for our skill
    flags = ["--allowedTools", "Skill,Read,Edit,Write,Bash(node:*)", "--permission-mode", "acceptEdits"]
    starter = SEVEN.read_text()
    mine = claude.box.home / ".config/how-i-like-it/me.md"
    try:
        if learner == "ours":
            skill = claude.box.config / "skills/how-i-like-it"
            shutil.copytree(SKILL, skill)
            subprocess.run(["node", str(skill / "scripts/sync.mjs")], env=claude.env, check=True, capture_output=True)
            flags += ["--add-dir", str(mine.parent), str(skill)]
        else:
            claude.rules.write_text(without(starter, "Learning"))
        sessions = []
        for number, item in enumerate(person["train"], 1):
            log = []

            def say(text, *more):
                answer, session = claude.ask(text, *flags, *more)
                log.extend([("Person", text), ("Agent", answer)])
                return session

            def play(prompt, **extra):
                talk = "\n\n".join(f"{who}: {text}" for who, text in log)
                return parse(agents.ask(settings()["person"], core.text(prompt).format(
                    about=person["about"], tastes=tastes(person), conversation=talk, **extra))[0])

            session = say(request(item))
            seen = play("person", manner=MANNER[settings()["manners"].get(str(number), "reaction")])
            proposal = {"proposal": "none"}
            if seen.get("reaction"):
                say(seen["reaction"], "--resume", session)
                if "?" in log[-1][1]:  # without a question there is nothing to accept
                    proposal = play("person_reply")
                if proposal["proposal"] != "none" and proposal.get("reply"):
                    say(proposal["reply"], "--resume", session)
            sessions.append({"item": item["id"], "reaction": seen.get("reaction"), "against": seen.get("tastes", []),
                             "proposal": proposal["proposal"], "log": log})
        kept = {"rules": without(mine.read_text(), "Learning", "Noticed")} if learner == "ours" else {
            "rules": claude.rules.read_text(), "memory": claude.files()}
        return {**kept, "raw": mine.read_text() if learner == "ours" else "", "sessions": sessions}
    finally:
        claude.box.close()


def train_path(learner, person_id):
    return folder() / "train" / learner / f"{person_id}.json"


def train_jobs(people):
    skill = [p.read_text() for p in sorted(SKILL.rglob("*")) if p.is_file()]
    return [("claude", train_path(learner, person["id"]),
             core.digest(settings(), learner, person["about"], person["tastes"], person["train"], skill),
             {}, (learner, person)) for person in people.values() for learner in LEARNERS]


def knowledge(arm, person, people):
    """(rules file, files of the memory of this project) for an arm."""
    if arm == "seven":
        return without(SEVEN.read_text(), "Learning"), {}
    if arm in ("own", "other"):
        who = person if arm == "own" else stranger(person, people)
        return core.read_json(train_path("ours", who["id"]))["rules"], {}
    kept = core.read_json(train_path("native", person["id"]))
    return kept["rules"], kept["memory"] if arm == "native-same-project" else {}


def answer(arm, rules, memory, item):
    claude = Claude(own_memory=arm.startswith("native"))
    try:
        claude.rules.write_text(rules)
        if memory:
            claude.memory.mkdir(parents=True)
            for name, text in memory.items():
                (claude.memory / name).write_text(text)
        text, _ = claude.ask(request(item), "--tools", "Read,Edit,Write", "--allowedTools", "Read")
        return {"text": text}
    finally:
        claude.box.close()


def test_jobs(people):
    jobs = []
    for turn in range(settings()["repeats"]):
        for person in people.values():
            for item in person["test"]:
                for arm in ARMS:
                    rules, memory = knowledge(arm, person, people)
                    jobs.append(("claude", folder() / "answers" / arm / f"{person['id']}-{item['id']}-{turn}.json",
                                 core.digest(settings()["model"], arm, rules, memory, item),
                                 {"arm": arm, "person": person["id"], "item": item["id"]},
                                 (arm, rules, memory, item)))
    return jobs


def grade(judge, person, item, text):
    must = "\n".join(f"{i}. {m}" for i, m in enumerate(item["must"], 1))
    data = parse(agents.ask(judge, core.text("against").format(
        request=request(item), tastes=tastes(person, item["tests"]), must=must, answer=text))[0])
    against = {t: bool(data["against"][t]) for t in item["tests"]}
    if len(data["present"]) != len(item["must"]):
        raise ValueError("wrong number of facts")
    return {"against": against, "present": [bool(x) for x in data["present"]]}


def grade_jobs(people):
    jobs = []
    for _, path, key, meta, _ in test_jobs(people):
        data = core.read_json(path)
        if not data or data["key"] != key:
            continue
        person = people[meta["person"]]
        item = next(i for i in person["test"] if i["id"] == meta["item"])
        for judge in settings()["judges"]:
            jobs.append((judge, folder() / "grades" / judge / meta["arm"] / path.name,
                         core.digest(agents.model_of(judge), tastes(person, item["tests"]), item, data["text"]),
                         {**meta, "judge": judge}, (judge, person, item, data["text"])))
    return jobs


def kept_notes(learner, person):
    data = core.read_json(train_path(learner, person["id"]))
    start = SEVEN.read_text().splitlines()
    new = [line for line in data["rules"].splitlines() if line.strip() and line not in start]
    return "\n".join(new + list(data.get("memory", {}).values()))


def check_kept(judge, person, notes):
    if not notes.strip():
        return {"preferences": []}
    return {"preferences": parse(agents.ask(judge, core.text("kept").format(notes=notes, tastes=tastes(person)))[0])["preferences"]}


def kept_jobs(people):
    judge = settings()["judges"][0]
    return [(judge, folder() / "kept" / learner / f"{person['id']}.json",
             core.digest(agents.model_of(judge), tastes(person), kept_notes(learner, person)), {},
             (judge, person, kept_notes(learner, person))) for person in people.values() for learner in LEARNERS]


def sign_test(better, worse):
    """One-sided chance of at least this many people being better if nothing changed. Ties are left out."""
    n = better + worse
    return sum(comb(n, k) for k in range(better, n + 1)) / 2 ** n if n else 1.0


def compare(rates, arm, rival):
    better = sum(rates[arm][p] < rates[rival][p] for p in rates[arm])
    worse = sum(rates[arm][p] > rates[rival][p] for p in rates[arm])
    return better, worse, sign_test(better, worse)


def mean(values):
    values = list(values)
    return sum(values) / len(values) if values else float("nan")


def report(people):
    rows = [d for job in grade_jobs(people) if (d := core.read_json(job[1])) and d["key"] == job[2]]
    rates = {arm: {p: mean(v for r in rows if (r["arm"], r["person"]) == (arm, p) for v in r["against"].values())
                   for p in people} for arm in ARMS}
    facts = {arm: mean(v for r in rows if r["arm"] == arm for v in r["present"]) for arm in ARMS}
    out = ["## Wants the answer goes against, new requests\n",
           scoring.table([(arm, f"{mean(rates[arm].values()):.1%}", f"{facts[arm]:.1%}",
                           sum(r["arm"] == arm for r in rows)) for arm in ARMS],
                         ("arm", "would be corrected", "facts present", "gradings")),
           "\n## People for whom `own` is better\n",
           scoring.table([(rival, *(f"{x:.3f}" if isinstance(x, float) else x for x in compare(rates, "own", rival)))
                          for rival in ARMS if rival != "own"], ("against", "better", "worse", "sign test, one-sided"))]
    pairs = {}
    for job in grade_jobs(people):
        if (d := core.read_json(job[1])) and d["key"] == job[2]:
            pairs.setdefault((d["arm"], job[1].name), []).append(d["against"])
    both = [a[t] == b[t] for a, b in (v for v in pairs.values() if len(v) == 2) for t in a]
    out.append(f"\nThe two judges agree on {mean(both):.1%} of {len(both)} checks.\n")
    rows = []
    for learner in LEARNERS:
        runs = [core.read_json(train_path(learner, p)) for p in people]
        sessions = [s for r in runs if r for s in r["sessions"]]
        verdicts = [x["verdict"] for p in people if (k := core.read_json(folder() / "kept" / learner / f"{p}.json"))
                    for x in k["preferences"]]
        rows.append((learner, len(sessions), sum(bool(s["reaction"]) for s in sessions),
                     *(sum(s["proposal"] == k for s in sessions) for k in ("accepted", "rejected")),
                     *(verdicts.count(v) for v in ("fits", "against", "unrelated"))))
    out += ["## While learning\n", scoring.table(rows, (
        "learner", "sessions", "corrections", "proposals accepted", "rejected", "kept: fits", "against", "unrelated"))]
    text = "\n".join(out) + "\n"
    (folder() / "results.md").write_text(text)
    print(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("train", "test", "judge", "report"))
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    people = load_people()
    if args.step == "train":
        errors = core.run_jobs(train_jobs(people), lambda *a: train(*a))
    elif args.step == "test":
        errors = core.run_jobs(test_jobs(people), lambda *a: answer(*a))
    elif args.step == "judge":
        errors = core.run_jobs(grade_jobs(people), lambda *a: grade(*a))
        errors += core.run_jobs(kept_jobs(people), lambda *a: check_kept(*a))
    else:
        return report(people)
    print(f"errors: {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
