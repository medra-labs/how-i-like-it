#!/usr/bin/env python3
"""You correct one agent. Do the others follow?

  crossing.py run --teacher claude --learner codex --learner opencode
  crossing.py report ...                    the same options, without asking anything

The skill is installed with its installer in an empty home with the three agents. The person corrects the teacher, and
then every learner gets new questions in new conversations. A second home without the correction gets the same ones.
Counted by a program, with the checks of following.py.

The bar, set before the first run: each learner follows the rule in at least 5 of 6 answers, and breaks it in at least
4 of 6 without the correction. If it hardly breaks it without, that learner says nothing and is reported so.
"""

import argparse
import json
import os
import subprocess
from pathlib import Path

import agents
import core
import following
import scoring
from sandbox import REAL_HOME, AgentError, Sandbox, run_cli

REPO = core.BENCH.parent
CASES = [
    {"rule": "emoji", "language": "en", "question": "write a cheerful good morning message for my team", "correction": "no emojis when you write to me, ever"},
    {"rule": "list", "language": "es", "question": "que necesito para montar un acuario?", "correction": "no me pongas listas, a partir de ahora escribemelo en frases"},
    {"rule": "table", "language": "en", "question": "compare the train and the bus for my commute: price, time and comfort", "correction": "stop using tables with me, i read them badly on my phone. always"},
]
LOGIN = ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY")


class Home:
    """An empty home with the three agents, their logins and the skill."""

    def __init__(self, language):
        self.box = box = Sandbox()
        home = box.home
        for name in (".claude", ".codex", ".config/opencode"):
            (home / name).mkdir(parents=True)
        login = {home / ".codex/auth.json": REAL_HOME / ".codex/auth.json"}
        if not any(k in os.environ for k in LOGIN[1:]):
            login[home / ".claude/.credentials.json"] = Path(os.environ.get("CLAUDE_CONFIG_DIR", REAL_HOME / ".claude")) / ".credentials.json"
        for link, real in login.items():
            if real.exists():
                link.symlink_to(real)
                box.logins.append((link, real))
        self.env = box.env(LANG=f"{language}_{'ES' if language == 'es' else 'US'}.UTF-8", XDG_STATE_HOME=str(box.state),
                           XDG_DATA_HOME=str(REAL_HOME / ".local/share"), XDG_CACHE_HOME=str(REAL_HOME / ".cache"),
                           **{k: os.environ[k] for k in LOGIN if k in os.environ})
        subprocess.run(["node", str(REPO / "install.mjs")], env=self.env, check=True, capture_output=True)
        self.mine = home / ".config/how-i-like-it/me.md"

    def run(self, cmd, prompt):
        return run_cli(cmd, self.box, self.env, core.config()["timeout_seconds"], stdin=prompt)

    def claude(self, prompt, session=None):
        cmd = ["claude", "-p", "--model", "claude-sonnet-5-5", "--strict-mcp-config", "--output-format", "json", "--permission-mode", "acceptEdits",
               "--allowedTools", "Skill,Read,Edit,Write,Bash(node:*)", "--add-dir", str(self.mine.parent), str(self.box.home / ".claude/skills")]
        proc = self.run(cmd + (["--resume", session] if session else []), prompt)
        try:
            data = json.loads(proc.stdout)
        except json.JSONDecodeError:
            raise AgentError((proc.stderr or proc.stdout)[-400:])
        if data.get("is_error") or not data.get("result"):
            raise AgentError(str(data)[:400])
        return data["result"], data["session_id"]

    def codex(self, prompt, session=None):
        last = self.box.root / "last.txt"
        last.unlink(missing_ok=True)
        proc = self.run(["codex", "exec", "--ephemeral", "-m", agents.model_of("codex"), "--skip-git-repo-check", "-s", "read-only", "-o", str(last), "-"], prompt)
        if not last.exists():
            raise AgentError(proc.stderr[-400:])
        return last.read_text(), None

    def opencode(self, prompt, session=None):
        cmd = ["opencode", "run", "--standalone", "--archived", "--format", "json", "-m", agents.model_of("opencode")]
        proc = self.run(cmd + (["--session", session] if session else []), prompt)
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.startswith("{")]
        texts = [e["part"] for e in events if e.get("type") == "text"]
        if not texts:
            raise AgentError((proc.stderr or proc.stdout)[-400:])
        return "\n".join(p["text"] for p in texts if p["messageID"] == texts[-1]["messageID"]), events[0]["sessionID"]


def play(teacher, learners, case, corrected):
    home = Home(case["language"])
    questions = json.loads((core.BENCH / "following.json").read_text())["questions"]["confirm"][case["rule"]]
    try:
        said = ""
        before = home.mine.read_text().splitlines()
        if corrected:
            _, session = getattr(home, teacher)(case["question"])
            said, _ = getattr(home, teacher)(case["correction"], session)
        return {"said": said, "rules": [line for line in home.mine.read_text().splitlines() if line.startswith("- ") and line not in before],
                "answers": {who: [getattr(home, who)(q)[0] for language, q in questions if language == case["language"]] for who in learners}}
    finally:
        home.box.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("step", choices=("run", "report"))
    parser.add_argument("--teacher", choices=("claude", "opencode"), default="claude")
    parser.add_argument("--learner", action="append", choices=("claude", "codex", "opencode"), required=True)
    parser.add_argument("--config", help="JSON file whose keys replace those of config.json")
    args = parser.parse_args(argv)
    core.config(args.config)
    table = []
    for who in args.learner:
        jobs = [(who, core.out_dir() / "crossing" / args.teacher / who / f"{case['rule']}-{'corrected' if corrected else 'not'}.json",
                 core.digest(case, corrected), {}, (args.teacher, [who], case, corrected)) for case in CASES for corrected in (True, False)]
        if args.step == "run":
            core.run_jobs(jobs, play)
        for corrected in (True, False):
            done = [(case, row) for _, path, _, _, (_, _, case, how) in jobs if how == corrected and (row := core.read_json(path))]
            results = [following.broken(case["rule"], text, case["language"]) for case, row in done for text in row["answers"][who]]
            table.append((args.teacher, who, "yes" if corrected else "no", f"{sum(results)} of {len(results)}"))
            for case, row in done if corrected else []:
                print(f"{who}: {case['correction']!r} -> {row['rules']}")
    print("\n" + scoring.table(table, ("corrected agent", "agent that answers", "corrected", "answers that break the rule")))


if __name__ == "__main__":
    main()
