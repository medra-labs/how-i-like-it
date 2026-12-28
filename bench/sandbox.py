"""Temporary folders and process handling shared by the agents.

Every call gets a new temporary HOME, config folder and working folder. The only thing
taken from the real setup is the login.
"""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

REAL_HOME = Path.home()
PASS_ENV = ("PATH", "LANG", "SSL_CERT_FILE", "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY")
class AgentError(Exception):
    pass


class Sandbox:
    """Temporary folders for one call, outside any repository."""

    def __init__(self):
        self.root = Path(tempfile.mkdtemp(prefix="stylebench-"))
        for name in ("home", "cwd", "config", "state"):
            (self.root / name).mkdir()
        self.logins = []

    def __getattr__(self, name):
        if name in ("home", "cwd", "config", "state"):
            return self.root / name
        raise AttributeError(name)

    def link_login(self, real: Path, name: str):
        if real.exists():
            link = self.config / name
            link.symlink_to(real)
            self.logins.append((link, real))

    def env(self, **extra):
        env = {k: os.environ[k] for k in PASS_ENV if k in os.environ}
        env.update(HOME=str(self.home), TERM="dumb")
        env.update(extra)
        return env

    def close(self):
        # A CLI that refreshes its token may replace the link with a new file.
        # Keep that token, or the real login stops working.
        for link, real in self.logins:
            if link.is_file() and not link.is_symlink():
                shutil.copy2(link, real)
        shutil.rmtree(self.root, ignore_errors=True)


def run_cli(cmd, box, env, timeout, stdin=None):
    try:
        proc = subprocess.run(
            cmd, cwd=box.cwd, env=env, input=stdin or "", capture_output=True,
            text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        raise AgentError(f"timeout after {timeout}s")
    return proc


def fail(proc):
    tail = (proc.stderr.strip() or proc.stdout.strip())[-600:]
    raise AgentError(f"exit {proc.returncode}: {tail}")
