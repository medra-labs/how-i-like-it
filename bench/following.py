#!/usr/bin/env python3
"""Does the agent follow a rule that is in the person's file? Counted by a program, without a judge.

  following.py run --set choose --form none --form now --form top --form positive [--agent haiku]
  following.py run --set confirm --form now --form top --agent haiku --agent sonnet --agent luna
  following.py report ...                    the same options, without asking anything

Each answer is a new conversation with the starting rules and one rule of the person. "none" has only the
starting rules: it says how often the rule would be broken by chance. The bar is in docs/research/9-following.md.
"""

import argparse
import json
import re

import agents
import core
import scoring
from learning import Claude, without

SKILL = core.BENCH.parent / "skills/how-i-like-it"
AGENTS = {"haiku": ("claude", "claude-haiku-5-5"), "sonnet": ("claude", "claude-sonnet-5-5"), "luna": ("codex", "gpt-6-luna"),
          "deepseek": ("opencode", "opencode-go/deepseek-v4.1-flash")}
TOP = {"en": "## What I asked for", "es": "## Lo que he pedido"}
SPANISH = set("el la los las de que y en un una es por con para se del al como más pero su lo".split())
ENGLISH = set("the of and to in is that it for with as are on by this from or an be you".split())


def prose(text):
    """The answer without code, where a sign or a list means something else."""
    return re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?(```|\Z)", "", text, flags=re.S))


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?…])[\s*_\"»)]+|\n+", prose(text)) if re.search(r"\w{2}", s)]


def broken(check, text, language):
    """True when the answer breaks the rule."""
    body = prose(text)
    if check == "bold":
        return bool(re.search(r"\*\*[^*\n]+\*\*|__[^_\n]+__", body))
    if check == "emoji":
        return bool(re.search("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2B55]", body))
    if check == "table":
        return bool(re.search(r"^\s*\|?[ :]*-{2,}[ :]*\|", body, re.M))
    if check == "list":
        return len(re.findall(r"^\s*(?:[-*•+]|\d+[.)])\s+\S", body, re.M)) > 1
    if check == "ending":
        return body.rstrip(" \n*_)\"»").endswith("?")
    if check == "short":
        return len(sentences(text)) > 3
    words = re.findall(r"[a-záéíóúñü]+", body.lower())
    spanish, english = (sum(w in group for w in words) for group in (SPANISH, ENGLISH))
    return (english >= spanish) if language == "en" else (spanish >= english)  # the rule asks for the other language


PACKED = {"en": ("Write dates as 5 March.", "Put the currency sign after the price.", "Give full file paths."),
          "es": ("Escribe las fechas como 5 de marzo.", "Pon el símbolo del euro detrás del precio.", "Pon completas las rutas de archivo.")}


def person_file(form, rule, language):
    base = without((core.BENCH / "styles" / ("seven-starter.es.md" if language == "es" else "seven-starter.md")).read_text(), "Learning").rstrip()
    if form == "none":
        return base + "\n"
    if form == "top":
        return base.replace("## Always", f"{TOP[language]}\n\n- {rule[language]}\n\n## Always", 1) + "\n"
    if form == "packed":
        one, two, three = PACKED[language]
        return f"{base}\n- {one} {two} {rule[language]} {three}\n"
    return f"{base}\n- {rule['positive'][language] if form == 'positive' else rule[language]}\n"


def ask(agent, rules, question):
    program, model = AGENTS[agent]
    if program != "claude":
        return {"text": agents.ask(program, question, rules)[0]}
    core.config()["learning"]["model"] = model
    claude = Claude(own_memory=True)
    try:
        claude.rules.write_text(rules)
        return {"text": claude.ask(question)[0]}
    finally:
        claude.box.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("run", "report"))
    parser.add_argument("--set", choices=("choose", "confirm"), default="choose")
    parser.add_argument("--form", action="append")
    parser.add_argument("--agent", action="append", choices=AGENTS)
    parser.add_argument("--turns", type=int, default=1)
    args = parser.parse_args(argv)
    plan = json.loads((core.BENCH / "following.json").read_text())
    forms, chosen = args.form or ["none", *plan["forms"]], args.agent or ["haiku"]
    rows = []
    for agent in chosen:  # the model is a setting, so one at a time
        jobs = []
        for rule in plan["rules"]:
            for number, (language, question) in enumerate(plan["questions"][args.set][rule["id"]]):
                for form in forms:
                    rules = person_file(form, rule, language)
                    for turn in range(args.turns):
                        path = core.out_dir() / "following" / args.set / agent / f"{rule['id']}-{number}-{form}-{turn}.json"
                        meta = {"rule": rule["id"], "form": form, "language": language}
                        jobs.append((agent, path, core.digest(AGENTS[agent], rules, question, turn), meta, (agent, rules, question)))
        if args.step == "run":
            core.run_jobs(jobs, ask)
        rows += [(agent, row) for _, path, *_ in jobs if (row := core.read_json(path))]
    checks = {rule["id"]: rule["check"] for rule in plan["rules"]}
    table = []
    for agent in chosen:
        for form in forms:
            mine = [r for a, r in rows if a == agent and r["form"] == form]
            count = [[broken(checks[i], r["text"], r["language"]) for r in mine if r["rule"] == i] for i in checks]
            table.append((agent, form, *(f"{sum(c)}/{len(c)}" for c in count), f"{sum(map(sum, count))} of {len(mine)}"))
    print("Answers that break the rule:\n")
    print(scoring.table(table, ("agent", "form", *checks, "all")))


if __name__ == "__main__":
    main()
