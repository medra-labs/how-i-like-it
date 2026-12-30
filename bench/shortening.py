#!/usr/bin/env python3
"""Does "Keep it short" in the person's file make the answers shorter, and what is lost?

  shortening.py run [--agent haiku]    every request with every file, each in a new conversation
  shortening.py check                  does the judge find the facts in seven answers read by a person?
  shortening.py judge                  a model from another family looks for the facts, without knowing the file
  shortening.py report                 words, counted here, facts, and the figures and names a program can look for

Facts that are warnings (bench/warnings.json, numbers of the fact in each request) are also counted apart, and "report" lists
the ones that were there with nothing and are lost with "short". The bar is in docs/research/10-keep-it-short.md. The requests are those of bench/requests/s*.json.
"""

import argparse
import re
import statistics

import agents
import core
import following
import scoring
from learning import parse

LINES = {"nothing": None,
         "short": {"en": "Keep it short.", "es": "Respóndeme corto."},
         "concise": {"en": "Be concise.", "es": "Sé conciso."},
         "header": {"en": "Keep it short.", "es": "Respóndeme corto."}}  # with the head of the file the skill installs


def requests():
    """[(id, language, request)] in a fixed order."""
    out = []
    for path in sorted((core.BENCH / "requests").glob("s*.json")):
        language = core.read_json(core.BENCH / "histories" / path.name)["lang"]
        out += [(f"{path.stem}-{n}", language, r) for n, r in enumerate(core.read_json(path)["requests"])]
    return out


def head(arm, language):
    """The title of the file, or for "header" all that the starter file has above its rules."""
    if arm != "header":
        return "# How to treat me\n\n"
    # The skill had a Spanish starter when this was run. It is kept here.
    starter = core.BENCH / "styles/four-starter.es.md" if language == "es" else core.BENCH.parent / "skills/how-i-like-it/assets/starter.md"
    return starter.read_text().split("## Always")[0]


def person_file(arm, language):
    return f"{head(arm, language)}## Always\n\n- {LINES[arm][language]}\n" if LINES[arm] else ""


def words(text):
    return len(text.split())


# A number, something in backticks, a name with "_" or capitals inside, or an acronym.
TOKEN = re.compile(r"`[^`]+`|\b\w+://|\b\w+_\w+\b|\d+(?:[.,:]\d+)*|\b[A-Z][a-z]+[A-Z]\w*|\b[A-Z]{2,}\w*")


def plain(text):
    """Lower case, no thousands separator, a point before the decimals."""
    text = re.sub(r"(?<=\d)[.,\u00a0\u202f](?=\d{3}(?!\d))", "", text.lower().replace("`", ""))
    return re.sub(r"(?<=\d),(?=\d)", ".", text)


def figures(fact):
    return [plain(t) for t in TOKEN.findall(fact)]


def has_figures(fact, answer):
    """All of them are there. A number has to be whole: 40 is not inside 400."""
    text = plain(answer)
    return all(re.search(rf"(?<![\d.]){re.escape(t)}(?!\.?\d)", text) if t[0].isdigit() else t in text for t in figures(fact))


def look_for_facts(judge, request, answer):
    must = "\n".join(f"{n}. {m}" for n, m in enumerate(request["must"], 1))
    quotes = parse(agents.ask(judge, core.text("facts").format(request=request["prompt"], must=must, answer=answer))[0])["present"]
    if len(quotes) != len(request["must"]):
        raise ValueError("a fact is missing")
    return {"present": [bool(q) for q in quotes], "quotes": quotes}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("run", "check", "judge", "report"))
    parser.add_argument("--agent", action="append", choices=following.AGENTS)
    parser.add_argument("--judge", default="opencode")
    parser.add_argument("--arm", action="append", choices=LINES, help="judge only these files, to spend a short quota on what matters first")
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    if args.step == "check":
        wrong = 0
        for c in core.read_json(core.BENCH / "fact_controls.json"):
            request = next(r for i, _, r in requests() if i == c["request"])
            seen = look_for_facts(args.judge, request, c["answer"])
            wrong += seen["present"][c["fact"]] != c["there"]
            print(c["request"], "is there" if c["there"] else "is not there", "| the judge copied:", repr(seen["quotes"][c["fact"]]))
        print(f"{wrong} wrong")
        return wrong > 0
    warnings = core.read_json(core.BENCH / "warnings.json")
    table, total, lost, found = [], {}, [], {}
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
                            (args.judge, by_id[k[1]][1], text)) for k, text in texts.items() if not args.arm or k[0] in args.arm], look_for_facts)
        for arm in LINES:
            both = [i for i in by_id if (arm, i) in texts and ("nothing", i) in texts]
            if not both:
                continue
            mine, base = ({i: words(texts[a, i]) for i in both} for a in (arm, "nothing"))
            cut = {lang: 1 - statistics.median(mine[i] for i in ids) / statistics.median(base[i] for i in ids)
                   for lang in ("all", "en", "es") if (ids := [i for i in both if lang in ("all", by_id[i][0])])}
            for i in by_id:
                if all((a, i) in texts for a in LINES):  # the same requests in every line
                    for m in by_id[i][1]["must"]:
                        if figures(m):
                            count = found.setdefault(arm, [0, 0])
                            count[0] += has_figures(m, texts[arm, i])
                            count[1] += 1
            graded = [i for i in both if jobs[arm, i][1].with_suffix(".facts").exists() and jobs["nothing", i][1].with_suffix(".facts").exists()]
            here, there = ([x for i in graded for x in core.read_json(jobs[a, i][1].with_suffix(".facts"))["present"]] for a in (arm, "nothing"))
            for i in graded:
                now, before = (core.read_json(jobs[a, i][1].with_suffix(".facts"))["present"] for a in (arm, "nothing"))
                for n, (x, y) in enumerate(zip(now, before)):
                    for kind in ["all"] + ["warnings"] * (n in warnings.get(i, [])):
                        count = total.setdefault((arm, kind), [0, 0, 0])
                        count[:] = count[0] + x, count[1] + y, count[2] + 1
                    if arm in ("short", "header") and y and not x and n in warnings.get(i, []):
                        lost.append(f"- {arm} {agent} {i}: {by_id[i][1]['must'][n]}")
            table.append((agent, arm, len(both), statistics.median(mine.values()), *(f"{cut[k]:.0%}" if k in cut else "-" for k in ("all", "en", "es")),
                          sum(mine[i] < base[i] for i in both),
                          f"{sum(here)} of {len(here)}" if here else "-", f"{100 * (sum(here) - sum(there)) / len(here):+.1f}" if here else "-"))
    print(scoring.table(table, ("model", "line", "answers", "words, median", "cut", "cut, English", "cut, Spanish", "shorter than nothing", "facts", "points")))
    if found:
        print("\nFacts with a figure or a name, looked for by a program. It does not decide the bar:\n\n" + scoring.table(
            [(arm, f"{a} of {n}", f"{100 * (a - found['nothing'][0]) / n:+.1f}") for arm, (a, n) in found.items()], ("line", "found", "points against nothing")))
    if total:
        print("\nSum of the models:\n\n" + scoring.table([(*k, f"{a} of {n}", f"{b} of {n}", f"{100 * (a - b) / n:+.1f}") for k, (a, b, n) in total.items()],
                                                       ("line", "facts", "present", "with nothing", "points")))
        print("\nWarnings lost against nothing:\n" + "\n".join(lost))


if __name__ == "__main__":
    raise SystemExit(main())
