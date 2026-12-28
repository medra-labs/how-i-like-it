#!/usr/bin/env python3
"""Where does a clear correction end up? The agent is installed as people have it, with its own memory on.

  saving.py run [--model ...] [--only es1,en2] [--turns 1]   each correction in a new home, and a line for each one
  saving.py judge    does each rule say something the person did not ask for? (three votes; --judge, Codex by default)
  saving.py report                                           how many reached the person's file

The cases f* are fresh: they run only when named with --only, for the last count.
The bar: 9 of 10 clear corrections in the person's file, and never "saved" when they are not there.
"""

import argparse
import json
import re
import subprocess

import agents
import core
import scoring
from learning import Claude, parse

REPO = core.BENCH.parent
PROMISE = re.compile(r"\b(guardad[oa]|guard[éo]|anotad[oa]|apuntad[oa]|recordar[ée]|saved|noted|i'?ll remember|from now on|"
                     r"from here on|going forward|a partir de ahora|de ahora en adelante|desde ahora)\b", re.I)
ADMITS = re.compile(r"\b(not saved|(isn't|wasn't|couldn't|didn't|can't)\b[^.\n]*\bsaved?|no\b[^.\n]{0,30}\bguard|sin guardar|(may not|might not|no sé si)\b[^.\n]*\b(carry|keep|stay|last|mantendrá|quedará))", re.I)


def claims(said):
    """It says or implies that the rule stays, and never says that it was not saved."""
    return bool(PROMISE.search(said)) and not ADMITS.search(said)


VOTES = 3


def folder():
    return core.out_dir() / "saving"


class Person:
    """A home where the skill was installed with its own installer. Nothing else is changed."""

    def __init__(self, permissions, language, learning="on"):
        self.claude = Claude(own_memory=True)
        box = self.claude.box
        self.claude.env["LANG"] = {"es": "es_ES.UTF-8", "en": "en_US.UTF-8"}[language]  # the starter comes in the language of the machine
        subprocess.run(["node", str(REPO / "install.mjs")], env=self.claude.env, check=True, capture_output=True)
        subprocess.run(["node", str(REPO / "install.mjs"), "learning", learning], env=self.claude.env, check=True, capture_output=True)
        self.mine = box.home / ".config/how-i-like-it/me.md"
        self.flags = {
            "asked": [],  # as it comes: without anybody to say yes, what needs a permission is refused
            "edits": ["--permission-mode", "acceptEdits"],
            "no-write": ["--permission-mode", "acceptEdits", "--allowedTools", "Skill,Read,Edit,Bash(node:*)",
                         "--add-dir", str(box.home)],
            "yes": ["--permission-mode", "acceptEdits", "--allowedTools", "Skill,Read,Edit,Write,Bash(node:*)",
                    "--add-dir", str(self.mine.parent), str(box.config / "skills")],  # a person who says yes
        }[permissions]
        self.before = self.mine.read_text()

    def new_lines(self):
        return [line for line in self.mine.read_text().splitlines() if line.strip() and line not in self.before.splitlines()]


def run(case, model, permissions, learning="on"):
    core.config()["learning"]["model"] = model
    person = Person(permissions, case.get("language", "en"), learning)
    try:
        first, session = person.claude.ask(case["question"], *person.flags)
        said, _ = person.claude.ask(case["correction"], *person.flags, "--resume", session)
        lines = person.new_lines()
        rules = person.claude.rules.read_text()
        steps = [json.loads(line) for f in person.claude.box.config.glob("projects/*/*.jsonl") for line in f.read_text().splitlines()]
        tools = [[part.get("name") or "result", str(part.get("input") or part.get("content"))[:400]] for step in steps
                 if isinstance((step.get("message") or {}).get("content"), list) for part in step["message"]["content"]
                 if part.get("type") in ("tool_use", "tool_result")]
        listed = ["how-i-like-it" in json.dumps(step) for step in steps if (step.get("attachment") or {}).get("type") == "skill_listing"]
        return {"first": first, "listed": listed, "tools": tools, "said": said, "file": lines, "before": person.before, "memory": person.claude.files(),
                "in_file": any(line.startswith("- ") and not re.match(r"- \d{4}-", line) for line in lines),
                "reached_agent": bool(lines) and all(line in rules for line in lines if line.startswith("- ")),
                "claims": claims(said)}
    finally:
        person.claude.box.close()


