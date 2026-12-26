"""OpenCode. All permissions denied; its database shows the instructions it sent."""

import json
import os
import sqlite3
from pathlib import Path

from sandbox import REAL_HOME, fail, run_cli

FAMILY = "deepseek"
MODEL = "opencode-go/deepseek-v4.1-flash"


def run(box, prompt, style, model, timeout, on_events=None):
    folder = box.config / "opencode"
    folder.mkdir()
    (folder / "opencode.json").write_text(json.dumps(
        {"permissions": [{"action": "*", "resource": "*", "effect": "deny"}]}))
    if style:
        (folder / "AGENTS.md").write_text(style)
    # The data folder stays real: the login and the session database live there.
    env = box.env(
        XDG_CONFIG_HOME=str(box.config), XDG_STATE_HOME=str(box.state),
        XDG_DATA_HOME=os.environ.get("XDG_DATA_HOME", str(REAL_HOME / ".local/share")),
        XDG_CACHE_HOME=os.environ.get("XDG_CACHE_HOME", str(REAL_HOME / ".cache")),
    )
    cmd = ["opencode", "run", "--standalone", "--archived", "--format", "json", "-m", model]
    proc = run_cli(cmd, box, env, timeout, stdin=prompt)
    events = []
    for line in proc.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    if on_events:
        on_events(events)
    texts = [e["part"] for e in events if e.get("type") == "text"]
    if proc.returncode or not texts:
        fail(proc)
    last = texts[-1]["messageID"]
    return "\n".join(p["text"] for p in texts if p["messageID"] == last)


def probe(box, prompt, style, model, timeout):
    events = []
    reply = run(box, prompt, style, model, timeout, on_events=events.extend)
    session = events[0]["sessionID"]
    data = Path(os.environ.get("XDG_DATA_HOME", REAL_HOME / ".local/share"))
    db = sqlite3.connect(f"file:{data / 'opencode/opencode.db'}?mode=ro", uri=True)
    sent = []
    for (values,) in db.execute(
            "select initial_values from instruction_state where session_id=?", (session,)):
        for digest in json.loads(values).values():
            sent += [str(v) for (v,) in db.execute(
                "select value from instruction_blob where hash=?", (digest,))]
    db.close()
    return reply, "\n".join(sent)
