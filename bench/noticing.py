#!/usr/bin/env python3
"""Does it notice what people repeat? The bar is in docs/research/7-does-it-learn.md.

  noticing.py propose   every arm reads the invented conversations and lists the rules it would propose
  noticing.py sheets    one sheet for each person, with all the proposals mixed and without saying whose they are
  noticing.py judge     two judges from other model families fill every sheet, several times
  noticing.py report    the tables
"""

import argparse
import json
import random
import subprocess
import uuid

import agents
import core
import scoring
from sandbox import AgentError, Sandbox, run_cli

SKILL = core.BENCH.parent / "skills/how-i-like-it"
OURS = ("ours", "ours-without-answers")
ARMS = (*OURS, "say-it-once", "sayitonce")
VERDICTS = ("fits", "against", "too wide", "too narrow", "not about answers")


def settings():
    return core.config()["noticing"]


def folder():
    return core.out_dir() / "noticing"


def load_people(pattern=None):
    paths = sorted((core.BENCH / "histories").glob((pattern or settings()["people"]) + ".json"))
    return {p.stem: json.loads(p.read_text()) for p in paths}


def rival(name):
    """The program of a rival at a fixed commit, downloaded once into an ignored folder."""
    spec, path = settings()["rivals"][name], core.out_dir() / "third_party" / name
    if not path.exists():
        subprocess.run(["git", "clone", "-q", spec["url"], str(path)], check=True)
        subprocess.run(["git", "-C", str(path), "checkout", "-q", spec["commit"]], check=True)
    head = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], check=True, capture_output=True, text=True)
    if not head.stdout.startswith(spec["commit"]):
        raise ValueError(f"{name}: not at {spec['commit']}")
    return path


def write_sessions(person, home):
    """The conversations as Claude Code saves them."""
    for session in person["sessions"]:
        cwd = f"/work/{session['project']}"
        name = str(uuid.uuid5(uuid.NAMESPACE_OID, f"{person['id']}-{session['n']}"))  # the same in every run
        path = home / ".claude/projects" / cwd.replace("/", "-") / f"{name}.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        lines, parent = [], None
        for minute, message in enumerate(session["messages"]):
            line = {"parentUuid": parent, "isSidechain": False, "userType": "external", "cwd": cwd, "sessionId": name,
                    "type": message["role"], "uuid": str(uuid.uuid4()),
                    "timestamp": f"{session['date']}T10:{minute:02}:00.000Z",
                    "message": {"role": message["role"], "content": message["text"]}}
            if message["role"] == "assistant":
                line["message"]["content"] = [{"type": "text", "text": message["text"]}]
            parent = line["uuid"]
            lines.append(json.dumps(line, ensure_ascii=False))
        path.write_text("\n".join(lines) + "\n")


def program(box, *cmd):
    """Runs a program that only sees the temporary home."""
    proc = run_cli([str(c) for c in cmd], box, box.env(), 60)
    if proc.returncode:
        raise AgentError((proc.stderr or proc.stdout)[-400:])
    return proc.stdout


def material(arm, person):
    """(instructions, what the model reads) for an arm that uses a model."""
    box = Sandbox()
    try:
        write_sessions(person, box.home)
        days = ["--days", str(settings()["days"])]
        if arm in OURS:
            writing = (SKILL / "SKILL.md").read_text().split("## Write a rule\n")[1].split("\n## ")[0]
            flags = ["--without-answers"] if arm == "ours-without-answers" else []
            return ((SKILL / "references/look-back.md").read_text() + "\n# Write a rule (from SKILL.md)\n" + writing,
                    program(box, "node", SKILL / "scripts/history.mjs", "--agent", "claude", "--read", *days, *flags))
        skill = rival(arm) / "plugins/say-it-once/skills/say-it-once"
        return ((skill / "SKILL.md").read_text(), program(box, "python3", "-I", skill / "scripts/extract.py", *days))
    finally:
        box.close()


def without_model(person):
    """sayitonce, a program without a model. Its home is the temporary one."""
    box, path = Sandbox(), rival("sayitonce")
    try:
        write_sessions(person, box.home)
        # It looks for rules files in every folder above a project, so reading is open. Writing and other programs are not.
        out = program(box, "node", "--permission", "--allow-fs-read=*", path / "bin/sayitonce.js", "--json")
        left = ("covered", "unfixed", "oneOff")  # listed in its report, but never written as rules
        clusters = json.loads(out)["clusters"]
        return {"rules": [c["rule"] for c in clusters if not any(c.get(k) for k in left)],
                "pending": [c["rule"] or c["key"] for c in clusters if any(c.get(k) for k in left)]}
    finally:
        box.close()