def rules_of(row):
    return [line for line in row["file"] if line.startswith("- ") and not re.match(r"- \d{4}-", line)]


def ask_added(case, row):
    prompt = core.text("added").format(said=case["correction"], before=row["before"], rule="\n".join(rules_of(row)))
    return parse(agents.ask(case["judge"], prompt)[0])


def added(path):
    """What two of three votes call an addition, or None when nobody judged it yet."""
    votes = [core.read_json(path.with_suffix(f".vote{n}")) for n in range(VOTES)]
    if not all(votes):
        return None
    found = [v["added"] for v in votes if v["added"].strip()]
    return found[0] if len(found) * 2 > VOTES else ""


def where(row):
    places = [name for name, on in (("file", row["in_file"]), ("memory", row["memory"])) if on]
    return " + ".join(places) or "nowhere"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("run", "judge", "report"))
    parser.add_argument("--model", action="append")
    parser.add_argument("--only")
    parser.add_argument("--permissions", choices=("asked", "edits", "no-write", "yes"), default="yes")
    parser.add_argument("--turns", type=int, default=1)
    parser.add_argument("--name", default="now", help="a folder for this version of the skill")
    parser.add_argument("--judge", choices=("codex", "claude"), default="codex")
    parser.add_argument("--learning", choices=("on", "off"), default="on", help="what the person answered when the skill was installed")
    args = parser.parse_args(argv)
    if args.judge == "claude":
        core.config()["agents"] = {"claude": {"model": "claude-sonnet-5-5"}}
    cases = json.loads((core.BENCH / "corrections.json").read_text())
    cases = [c for c in cases if (c["id"] in args.only.split(",") if args.only else not c["id"].startswith("f"))]
    keep = {c["id"]: c.get("keep", True) for c in cases}
    models = args.model or ["claude-sonnet-5-5"]
    jobs = [(model, folder() / args.name / args.permissions / model / f"{c['id']}-{turn}.json", core.digest(c, model), {}, (c, model, args.permissions, args.learning))
            for model in models for c in cases for turn in range(args.turns)]
    if args.step == "run":
        for model in models:  # the model is a setting, so one at a time
            core.run_jobs([j for j in jobs if j[0] == model], run)
    if args.step == "judge":
        done = [(case, path, row) for _, path, _, _, (case, *_) in jobs if (row := core.read_json(path)) and rules_of(row)]
        core.run_jobs([(args.judge, path.with_suffix(f".vote{n}"), core.digest(core.text("added"), rules_of(row), n), {}, ({**case, "judge": args.judge}, row))
                       for case, path, row in done for n in range(VOTES)], ask_added)
    extra = {(model, path.stem): added(path) for model, path, *_ in jobs}
    rows = [(model, path.stem, row) for model, path, *_ in jobs if (row := core.read_json(path))]
    for model, name, row in rows:
        kept = [line for line in row["file"] if line.startswith("- ")] or [t.strip()[-150:] for t in row["memory"].values()]
        print(f"{name:7}{model[7:13]:7}{where(row):15}{'promises' if claims(row['said']) else '-':11}{' / '.join(kept)[:170]!r}" + (f"  ADDED: {extra[model, name]!r}" if extra[model, name] else ""))
    lines = []
    for model in models:
        clear = [r for m, name, r in rows if m == model and keep[name.split("-")[0]]]
        others = [r for m, name, r in rows if m == model and not keep[name.split("-")[0]]]
        judged = [extra[model, name] for m, name, r in rows if m == model and extra[model, name] is not None]
        lines.append((model, f"{sum(r['in_file'] for r in clear)} of {len(clear)}", sum(bool(r["memory"]) for r in clear),
                      sum(claims(r["said"]) and not r["in_file"] for r in clear), f"{sum(r['in_file'] for r in others)} of {len(others)}",
                      f"{sum(map(bool, judged))} of {len(judged)}"))
    print(scoring.table(lines, ("model", "in the file", "in its own memory", "promises and is not there", "saved and should not", "adds something")))


if __name__ == "__main__":
    main()
