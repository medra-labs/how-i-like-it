"""Coding agents, one file each. Add or delete a file in this folder to add or remove one.

An agent module has:
  FAMILY   model family, so a judge never grades its own
  MODEL    default model, can be changed in config.json
  run(box, prompt, style, model, timeout) -> answer text
  probe(box, prompt, style, model, timeout) -> (answer text, everything seen going to the model)
"""

import time

import core
from sandbox import AgentError, Sandbox


def installed():
    """{name: module} for the files in this folder, minus those switched off in the config."""
    settings = core.config()["agents"]
    return {name: module for name, module in core.pieces(__name__, __path__).items()
            if settings.get(name, {}).get("enabled", True)}


def model_of(name):
    return core.config()["agents"].get(name, {}).get("model") or installed()[name].MODEL


def family_of(name):
    return installed()[name].FAMILY


def ask(agent, prompt, style=None):
    """Return (text, seconds). Raises AgentError."""
    box = Sandbox()
    start = time.monotonic()
    try:
        text = installed()[agent].run(box, prompt, style, model_of(agent),
                                      core.config()["timeout_seconds"]).strip()
    finally:
        box.close()
    if not text:
        raise AgentError("empty answer")
    return text, round(time.monotonic() - start, 1)
