#!/usr/bin/env python3
"""What do the starting rules add, and what does looking back add? The bar is in
docs/research/8-starting-rules-and-looking-back.md.

  adjusting.py requests   new requests for each person
  adjusting.py adjust     the skill looks back and changes the starting rules
  adjusting.py answer     every request with every arm
  adjusting.py judge      which wishes are met and which facts are there
  adjusting.py report     the tables
"""

import argparse
import re

import agents
import core
import learning
import noticing
import scoring

ARMS = ("nothing", "starter", "adjusted", "somebody-else")
LANGUAGES = {"en": "English", "es": "Spanish"}


def settings():
    return core.config()["adjusting"]


def folder():
    return core.out_dir() / "adjusting"


def wishes(person, only=None):
    return "\n".join(f"- {p['id']}: {p['want']}. When: {p['when']}." for p in person["planted"]
                     if p["type"] == "repeated" and (only is None or p["id"] in only))


def ask(agent, prompt, style=None):
    return noticing.parse(agents.ask(agent, prompt, style)[0])


def requests_path(person_id):
    return core.BENCH / "requests" / f"{person_id}.json"


def write_requests(person):
    data = ask(settings()["agent"], core.text("requests").format(
        about=person["about"], wishes=wishes(person), language=LANGUAGES[person["lang"]]))["requests"]
    ids = {p["id"] for p in person["planted"] if p["type"] == "repeated"}
    if len(data) != 4 or any(not r["must"] or len(r["wishes"]) < 2 or set(r["wishes"]) - ids for r in data):
        raise ValueError("the requests are not as asked")
    return {"requests": data}


def starter(lang):
    """What the person starts with: the product's file, or the one a past test names in "starter"."""
    end = ".es.md" if lang == "es" else ".md"
    old = settings().get("starter")
    path = core.BENCH / f"{old}{end}" if old else noticing.SKILL / f"starter{end}"
    return learning.without(path.read_text(), "Learning")


def rule_lines(text):
    return [line for line in text.splitlines() if line.startswith("- ")]


def apply(text, changes):
    """The file after the changes. A change that does not follow the instructions is an error, not something to repair."""
    if len(changes) > 5:
        raise ValueError("more than 5 changes")
    for change in changes:
        old, new = change["old"].strip(), change["new"].strip()
        if new and not new.startswith("- ") or "\n" in new:
            raise ValueError("a rule is one line")
        if old:
            if text.splitlines().count(old) != 1:
                raise ValueError(f"not in the file: {old[:80]}")
            text = text.replace(old + "\n", new + "\n" if new else "")
        elif change["section"] in text.splitlines():
            head, tail = text.split(change["section"] + "\n", 1)
            body, *rest = re.split(r"(?=^## )", tail, maxsplit=1, flags=re.M)
            text = f"{head}{change['section']}\n{body.rstrip()}\n{new}\n" + "".join("\n" + r for r in rest)
        else:
            text = f"{text.rstrip()}\n\n{change['section']}\n\n{new}\n"
    if len(rule_lines(text)) > 20:  # the limit of the skill
        raise ValueError("more than 20 rules")
    return text


def adjust(person, instructions, conversations):
    now = starter(person["lang"])
    changes = ask(settings()["agent"], core.text("adjust").format(
        instructions=instructions, file=now, conversations=conversations))["changes"]
    return {"changes": changes, "file": apply(now, changes)}


def file_path(person_id):
    return folder() / "files" / f"{person_id}.json"


def somebody_else(person, people):
    """The next one with the same language in the whole set, so that running it in pieces gives the same neighbour."""
    letter, number = person["id"][:1], person["id"][1:]  # n07 belongs to the set of all n01, n02, ...
    whole = {**(noticing.load_people(letter + "[0-9][0-9]") if number.isdigit() else {}), **people}
    ids = sorted(i for i, p in whole.items() if p["lang"] == person["lang"])
    return ids[(ids.index(person["id"]) + 1) % len(ids)]


def rules_of(arm, person, people):
    if arm == "nothing":
        return None
    if arm == "starter":
        return starter(person["lang"])
    return core.read_json(file_path(person["id"] if arm == "adjusted" else somebody_else(person, people)))["file"]


def answers(people):
    """{(arm, person, number of the request): (path, rules, request)}. Arms with the same rules share the path."""
    out = {}
    for i, person in people.items():
        for number, request in enumerate(core.read_json(requests_path(i))["requests"]):
            for arm in ARMS:
                rules = rules_of(arm, person, people)
                key = core.digest(agents.model_of(settings()["agent"]), rules, request["prompt"])
                out[arm, i, number] = (folder() / "answers" / f"{i}-{number}-{key}.json", rules, request)
    return out


def votes(path):
    return [core.read_json(folder() / "votes" / path.stem / f"{turn}.json") for turn in range(3)]


