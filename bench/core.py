"""Settings, cases, styles, the answer store and the runner."""

import hashlib
import importlib
import json
import os
import pkgutil
import re
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatch
from pathlib import Path

BENCH = Path(__file__).resolve().parent
_config = {}


def config(path=None):
    """Settings from config.json, or from the file given with --config on top of it."""
    if path or not _config:
        _config.clear()
        _config.update(json.loads((BENCH / "config.json").read_text()))
        if path:
            _config.update(json.loads(Path(path).read_text()))
    return _config


def out_dir():
    return (BENCH / config()["out"]).resolve()


def pieces(package, folders):
    """{name: module} for every module file in a package folder."""
    return {m.name: importlib.import_module(f"{package}.{m.name}")
            for m in pkgutil.iter_modules(folders)}


def text(name):
    return (BENCH / "prompts" / f"{name}.txt").read_text()


def load_cases(only=None, folder=BENCH / "cases"):
    only = only or config()["cases"]
    held = config()["held_out_cases"]
    # Held-out cases are not even opened unless the pattern asks for them by name.
    paths = [p for p in sorted(folder.glob(only + ".json"))
             if only.startswith(held.rstrip("*")) or not fnmatch(p.stem, held)]
    cases = [json.loads(p.read_text()) for p in paths]
    for case in cases:
        missing = {"id", "kind", "lang", "history", "prompt", "must"} - set(case)
        if missing:
            raise ValueError(f"{case.get('id')}: missing {sorted(missing)}")
    return cases


def render_prompt(case):
    if not case["history"]:
        return case["prompt"]
    es = case["lang"] == "es"
    who = {"user": "Usuario" if es else "User", "assistant": "Tú" if es else "You"}
    turns = "\n\n".join(f"{who[t['role']]}: {t['content']}" for t in case["history"])
    head = "Antes en esta conversación:" if es else "Earlier in this conversation:"
    now = "Ahora el usuario dice:" if es else "Now the user says:"
    return f"{head}\n\n{turns}\n\n{now}\n\n{case['prompt']}"


def strip_frontmatter(text):
    return re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S).strip()


def style_specs(extra=()):
    """Entries of styles.json plus `name=path` pairs given on the command line."""
    specs = json.loads((BENCH / "styles.json").read_text())
    for item in extra:
        name, sep, path = item.partition("=")
        if not sep or not re.fullmatch(r"[\w-]+", name):
            raise ValueError(f"--style takes name=path, got {item!r}")
        specs.append({"id": name, "file": str(Path(path).expanduser().resolve())})
    return [s for s in specs if s.get("enabled", True)]


def load_styles(specs):
    """{id: system text, or None for the run without a style}."""
    styles = {}
    for spec in specs:
        if "url" in spec:
            raw = fetch(spec)
        elif "file" in spec:
            raw = (BENCH / spec["file"]).read_text()
        else:
            styles[spec["id"]] = None
            continue
        styles[spec["id"]] = text("style").format(strip_frontmatter(raw)).strip()
    return styles


def fetch(spec):
    """Download third-party style text once, from a fixed commit, into an ignored folder."""
    path = out_dir() / "third_party" / f"{spec['id']}.md"
    if not path.exists():
        with urllib.request.urlopen(spec["url"], timeout=30) as res:
            data = res.read()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != spec["sha256"]:
        raise ValueError(f"{spec['id']}: checksum does not match, delete {path}")
    return data.decode()


def digest(*parts):
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:16]


def read_json(path):
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}-{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    tmp.replace(path)


def run_jobs(jobs, call, log=print):
    """Run missing jobs, a few at a time, saving each result as it arrives.

    A job is (group, path, key, meta, args). A file with the same key is reused. A group
    that fails three times in a row is dropped, so a spent quota does not stop the rest.
    """
    todo = [j for j in jobs if (read_json(j[1]) or {}).get("key") != j[2]]
    log(f"{len(jobs)} jobs, {len(jobs) - len(todo)} already done, {len(todo)} to run")
    failures, lock, done, errors = {}, threading.Lock(), [0], []

    def one(job):
        group, path, key, meta, args = job
        with lock:
            if failures.get(group, 0) >= config()["max_failures_in_a_row"]:
                errors.append((group, path.stem, "skipped after repeated failures"))
                return
        try:
            result = call(*args)
        except Exception as exc:  # one bad call must not lose the run
            with lock:
                failures[group] = failures.get(group, 0) + 1
                errors.append((group, path.stem, str(exc)))
                log(f"FAIL {group} {path.stem}: {str(exc)[:300]}")
            return
        write_json(path, {"key": key, **meta, **result})
        with lock:
            failures[group] = 0
            done[0] += 1
            if done[0] % 10 == 0 or done[0] == len(todo):
                log(f"{done[0]}/{len(todo)}")

    with ThreadPoolExecutor(config()["workers"]) as pool:
        list(pool.map(one, todo))
    return errors
