#!/usr/bin/env node
// The skill had this script until 30 December 2026, and the tests in bench/ still use it.
// Shows the past conversations that one agent keeps on this machine: what the person typed and how
// the answer just before it looked. Without --read it only says which ones there are.
// Changes nothing and sends nothing. What it learned about the two formats comes also from
// https://github.com/Julien-Decoen/say-it-once and https://github.com/Insipid5/sayitonce (both MIT).

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { expand } from "../skills/how-i-like-it/scripts/sync.mjs";

const DAY = 24 * 60 * 60 * 1000;
/** Text that the programs write in the person's place. */
const NOT_TYPED = /^\s*(<(command-|local-command|system-reminder|task-notification|environment_context|user_instructions|turn_aborted)|Caveat:|\[Request interrupted|This session is being continued)/;

const texts = (content) => (typeof content === "string" ? [content]
  : (Array.isArray(content) ? content : []).filter((part) => /^(text|input_text|output_text)$/i.test(part?.type)).map((part) => part.text));

/** Each reader turns one line of a session file into { who, text } or { cwd }, or nothing. */
const AGENTS = {
  claude: {
    folder: "${CLAUDE_CONFIG_DIR:-~/.claude}/projects",
    parse(line) {
      if (line.isSidechain || line.isMeta || line.isCompactSummary) return null;
      if (line.origin?.kind && line.origin.kind !== "human") return null;
      if (!["user", "assistant"].includes(line.type)) return null;
      return { who: line.type, text: texts(line.message?.content).join("\n"), cwd: line.cwd };
    },
  },
  codex: {
    folder: "${CODEX_HOME:-~/.codex}/sessions",
    parse({ type, payload = {} }) {
      if (type === "session_meta") return { cwd: payload.cwd };
      if (type !== "event_msg") return null;
      if (payload.type === "user_message") return { who: "user", text: payload.message };
      if (payload.type === "agent_message") return { who: "assistant", text: payload.message };
      const who = { UserMessage: "user", AgentMessage: "assistant" }[payload.item?.type];
      return payload.type === "item_completed" && who ? { who, text: texts(payload.item.content).join("\n") } : null;
    },
  },
};

function sessionFiles(folder) {
  if (!fs.existsSync(folder)) return [];
  return fs.readdirSync(folder, { recursive: true }).filter((name) => name.endsWith(".jsonl")).map((name) => path.join(folder, name));
}

/** One conversation: where it was and its messages, with the pieces of one answer joined. */
function conversation(file, parse, since) {
  const messages = [];
  let cwd = "";
  for (const raw of fs.readFileSync(file, "utf8").split("\n")) {
    let line;
    try { line = JSON.parse(raw); } catch { continue; }
    const found = line && parse(line);
    cwd ||= found?.cwd || "";
    const text = found?.text?.trim();
    if (!text || (found.who === "user" && NOT_TYPED.test(text))) continue;
    const time = Date.parse(line.timestamp);
    if (!(time >= since)) continue;
    const last = messages.at(-1);
    if (last?.who === found.who && last.text === text) continue; // Codex may write a message twice.
    if (last?.who === "assistant" && found.who === "assistant") last.text += `\n\n${text}`;
    else messages.push({ who: found.who, text, time });
  }
  return { project: path.basename(cwd) || "?", messages };
}

export function history(agent, days, env = process.env, now = Date.now()) {
  const since = now - days * DAY;
  return sessionFiles(expand(AGENTS[agent].folder, env))
    .filter((file) => fs.statSync(file).mtimeMs >= since)
    .map((file) => conversation(file, AGENTS[agent].parse, since))
    .filter(({ messages }) => messages.some((m) => m.who === "user"))
    .sort((a, b) => a.messages[0].time - b.messages[0].time);
}

const cut = (text, size) => (text.length > size ? `${text.slice(0, size)} [...]` : text);
const day = (time) => new Date(time).toLocaleDateString("sv");

/** How an answer looked, so that "shorter" or "and the command?" can be understood. */
export function look(text) {
  const code = text.match(/```[^]*?(```|$)/g) ?? [];
  const lines = text.replace(/```[^]*?(```|$)/g, "").split("\n");
  const count = (pattern) => lines.filter((line) => pattern.test(line)).length;
  const parts = [[count(/^\s*([-*]|\d+\.)\s/), "list items"], [count(/^#+\s|^\*\*[^*]+\*\*:?\s*$/), "headings"],
    [count(/^\s*\|.*\|\s*$/), "table lines"], [code.length, "code blocks"]];
  const words = lines.join(" ").split(/\s+/).filter(Boolean).length;
  return [`${words} words`, ...parts.filter(([n]) => n).map(([n, name]) => `${n} ${name}`)].join(", ");
}

export function render(conversations, { answers = true, size = 600, start = 240 } = {}) {
  return conversations.map(({ project, messages }, i) => {
    const lines = [`## Conversation ${i + 1}, ${day(messages[0].time)}, ${project}`];
    messages.forEach(({ who, text }, at) => {
      if (who === "user") lines.push(`PERSON: ${cut(text, size)}`);
      else if (answers && messages[at + 1]) lines.push(`(answer: ${look(text)}. It starts: ${cut(text.replace(/\s+/g, " "), start)})`);
    });
    return lines.join("\n");
  }).join("\n\n");
}

const OPTIONS = {
  agent: { type: "string" },
  days: { type: "string", default: "30" },
  read: { type: "boolean", default: false },
  "without-answers": { type: "boolean", default: false },
};

export function main(args, env = process.env, log = console.log) {
  let values = {};
  try { ({ values } = parseArgs({ args, options: OPTIONS })); } catch { /* the usage says it */ }
  const days = Number(values.days);
  if (!AGENTS[values.agent] || !(days > 0)) {
    log(`Usage: history.mjs --agent ${Object.keys(AGENTS).join("|")} [--days 30] [--read] [--without-answers]`);
    return 2;
  }
  const found = history(values.agent, days, env);
  if (!found.length) {
    log(`No conversations of ${values.agent} in the last ${days} days.`);
    return 0;
  }
  if (values.read) {
    log(render(found, { answers: !values["without-answers"] }));
    return 0;
  }
  const typed = found.flatMap((c) => c.messages).filter((m) => m.who === "user").length;
  log(`${found.length} conversations of ${values.agent}, ${day(found[0].messages[0].time)} to ${day(found.at(-1).messages[0].time)}, ${typed} messages typed.`);
  log(`Projects: ${[...new Set(found.map((c) => c.project))].join(", ")}`);
  log("Nothing has been shown yet. With --read, the agent sees them.");
  return 0;
}

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = main(process.argv.slice(2));
}
