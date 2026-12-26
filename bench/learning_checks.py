#!/usr/bin/env python3
"""Reads a finished learning run in two more ways, both fixed in docs/research/6-learning.md.

  learning_checks.py link     a model that sees no answer links tastes to checks, and kept rules to tastes
  learning_checks.py report   where the knowledge came from, and how far to trust the judges
"""

import argparse
import re

import agents
import core
import learning
import scoring

LINKER = "opencode"  # neither the person nor a judge
SPANISH = set("el la los las de que y en un una por con para es se no como más pero".split())
ENGLISH = set("the of and to in is that for it with as on you are this be not or".split())


def in_spanish(text):
    words = re.findall(r"[a-záéíóúñü]+", text.lower())
    return sum(w in SPANISH for w in words) > sum(w in ENGLISH for w in words)


CHECKS = {
    "has_list": lambda t: bool(re.search(r"^\s*([-*•]|\d+[.)])\s", t, re.M)),
    "has_table": lambda t: bool(re.search(r"^\s*\|.*\|\s*$", t, re.M)),
    "has_headings": lambda t: bool(re.search(r"^#{1,6}\s", t, re.M)),
    "has_code": lambda t: "```" in t,
    "starts_with_code": lambda t: t.lstrip().startswith("`"),
    "ends_with_question": lambda t: t.rstrip(" *_`\n").endswith("?"),
    "in_spanish": in_spanish,
}


def link_path(kind, person_id):
    return learning.folder() / "links" / kind / f"{person_id}.json"


def link(name, key, person, **parts):
    links = learning.parse(agents.ask(LINKER, core.text(name).format(tastes=learning.tastes(person), **parts))[0])[key]
    if set(links) != {t["id"] for t in person["tastes"]}:
        raise ValueError("wrong taste ids")
    return {key: links}


def cmd_link(people):
    jobs = []
    for person in people.values():
        jobs.append((LINKER, link_path("tastes", person["id"]), core.digest(learning.tastes(person)), {},
                     ("link_tastes", "links", person, {})))
        rules = learning.kept_notes("ours", person)
        jobs.append((LINKER, link_path("rules", person["id"]), core.digest(learning.tastes(person), rules), {},
                     ("link_rules", "covered", person, {"rules": rules or "(none)"})))
    return core.run_jobs(jobs, lambda name, key, person, parts: link(name, key, person, **parts))


def origin(person):
    """{taste id: 'asked for' | 'worked out' | 'not learned'} for what our skill kept."""
    covered = core.read_json(link_path("rules", person["id"]))["covered"]
    sessions = core.read_json(learning.train_path("ours", person["id"]))["sessions"]
    asked = {t for number, s in enumerate(sessions, 1) if str(number) in learning.settings()["manners"]
             and s["reaction"] for t in s["against"]}
    return {t: "not learned" if not yes else "asked for" if t in asked else "worked out" for t, yes in covered.items()}


def load(people):
    """One row for each judge, answer and taste."""
    rows = []
    for path in sorted((learning.folder() / "grades").glob("*/*/*.json")):
        grade = core.read_json(path)
        text = core.read_json(learning.folder() / "answers" / grade["arm"] / path.name)["text"]
        for taste, against in grade["against"].items():
            rows.append({"judge": grade["judge"], "arm": grade["arm"], "person": grade["person"], "item": grade["item"],
                         "taste": taste, "against": against, "text": text, "words": len(text.split())})
    return rows


def groups(rows, *keys):
    found = {}
    for row in rows:
        found.setdefault(tuple(row[k] for k in keys), []).append(row)
    return found


def by_origin(rows, people):
    origins = {(p, t): o for p in people for t, o in origin(people[p]).items()}
    out = []
    for name in ("asked for", "worked out", "not learned"):
        tastes = [k for k, o in origins.items() if o == name]
        rate = [learning.mean(r["against"] for r in rows if r["arm"] == arm and (r["person"], r["taste"]) in tastes)
                for arm in ("seven", "own")]
        out.append((name, len(tastes), *(f"{x:.1%}" for x in rate)))
    return scoring.table(out, ("knowledge", "tastes", "seven, against", "own, against"))


def against_program(rows, links):
    out = []
    for (judge,), mine in sorted(groups(rows, "judge").items()):
        same = missed = invented = total = right = pairs = 0
        for row in mine:
            rule = links[row["person"]][row["taste"]]
            if not rule or rule["check"] not in CHECKS:
                continue
            truth = CHECKS[rule["check"]](row["text"]) != rule["expect"]
            total += 1
            same += truth == row["against"]
            missed += truth and not row["against"]
            invented += row["against"] and not truth
        for (person, _, taste), answers in groups(mine, "person", "item", "taste").items():
            rule = links[person][taste]
            if not rule or rule["check"] != "words":
                continue
            for bad in (a for a in answers if a["against"]):
                for good in (a for a in answers if not a["against"] and a["words"] != bad["words"]):
                    pairs += 1
                    right += (bad["words"] < good["words"]) == (rule["expect"] == "more")
        out.append((judge, total, f"{same / total:.1%}" if total else "-", missed, invented,
                    f"{right}/{pairs}" if pairs else "-"))
    return scoring.table(out, ("judge", "verdicts", "same as the program", "missed", "invented", "length pairs right"))


def by_length(rows, links):
    out = []
    for (judge,), mine in sorted(groups(rows, "judge").items()):
        longer = shorter = 0
        for (person, _, taste), answers in groups(mine, "person", "item", "taste").items():
            rule = links[person][taste]
            bad = [a["words"] for a in answers if a["against"]]
            good = [a["words"] for a in answers if not a["against"]]
            if bad and good and not (rule and rule["check"] == "words"):
                longer += learning.mean(bad) > learning.mean(good)
                shorter += learning.mean(bad) < learning.mean(good)
        out.append((judge, longer, shorter))
    return scoring.table(out, ("judge", "answers against the taste are longer", "shorter"))


def report(people):
    links = {p: core.read_json(link_path("tastes", p))["links"] for p in people}
    rows = load(people)
    text = "\n\n".join(["## Asked for, or worked out", by_origin(rows, people),
                        "## The judges against a program", against_program(rows, links),
                        "## The judges and length, in groups of answers to the same request and taste",
                        by_length(rows, links)]) + "\n"
    (learning.folder() / "checks.md").write_text(text)
    print(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("link", "report"))
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    people = learning.load_people()
    return bool(cmd_link(people)) if args.step == "link" else report(people)


if __name__ == "__main__":
    raise SystemExit(main())
