"""Grok. Its session folder shows the system prompt and messages it sent."""

import json
import os
from pathlib import Path

from sandbox import REAL_HOME, AgentError, fail, run_cli

FAMILY = "xai"
MODEL = "grok-4.5"


def run(box, prompt, style, model, timeout):
    real = Path(os.environ.get("GROK_HOME", REAL_HOME / ".grok"))
    box.link_login(real / "auth.json", "auth.json")
    prompt_file = box.root / "prompt.txt"
    prompt_file.write_text(prompt)
    # `--tools ""` is ignored, so allow one tool and then remove it with the two meta tools.
    cmd = ["grok", "--prompt-file", str(prompt_file), "-m", model, "--tools", "read_file",
           "--disallowed-tools", "read_file,search_tool,use_tool", "--disable-web-search",
           "--no-subagents", "--no-memory", "--no-plan", "--max-turns", "1",
           "--output-format", "json"]
    if style:
        cmd += ["--rules", style]
    proc = run_cli(cmd, box, box.env(GROK_HOME=str(box.config)), timeout)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        fail(proc)
    if data.get("is_error") or data.get("type") == "error" or data.get("stopReason") != "end_turn":
        raise AgentError(str(data.get("message") or data.get("stopReason"))[:600])
    return data["text"]


def probe(box, prompt, style, model, timeout):
    reply = run(box, prompt, style, model, timeout)
    names = ("system_prompt.txt", "chat_history.jsonl", "prompt_context.json")
    return reply, "\n".join(p.read_text() for p in (box.config / "sessions").rglob("*")
                             if p.name in names)
