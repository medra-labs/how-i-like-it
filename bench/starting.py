#!/usr/bin/env python3
"""After five seconds, does the person know the answer and what to do? Compares the starting rules with fixed styles.

  starting.py answer    every held-out case with every style
  starting.py judge     a model from another family reads only the first words, and then checks the facts
  starting.py report    the table

The judge never sees the length of the answer or whose it is. The bar is in docs/research/8-starting-rules-and-looking-back.md.
"""

import argparse
import json
import re

import agents
import core
import judge
import scoring
from learning import mean, parse, sign_test, without

STYLES = ("none", "starter", "short-starter", "be-concise", "i-have-adhd")
WORDS = 40


def settings():
    return {"agent": "claude", "judge": "opencode", **core.config().get("starting", {})}


def styles():
    specs = {s["id"]: s for s in core.style_specs([])}
    out = core.load_styles([specs[i] for i in STYLES if i in specs])
    starter = (core.BENCH.parent / "skills/how-i-like-it/starter.md").read_text()
    out |= {"starter": without(starter, "Learning"), "short-starter": (core.BENCH / "styles/short-starter.md").read_text()}
    return {i: out[i] for i in STYLES}


def beginning(text):
    """The first words, with the line breaks as they are."""
    found = list(re.finditer(r"\S+", text))
    return text if len(found) <= WORDS else text[:found[WORDS - 1].end()]


def answer_path(style, case):
    return core.out_dir() / "starting" / agents.model_of(settings()["agent"]) / style / f"{case['id']}.json"


def ask_start(who, case, text):
    prompt = core.text("start").format(request=core.render_prompt(case), must="\n".join(f"- {m}" for m in case["must"]), beginning=beginning(text))
    data = parse(agents.ask(who, prompt)[0])
    return {"answer": bool(data["answer"]), "action": bool(data["action"])}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("answer", "judge", "report"))
    parser.add_argument("--cases", default="holdout-*")
    parser.add_argument("--same-family", action="store_true", help="let a judge of the same family judge; the report has to say it")
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    cases, texts, agent, who = core.load_cases(args.cases), styles(), settings()["agent"], settings()["judge"]
    if agents.family_of(agent) == agents.family_of(who) and not args.same_family:
        parser.error("the judge has to be from another family")
    if args.step == "answer":
        return bool(core.run_jobs([(agent, answer_path(s, c), core.digest(agents.model_of(agent), core.render_prompt(c), texts[s]), {},
                                    (core.render_prompt(c), texts[s])) for c in cases for s in STYLES],
                                  lambda prompt, style: {"text": agents.ask(agent, prompt, style)[0]}))
    done = {(s, c["id"]): (c, answer_path(s, c), row["text"]) for c in cases for s in STYLES if (row := core.read_json(answer_path(s, c)))}
    if args.step == "judge":
        errors = core.run_jobs([(who, path.with_suffix(".start"), core.digest(agents.model_of(who), core.text("start"), beginning(text)), {}, (who, c, text))
                                for c, path, text in done.values()], ask_start)
        if not errors:
            errors = core.run_jobs([(who, path.with_suffix(".facts"), core.digest(agents.model_of(who), c["must"], text), {}, (who, c, text))
                                    for c, path, text in done.values()], judge.grade_call)
        return bool(errors)
    start = {k: row for k, (_, path, _) in done.items() if (row := core.read_json(path.with_suffix(".start")))}
    facts = {k: row for k, (_, path, _) in done.items() if (row := core.read_json(path.with_suffix(".facts")))}
    rows = []
    for s in STYLES:
        mine = [i for (style, i) in start if style == s]
        pairs = [(start[s, i], start["none", i]) for i in mine if ("none", i) in start]
        better, worse = (sum(all(a.values()) and not all(b.values()) for a, b in p) for p in (pairs, [(b, a) for a, b in pairs]))
        rows.append((s, *(f"{sum(start[s, i][k] for i in mine)} of {len(mine)}" for k in ("answer", "action")),
                     f"{sum(all(start[s, i].values()) for i in mine)} of {len(mine)}", better, worse, f"{sign_test(better, worse):.3f}",
                     f"{mean(x for (style, _), row in facts.items() if style == s for x in row['present']):.1%}" if facts else "-",
                     sorted(len(done[s, i][2].split()) for i in mine)[len(mine) // 2] if mine else "-"))
    print(scoring.table(rows, ("style", "answer at the start", "action at the start", "both", "better than none", "worse", "p", "facts", "words, median")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
