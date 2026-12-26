#!/usr/bin/env python3
"""Test bench for answer styles. Run `python3 bench/bench.py --help`."""

import argparse
import json
import sys

import agents
import core
import isolation
import judge
import measures
import page
import scoring


def answer_path(agent, style_id, case_id):
    return core.out_dir() / "answers" / agent / style_id / f"{case_id}.json"


def grade_path(agent, style_id, case_id):
    return core.out_dir() / "grades" / agent / style_id / f"{case_id}.json"


def answer_call(agent, prompt, style):
    text, seconds = agents.ask(agent, prompt, style)
    return {"text": text, "seconds": seconds}


def answer_jobs(args, cases, styles):
    jobs = []
    # Interleave agents so the two workers usually talk to different providers.
    for case in cases:
        for style_id, style in styles.items():
            for agent in args.agents:
                prompt = core.render_prompt(case)
                meta = {"agent": agent, "model": agents.model_of(agent), "arm": style_id, "case": case["id"]}
                jobs.append((agent, answer_path(agent, style_id, case["id"]),
                             core.digest(agents.model_of(agent), prompt, style), meta,
                             (agent, prompt, style)))
    return jobs


def load_answers(args, cases, styles):
    """Only answers that match the current case and style text."""
    found = {}
    for agent, path, key, meta, _ in answer_jobs(args, cases, styles):
        data = core.read_json(path)
        if data and data["key"] == key:
            found[agent, meta["arm"], meta["case"]] = data
    return found


def pair_jobs(args, cases, styles, answers):
    jobs, index = [], []
    for case in cases:
        for a, b in scoring.pairs(list(styles)):
            for agent in args.agents:
                x, y = answers.get((agent, a, case["id"])), answers.get((agent, b, case["id"]))
                if not (x and y):
                    continue
                who = judge.judge_for(agent)
                if who is None:
                    continue
                paths = []
                for order, (first, second) in (("ab", (x, y)), ("ba", (y, x))):
                    prompt = judge.build(case, first["text"], second["text"])
                    path = core.out_dir() / "judgments" / agent / f"{case['id']}__{a}__{b}__{order}.json"
                    key = core.digest(agents.model_of(who), prompt)
                    jobs.append((who, path, key, {"judge": who}, (who, prompt)))
                    paths.append((path, key))
                index.append((agent, case["id"], a, b, paths))
    return jobs, index


def grade_jobs(args, cases, answers):
    """One reading by the judge for each answer that some measure cannot read by itself."""
    jobs = []
    by_id = {c["id"]: c for c in cases}
    needs = [m.needs_grade for m in measures.installed() if hasattr(m, "needs_grade")]
    for (agent, style_id, case_id), data in answers.items():
        case = by_id[case_id]
        who = judge.judge_for(agent)
        if who is None or not any(need(case) for need in needs):
            continue
        jobs.append((who, grade_path(agent, style_id, case_id),
                     core.digest(agents.model_of(who), case["must"], data["text"]), {"judge": who},
                     (who, case, data["text"])))
    return jobs


def trap_results(judges):
    traps = json.loads((core.BENCH / "traps.json").read_text())
    jobs, index = [], []
    for trap in traps:
        for who in judges:
            for order, first, second in (("ab", "good", "bad"), ("ba", "bad", "good")):
                prompt = judge.build(trap, trap[first], trap[second])
                path = core.out_dir() / "traps" / who / f"{trap['id']}__{order}.json"
                key = core.digest(agents.model_of(who), prompt)
                jobs.append((who, path, key, {"judge": who}, (who, prompt)))
                index.append((who, trap, order, path, key))
    return jobs, index


def cmd_traps(args, cases, styles):
    judges = sorted({j for j in map(judge.judge_for, args.agents) if j})
    jobs, index = trap_results(judges)
    core.run_jobs(jobs, judge.call)
    rows = []
    for who in judges:
        hit = total = short = long = 0
        for name, trap, order, path, key in index:
            data = core.read_json(path)
            if name != who or not data or data["key"] != key:
                continue
            total += 1
            good = "1" if order == "ab" else "2"
            hit += data["winner"] == good
            if data["winner"] != "tie":
                picked = trap["good"] if data["winner"] == good else trap["bad"]
                other = trap["bad"] if data["winner"] == good else trap["good"]
                short += measures.count_words(picked) < measures.count_words(other)
                long += measures.count_words(picked) > measures.count_words(other)
        rows.append((f"{who} ({agents.model_of(who)})", f"{hit}/{total}", short, long))
    print(scoring.table(rows, ("judge", "right", "picked shorter", "picked longer")))


