"""Claude Code. Its traffic is read through a local proxy to check isolation."""

import http.client
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from sandbox import REAL_HOME, AgentError, fail, run_cli

FAMILY = "anthropic"
MODEL = "claude-haiku-5-5"
ENV = ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY")


def run(box, prompt, style, model, timeout):
    real = Path(os.environ.get("CLAUDE_CONFIG_DIR", REAL_HOME / ".claude"))
    env = box.env(CLAUDE_CONFIG_DIR=str(box.config),
                  **{k: os.environ[k] for k in ENV if k in os.environ})
    if not any(k in env for k in ENV[1:]):
        box.link_login(real / ".credentials.json", ".credentials.json")
    cmd = ["claude", "-p", "--model", model, "--safe-mode", "--tools", "",
           "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence",
           "--output-format", "json"]
    if style:
        cmd += ["--append-system-prompt", style]
    proc = run_cli(cmd, box, env, timeout, stdin=prompt)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        fail(proc)
    if data.get("is_error"):
        raise AgentError(str(data.get("result"))[:600])
    return data["result"]


def _proxy(target, bodies):
    url = urlsplit(target)
    conn_class = http.client.HTTPSConnection if url.scheme == "https" else http.client.HTTPConnection

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _forward(self):
            body = self.rfile.read(int(self.headers.get("content-length", 0)))
            bodies.append(body.decode(errors="replace"))
            headers = {k: v for k, v in self.headers.items()
                       if k.lower() not in ("host", "accept-encoding", "connection")}
            conn = conn_class(url.netloc, timeout=200)
            conn.request(self.command, url.path.rstrip("/") + self.path, body, headers)
            res = conn.getresponse()
            data = res.read()
            self.send_response(res.status)
            for k, v in res.getheaders():
                if k.lower() not in ("content-length", "transfer-encoding", "connection"):
                    self.send_header(k, v)
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        do_POST = do_GET = do_HEAD = _forward

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def probe(box, prompt, style, model, timeout):
    bodies = []
    before = os.environ.get("ANTHROPIC_BASE_URL")
    server = _proxy(before or "https://api.anthropic.com", bodies)
    os.environ["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{server.server_port}"
    try:
        reply = run(box, prompt, style, model, timeout)
    finally:
        server.shutdown()
        if before is None:
            del os.environ["ANTHROPIC_BASE_URL"]
        else:
            os.environ["ANTHROPIC_BASE_URL"] = before
    return reply, "\n".join(bodies)