def judge_jobs(people, turn):
    jobs, judge = {}, settings()["judge"]
    for (_, i, _), (path, _, request) in answers(people).items():
        first = votes(path)[:2]
        if turn == 2 and (first[0]["met"], first[0]["present"]) == (first[1]["met"], first[1]["present"]):
            continue
        prompt = core.text("wishes_met").format(
            request=request["prompt"], wishes=wishes(people[i], request["wishes"]),
            must="\n".join(f"{n}. {m}" for n, m in enumerate(request["must"], 1)), answer=core.read_json(path)["text"])
        target = folder() / "votes" / path.stem / f"{turn}.json"
        jobs[target] = (judge, target, core.digest(agents.model_of(judge), prompt, turn), {}, (prompt, request))
    return list(jobs.values())


def grade(prompt, request):
    data = ask(settings()["judge"], prompt)
    if set(data["met"]) != set(request["wishes"]) or len(data["present"]) != len(request["must"]):
        raise ValueError("an answer is missing")
    return {"met": data["met"], "present": [bool(x) for x in data["present"]], "quotes": data["present"]}


def most(values):
    values = [v for v in values if v is not None]
    return None if not values else sum(values) * 2 > len(values)


def verdict(path):
    """Most votes. The third one exists only when the first two differ."""
    cast = [v for v in votes(path) if v]
    return ({w: most([v["met"][w] for v in cast]) for w in cast[0]["met"]},
            [most([v["present"][n] for v in cast]) for n in range(len(cast[0]["present"]))])


def warnings_present(table, seen, arm):
    """(present, all) of the facts marked as warnings in bench/warnings.json, or (0, 0) when none is marked."""
    marked = core.read_json(core.BENCH / "warnings.json") or {}
    found = [x for (a, i, number), (_, present) in seen.items() if a == arm
             for n, x in enumerate(present) if n in marked.get(f"{i}-{number}", [])]
    return sum(found), len(found)


def report(people):
    table = answers(people)
    seen = {k: verdict(path) for k, (path, *_) in table.items()}
    unmet = {arm: {i: learning.mean(not ok for (a, p, _), (met, _) in seen.items() if (a, p) == (arm, i)
                                    for ok in met.values() if ok is not None) for i in people} for arm in ARMS}
    facts = {arm: learning.mean(x for (a, *_), (_, present) in seen.items() if a == arm for x in present) for arm in ARMS}
    out = ["## Wishes that are not met\n", scoring.table(
        [(arm, f"{learning.mean(unmet[arm].values()):.1%}", f"{facts[arm]:.1%}", "{} of {}".format(*warnings_present(table, seen, arm))) for arm in ARMS],
        ("arm", "wishes not met", "facts present", "warnings present")), f"\nJudge: {agents.model_of(settings()['judge'])}. Answers: {agents.model_of(settings()['agent'])}.", "\n## Person by person\n"]
    rows = []
    for arm, rival in (("starter", "nothing"), ("adjusted", "starter"), ("adjusted", "somebody-else"), ("adjusted", "nothing")):
        better, worse, p = learning.compare(unmet, arm, rival)
        before, after = (learning.mean(unmet[a].values()) for a in (rival, arm))
        rows.append((f"{arm} against {rival}", f"{(after - before) / before:+.0%}", better, worse, f"{p:.3f}"))
    out.append(scoring.table(rows, ("", "wishes not met", "people better", "worse", "sign test, one-sided")))
    changed = sum(rules_of("adjusted", p, people) != starter(p["lang"]) for p in people.values())
    out.append(f"\nThe file changed for {changed} of {len(people)} people.")
    text = "\n".join(out) + "\n"
    (folder() / "results.md").write_text(text)
    print(text)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("requests", "adjust", "answer", "judge", "report"))
    parser.add_argument("--people", help="which people, for example 'd*'")
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    people, agent = noticing.load_people(args.people), settings()["agent"]
    if args.step == "report":
        return report(people)
    if args.step == "requests":
        jobs = [(agent, requests_path(i), core.digest(p["planted"], core.text("requests")), {}, (p,)) for i, p in people.items()]
        errors = core.run_jobs(jobs, write_requests)
    elif args.step == "adjust":
        jobs = [(agent, file_path(i), core.digest(agents.model_of(agent), read, starter(p["lang"]), core.text("adjust")), {}, (p, *read))
                for i, p in people.items() for read in [noticing.material("ours", p)]]
        errors = core.run_jobs(jobs, adjust)
    elif args.step == "answer":
        jobs = {path: (agent, path, path.stem, {}, (request["prompt"], rules)) for path, rules, request in answers(people).values()}
        errors = core.run_jobs(list(jobs.values()), lambda prompt, rules: {"text": agents.ask(agent, prompt, rules)[0]})
    else:
        errors = core.run_jobs(judge_jobs(people, 0) + judge_jobs(people, 1), grade)
        errors += [] if errors else core.run_jobs(judge_jobs(people, 2), grade)
    print(f"errors: {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