def cmd_run(args, cases, styles):
    errors = core.run_jobs(answer_jobs(args, cases, styles), answer_call)
    print(f"errors: {len(errors)}")


def cmd_judge(args, cases, styles):
    answers = load_answers(args, cases, styles)
    grades = grade_jobs(args, cases, answers)
    if grades:
        core.run_jobs(grades, judge.grade_call)
    jobs, _ = pair_jobs(args, cases, styles, answers)
    errors = core.run_jobs(jobs, judge.call)
    print(f"errors: {len(errors)}")


def cmd_report(args, cases, styles):
    answers = load_answers(args, cases, styles)
    by_id = {c["id"]: c for c in cases}
    _, index = pair_jobs(args, cases, styles, answers)
    verdicts, agree, judged = [], 0, 0
    for agent, case_id, a, b, paths in index:
        data = [core.read_json(p) for p, _ in paths]
        if not all(d and d["key"] == k for d, (_, k) in zip(data, paths)):
            continue
        forward, backward = data[0]["winner"], data[1]["winner"]
        judged += 1
        agree += {"1": "2", "2": "1", "tie": "tie"}[forward] == backward
        verdicts.append((agent, a, b, judge.combine(forward, backward)))
    columns = measures.installed()
    rows = []
    for agent in args.agents + ["all"]:
        points = scoring.scores([v[1:] for v in verdicts if agent in (v[0], "all")], list(styles))
        for style in styles:
            group = {"points": points[style], "rows": [
                {"case": by_id[c], "text": d["text"], "seconds": d["seconds"],
                 "grade": core.read_json(grade_path(ag, style, c))}
                for (ag, st, c), d in answers.items() if st == style and agent in (ag, "all")]}
            rows.append([agent, style] + [m.column(group) for m in columns])
    text = scoring.table(rows, ["agent", "style"] + [m.HEADER for m in columns])
    text += f"\n\nPairs judged: {judged}. Same winner in both orders: {agree}.\n"
    path = core.out_dir() / f"results-{args.cases.replace('*', 'all')}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    print(text)


def cmd_page(args, cases, styles):
    path = page.build(cases, args.specs, load_answers(args, cases, styles),
                      core.out_dir() / "blind.html")
    print(path)


def cmd_check(args, cases, styles):
    ok = True
    for agent in args.agents:
        try:
            result = isolation.check(agent)
        except Exception as exc:
            result = {"agent": agent, "ok": False, "error": str(exc)[:400]}
        print(json.dumps(result))
        core.write_json(core.out_dir() / "isolation" / f"{agent}.json", result)
        ok &= result["ok"]
    return 0 if ok else 1


COMMANDS = {"check": cmd_check, "run": cmd_run, "traps": cmd_traps, "judge": cmd_judge,
            "report": cmd_report, "page": cmd_page}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=COMMANDS)
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    parser.add_argument("--agents", type=lambda s: s.split(","), help="default: all installed")
    parser.add_argument("--cases", help="file name pattern, e.g. 'real-*' or '*'")
    parser.add_argument("--style", action="append", default=[], metavar="NAME=PATH",
                        help="add a style from a text file")
    args = parser.parse_args(argv)
    core.config(args.config)
    have = agents.installed()
    args.agents = args.agents or list(have)
    args.cases = args.cases or core.config()["cases"]
    unknown = set(args.agents) - set(have)
    if unknown:
        parser.error(f"unknown agents: {sorted(unknown)}")
    args.specs = core.style_specs(args.style)
    return COMMANDS[args.command](args, core.load_cases(args.cases), core.load_styles(args.specs))


if __name__ == "__main__":
    sys.exit(main())
