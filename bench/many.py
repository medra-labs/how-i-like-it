#!/usr/bin/env python3
"""Does the file stay short after 40 corrections? One person, `people/many.json`, one new Codex session for each.

Prints the file at the end and how many rules there were after each correction. A person reads it against must_stay
and must_go.
"""

import json
import subprocess
import sys

import core
from sandbox import REAL_HOME, Sandbox, run_cli

REPO = core.BENCH.parent
BEFORE = "En tu respuesta anterior a mi pregunta sobre el proyecto hiciste lo que comento ahora. No hay archivos que mirar.\n\n"


def main(model="gpt-6-luna"):
    person, box = json.loads((core.BENCH / "people/many.json").read_text()), Sandbox()
    try:
        codex = box.home / ".codex"
        codex.mkdir()
        login = codex / "auth.json"
        login.symlink_to(REAL_HOME / ".codex/auth.json")
        box.logins.append((login, REAL_HOME / ".codex/auth.json"))
        env = box.env(LANG="es_ES.UTF-8")
        subprocess.run(["node", str(REPO / "install.mjs")], env=env, check=True, capture_output=True)
        mine = box.home / ".config/how-i-like-it/me.md"
        sync = ["node", str(box.home / ".agents/skills/how-i-like-it/scripts/sync.mjs"), "status"]
        steps = []
        for n, text in enumerate(person["corrections"], 1):
            last = box.root / "last.txt"
            last.unlink(missing_ok=True)
            proc = run_cli(["codex", "exec", "--ephemeral", "-m", model, "--skip-git-repo-check", "-s", "workspace-write",
                            "--add-dir", str(mine.parent), "--add-dir", str(codex), "-o", str(last), "-"],
                           box, env, core.config()["timeout_seconds"], stdin=BEFORE + text)
            said = last.read_text() if last.exists() else f"FAILED {proc.stderr[-300:]}"
            state = subprocess.run(sync, env=env, capture_output=True, text=True).stdout
            count = mine.read_text().split("## Learning")[0].count("\n- ")
            steps.append({"n": n, "text": text, "said": said, "rules": count, "file": mine.read_text(), "status": state})
            print(n, count, "|", text[:60], "|", said[-160:].replace("\n", " "), flush=True)
            core.write_json(core.out_dir() / "many.json", {"steps": steps})
            if said.startswith("FAILED"):
                return 1
        print(mine.read_text())
        return 0
    finally:
        box.close()


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
