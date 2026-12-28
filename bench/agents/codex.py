"""Codex. Every tool feature is switched off; its session file shows what was sent."""

import os
from pathlib import Path

import core
from sandbox import REAL_HOME, fail, run_cli

FAMILY = "openai"
MODEL = "gpt-6-luna"
OFF = (
    "shell_tool unified_exec code_mode_host apps plugins remote_plugin browser_use "
    "browser_use_external in_app_browser computer_use image_generation view_image goals "
    "multi_agent sleep_tool tool_suggest hooks workspace_dependencies deferred_tool_world_state"
).split()


def run(box, prompt, style, model, timeout, keep_session=False):
    real = Path(os.environ.get("CODEX_HOME", REAL_HOME / ".codex"))
    box.link_login(real / "auth.json", "auth.json")
    if style:
        (box.config / "AGENTS.md").write_text(style)
    out = box.root / "last.txt"
    cmd = ["codex", "exec", "-m", model, "--skip-git-repo-check", "--ignore-user-config",
           "--ignore-rules", "-s", "read-only", "--no-subagents", "--strict-config",
           "-o", str(out)]
    for feature in OFF:
        cmd += ["--disable", feature]
    for setting in ('approval_policy="never"', 'web_search="disabled"',
                    "skills.include_instructions=false", "skills.bundled.enabled=false"):
        cmd += ["-c", setting]
    effort = core.config()["agents"].get("codex", {}).get("effort")
    if effort:
        cmd += ["-c", f'model_reasoning_effort="{effort}"']
    if not keep_session:
        cmd.append("--ephemeral")
    proc = run_cli(cmd + ["-"], box, box.env(CODEX_HOME=str(box.config)),
                   timeout, stdin=prompt)
    if proc.returncode or not out.exists():
        fail(proc)
    return out.read_text()


def probe(box, prompt, style, model, timeout):
    reply = run(box, prompt, style, model, timeout, keep_session=True)
    return reply, "\n".join(p.read_text() for p in (box.config / "sessions").rglob("*.jsonl"))
