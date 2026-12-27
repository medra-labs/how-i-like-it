#!/usr/bin/env python3
"""Does "Keep it short" in the person's file make the answers shorter, and what is lost?

  shortening.py run [--agent haiku]    every request with every file, each in a new conversation
  shortening.py judge                  a model from another family looks for the facts, without knowing the file
  shortening.py report                 words, counted here, and facts

The bar is in docs/research/10-keep-it-short.md. The requests are those of bench/requests/s*.json.
"""

import argparse
import statistics

import agents
import core
import following
import scoring
from learning import parse

LINES = {"nothing": None,
         "short": {"en": "Keep it short.", "es": "Respóndeme corto."},
         "concise": {"en": "Be concise.", "es": "Sé conciso."}}


def requests():
    """[(id, language, request)] in a fixed order."""
    out = []
    for path in sorted((core.BENCH / "requests").glob("s*.json")):
        language = core.read_json(core.BENCH / "histories" / path.name)["lang"]
        out += [(f"{path.stem}-{n}", language, r) for n, r in enumerate(core.read_json(path)["requests"])]
    return out


def person_file(arm, language):
    return f"# How to treat me\n\n## Always\n\n- {LINES[arm][language]}\n" if LINES[arm] else ""


def words(text):
    return len(text.split())


def look_for_facts(judge, request, answer):
    must = "\n".join(f"{n}. {m}" for n, m in enumerate(request["must"], 1))
    quotes = parse(agents.ask(judge, core.text("facts").format(request=request["prompt"], must=must, answer=answer))[0])["present"]
    if len(quotes) != len(request["must"]):
        raise ValueError("a fact is missing")
    return {"present": [bool(q) for q in quotes], "quotes": quotes}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("run", "judge", "report"))
    parser.add_argument("--agent", action="append", choices=following.AGENTS)
    parser.add_argument("--judge", default="opencode")
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    table = []
    for agent in args.agent or ["haiku", "sonnet"]:
        program = following.AGENTS[agent][0]
        if args.step == "judge" and agents.family_of(program) == agents.family_of(args.judge):
            parser.error("the judge has to be from another family")
        jobs = {(arm, i): (agent, core.out_dir() / "shortening" / agent / arm / f"{i}.json",
                           core.digest(following.AGENTS[agent], person_file(arm, language), request["prompt"]), {},
                           (agent, person_file(arm, language), request["prompt"]))
                for i, language, request in requests() for arm in LINES}
        if args.step == "run":
            core.run_jobs(list(jobs.values()), following.ask)
        texts = {k: row["text"] for k, job in jobs.items() if (row := core.read_json(job[1]))}
        by_id = {i: (language, request) for i, language, request in requests()}
        if args.step == "judge":
            core.run_jobs([(args.judge, jobs[k][1].with_suffix(".facts"), core.digest(agents.model_of(args.judge), core.text("facts"), by_id[k[1]][1]["must"], text), {},
                            (args.judge, by_id[k[1]][1], text)) for k, text in texts.items()], look_for_facts)
        for arm in LINES:
            both = [i for i in by_id if (arm, i) in texts and ("nothing", i) in texts]
            if not both:
                continue
            mine, base = ({i: words(texts[a, i]) for i in both} for a in (arm, "nothing"))
            cut = {lang: 1 - statistics.median(mine[i] for i in ids) / statistics.median(base[i] for i in ids)
                   for lang in ("all", "en", "es") if (ids := [i for i in both if lang in ("all", by_id[i][0])])}
            graded = [i for i in both if jobs[arm, i][1].with_suffix(".facts").exists() and jobs["nothing", i][1].with_suffix(".facts").exists()]
            here, there = ([x for i in graded for x in core.read_json(jobs[a, i][1].with_suffix(".facts"))["present"]] for a in (arm, "nothing"))
            table.append((agent, arm, len(both), statistics.median(mine.values()), *(f"{cut[k]:.0%}" if k in cut else "-" for k in ("all", "en", "es")),
                          sum(mine[i] < base[i] for i in both),
                          f"{sum(here)} of {len(here)}" if here else "-", f"{100 * (sum(here) - sum(there)) / len(here):+.1f}" if here else "-"))
    print(scoring.table(table, ("model", "line", "answers", "words, median", "cut", "cut, English", "cut, Spanish", "shorter than nothing", "facts", "points")))


if __name__ == "__main__":
    main()
