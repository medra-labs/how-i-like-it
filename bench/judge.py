"""The judge: any installed agent, asked about answers of another model family.

It compares pairs blind in both orders, and checks facts where a case has no regex.
"""

import json
import re

import agents
import core


def judge_for(agent):
    """First judge in the config that is installed and from another family, or None."""
    have = agents.installed()
    for name in core.config()["judges"]:
        if name in have and have[name].FAMILY != have[agent].FAMILY:
            return name
    return None


def build(case, first, second):
    must = "\n".join(f"- {m}" for m in case["must"])
    return core.text("pair").format(request=core.render_prompt(case), must=must, first=first, second=second)


def parse(text):
    # Decode from each "{" so braces inside the reason do not cut the object short.
    for match in re.finditer(r"\{", text):
        try:
            data, _ = json.JSONDecoder().raw_decode(text, match.start())
        except json.JSONDecodeError:
            continue
        if str(data.get("winner")) in ("1", "2", "tie"):
            return {"winner": str(data["winner"]), "why": data.get("why", "")}
    raise ValueError(f"no verdict in: {text[:200]!r}")


def call(judge, prompt):
    text, seconds = agents.ask(judge, prompt)
    return {**parse(text), "seconds": seconds}


def combine(forward, backward):
    """Winner of a pair shown as (a, b) and then (b, a): 'a', 'b' or 'tie'."""
    first = {"1": "a", "2": "b", "tie": "tie"}[forward]
    second = {"1": "b", "2": "a", "tie": "tie"}[backward]
    if first == second:
        return first
    if "tie" in (first, second):
        return first if second == "tie" else second
    return "tie"

def grade_call(judge, case, answer):
    must = "\n".join(f"{i + 1}. {m}" for i, m in enumerate(case["must"]))
    text, seconds = agents.ask(judge, core.text("grade").format(
        request=core.render_prompt(case), must=must, answer=answer))
    data = json.loads(text[text.index("{"):text.rindex("}") + 1])
    if len(data["present"]) != len(case["must"]):
        raise ValueError("grader returned the wrong number of facts")
    return {"present": [bool(x) for x in data["present"]],
            "answer_line": data.get("answer_line"), "seconds": seconds}