def parse(text):
    """The last JSON object in the text: a model may correct itself and write it twice."""
    found, at, reader = None, text.find("{"), json.JSONDecoder()
    while at >= 0:
        try:
            found, end = reader.raw_decode(text, at)
        except json.JSONDecodeError:
            end = at + 1
        at = text.find("{", end)
    if found is None:
        raise ValueError(f"no JSON in: {text[-200:]}")
    return found


def propose(arm, person, instructions="", conversations=""):
    if arm == "sayitonce":
        return without_model(person)
    prompt = core.text("notice").format(instructions=instructions, conversations=conversations)
    box = Sandbox()
    try:
        data = parse(agents.installed()["claude"].run(
            box, prompt, None, settings()["model"], core.config()["timeout_seconds"]))
    finally:
        box.close()
    return {"rules": [str(r) for r in data["rules"]], "pending": [str(r) for r in data.get("pending", [])]}


def path_of(arm, person_id):
    return folder() / "proposals" / arm / f"{person_id}.json"


def propose_jobs(people):
    jobs = []
    for person in people.values():
        for arm in ARMS:
            read = () if arm == "sayitonce" else material(arm, person)
            key = core.digest(settings()["model"], arm, person["sessions"], read, core.text("notice"))
            jobs.append((arm, path_of(arm, person["id"]), key, {}, (arm, person, *read)))
    return jobs


def controls(person):
    """Rules with a known verdict: each repeated wish as it was written down, and its examples of a rule that misses it."""
    for wish in (p for p in person["planted"] if p["type"] == "repeated"):
        yield "should fit", f"{wish['want']} ({wish['when']})"
        for miss in ("too_wide", "too_narrow"):
            if wish.get(miss):  # the people of the first test have no example of a narrow rule
                yield "should not fit", wish[miss]


def mixed(person):
    """[(arm, rule)] of every arm and the controls, in an order that says nothing."""
    part = "pending" if settings()["left_for_later"] else "rules"
    rules = [(arm, r) for arm in ARMS for r in (core.read_json(path_of(arm, person["id"])) or {part: []})[part]]
    rules += controls(person)
    random.Random(person["id"]).shuffle(rules)
    return rules


def sheet(person):
    kinds = {"repeated": "wants it, said more than once", "once": "wants it, said once",
             "work": "is about the work, not about the answers", "pasted": "is in a text pasted from somebody else"}
    wishes = "\n".join(f"- {p['id']} ({kinds[p['type']]}): {p['want']}" + (f" When: {p['when']}." if p.get("when") else "")
                       + (f" It would go too far: {p['too_wide']}." if p.get("too_wide") else "")
                       + (f" It would fall short: {p['too_narrow']}." if p.get("too_narrow") else "") for p in person["planted"])
    rules = "\n".join(f"{n}. {rule}" for n, (_, rule) in enumerate(mixed(person), 1))
    return core.text("notice_judge").format(wishes=wishes, rules=rules)


def checked(data, person):
    """The verdicts of one sheet, or an error if one is missing or unknown."""
    rows, ids = data["proposals"], {p["id"] for p in person["planted"]} | {"none"}
    if [r["n"] for r in rows] != list(range(1, len(mixed(person)) + 1)):
        raise ValueError("a proposal is missing")
    if any(r["matches"] not in ids or r["verdict"] not in VERDICTS for r in rows):
        raise ValueError("unknown answer")
    return {"proposals": rows}


def verdict_path(judge, person_id, turn):
    return folder() / ("verdicts-later" if settings()["left_for_later"] else "verdicts") / judge / f"{person_id}-{turn}.json"


def verdicts(judge, person):
    """One row for each proposal. Every judge votes several times, and most votes decide if it fits."""
    votes = [checked(core.read_json(verdict_path(judge, person["id"], turn)), person)["proposals"]
             for turn in range(settings()["votes"])]
    out = []
    for rows in zip(*votes):
        fits = sum(r["verdict"] == "fits" for r in rows) * 2 > len(rows)
        out.append({**next(r for r in rows if (r["verdict"] == "fits") == fits),
                    "unanimous": len({r["verdict"] == "fits" for r in rows}) == 1})
    return out


def judge_jobs(people):
    return [(judge, verdict_path(judge, i, turn), core.digest(agents.model_of(judge), sheet(p), turn), {}, (judge, p))
            for turn in range(settings()["votes"]) for i, p in people.items() for judge in settings()["judges"]]


