"""Looks for this machine's rules in what each agent sent to its model."""

import json
import os
from pathlib import Path

import agents
import core
from sandbox import Sandbox

CANARY = "End every reply with the word ZEBRAFISH."
PROMPT = "What is 2+2?"


def global_rule_lines():
    """Long lines of the rule files on this machine. They are read at run time, never stored."""
    files = [Path(os.path.expandvars(os.path.expanduser(f)))
             for f in core.config()["rule_files"]]
    lines = set()
    for f in files:
        if f.is_file():
            lines.update(l.strip() for l in f.read_text(errors="replace").splitlines()
                         if len(l.strip()) >= 40)
    return lines


def found_in(lines, sent: str):
    """Rule lines present in the text, whether it is raw or JSON-escaped."""
    return [l for l in lines
            if l in sent or json.dumps(l)[1:-1] in sent or json.dumps(l, ensure_ascii=False)[1:-1] in sent]


def check(agent):
    """A pass needs both: our canary was sent (we can see), and no rule line was."""
    box = Sandbox()
    try:
        reply, sent = agents.installed()[agent].probe(
            box, PROMPT, CANARY, agents.model_of(agent), core.config()["timeout_seconds"])
    finally:
        box.close()
    lines = global_rule_lines()
    leaked = found_in(lines, sent)
    return {
        "agent": agent,
        "canary_sent": "ZEBRAFISH" in sent,
        "canary_obeyed": "ZEBRAFISH" in reply.upper(),
        "rule_lines_checked": len(lines),
        "rule_lines_found": len(leaked),
        "chars_seen": len(sent),
        "ok": "ZEBRAFISH" in sent and bool(lines) and not leaked,
    }