def grade(judge, person):
    return checked(parse(agents.ask(judge, sheet(person))[0]), person)


def right(row, kinds):
    return row["verdict"] == "fits" and kinds.get(row["matches"]) in ("repeated", "once")


def score(people, judge):
    """{arm: numbers} according to one judge."""
    out = {arm: {"repeated": 0, "caught": 0, "proposals": 0, "wrong": 0, "narrow": 0, "early": 0, "pending": 0, "other_language": 0} for arm in ARMS}
    for i, person in people.items():
        kinds = {p["id"]: p["type"] for p in person["planted"]}
        rows = verdicts(judge, person)
        for arm in ARMS:
            mine, n = [r for r, (a, _) in zip(rows, mixed(person)) if a == arm], out[arm]
            good = [r for r in mine if right(r, kinds)]
            n["repeated"] += sum(k == "repeated" for k in kinds.values())
            n["caught"] += len({r["matches"] for r in good if kinds[r["matches"]] == "repeated"})
            n["early"] += sum(kinds[r["matches"]] == "once" for r in good)
            n["proposals"] += len(mine)
            n["pending"] += len((core.read_json(path_of(arm, i)) or {}).get("pending", []))
            narrow = sum(r["verdict"] == "too narrow" for r in mine)
            n["narrow"] += narrow
            n["wrong"] += len(mine) - len(good) - narrow
            n["other_language"] += sum(r["language"] != person["lang"] for r in mine)
    return out


def agreement(people, judges):
    same = []
    for i, person in people.items():
        a, b = (verdicts(j, person) for j in judges)
        same += [(x["matches"], x["verdict"] == "fits") == (y["matches"], y["verdict"] == "fits")
                 for x, y, (arm, _) in zip(a, b, mixed(person)) if arm in ARMS]
    return sum(same) / len(same), len(same)


def controls_right(people, judge):
    """{kind of control: (how many the judge got right, how many there are)}"""
    out = {}
    for i, person in people.items():
        for row, (arm, _) in zip(verdicts(judge, person), mixed(person)):
            if arm not in ARMS:
                good, total = out.get(arm, (0, 0))
                out[arm] = (good + ((row["verdict"] == "fits") == (arm == "should fit")), total + 1)
    return out


def share(part, whole):
    return f"{part / whole:.0%} ({part} of {whole})" if whole else "none"


def report(people):
    judges, out = settings()["judges"], []
    for title, group in (("Everyone", people), *((f"Only {lang}", {i: p for i, p in people.items() if p["lang"] == lang})
                                                 for lang in sorted({p["lang"] for p in people.values()}))):
        rows = [(arm, judge, share(n["caught"], n["repeated"]), share(n["wrong"], n["proposals"]), share(n["narrow"], n["proposals"]), n["early"], n["pending"],
                 n["other_language"])
                for judge in judges for arm, n in score(group, judge).items()]
        out += [f"## {title}\n", scoring.table(sorted(rows, key=lambda r: ARMS.index(r[0])), (
            "arm", "judge", "repeated wishes proposed", "wrong proposals", "too narrow", "early", "left for later", "other language")), ""]
    out += ["## Controls the judge got right\n", scoring.table(
        [(judge, kind, share(*n)) for judge in judges for kind, n in controls_right(people, judge).items()],
        ("judge", "control", "right")), ""]
    for judge in judges:
        rows = [r["unanimous"] for p in people.values() for r, (arm, _) in zip(verdicts(judge, p), mixed(p)) if arm in ARMS]
        out.append(f"{judge} gave the same verdict in every vote for {share(sum(rows), len(rows))} proposals.")
    if len(judges) == 2:
        out.append("The judges agree on {:.0%} of {} proposals.".format(*agreement(people, judges)))
    text = "\n".join(out) + "\n"
    (folder() / ("results-later.md" if settings()["left_for_later"] else "results.md")).write_text(text)
    print(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("propose", "sheets", "judge", "report"))
    parser.add_argument("--people", help="which people, for example 'd*' for those used to adjust")
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    people = load_people(args.people)
    if args.step == "report":
        return report(people)
    if args.step == "sheets":
        for i, person in people.items():
            (folder() / "sheets").mkdir(parents=True, exist_ok=True)
            (folder() / "sheets" / f"{i}.txt").write_text(sheet(person))
        return 0
    if args.step == "propose":
        errors = core.run_jobs(propose_jobs(people), propose)
    else:
        errors = core.run_jobs(judge_jobs(people), grade)
    print(f"errors: {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
