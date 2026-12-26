#!/usr/bin/env node
// Copies the person's file into the rules file of every installed agent, inside a marked block.
// Everything outside the block is left as it was. Agents are listed in agents.json.

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const NAME = path.basename(SKILL);
const START = `<!-- ${NAME}:start (copied from me.md, edit that file instead) -->`;
const END = `<!-- ${NAME}:end -->`;
const NOT_COPIED = "## Noticed";

const read = (file) => (fs.existsSync(file) ? fs.readFileSync(file, "utf8") : null);

/** Replaces a leading ~ and ${VAR:-default}. */
export function expand(text, env = process.env) {
  const filled = text.replace(/\$\{(\w+):-([^}]*)\}/g, (_, name, fallback) => env[name] || fallback);
  return path.resolve(filled.replace(/^~(?=[\\/]|$)/, env.HOME || os.homedir()));
}

/** Where the person's file is. HOW_TO_TREAT_ME_FILE changes it. */
export function personFile(env = process.env) {
  return expand(env.HOW_TO_TREAT_ME_FILE || `\${XDG_CONFIG_HOME:-~/.config}/${NAME}/me.md`, env);
}

/** The part of me.md that agents receive. */
export function rules(text) {
  let copied = true;
  const lines = text.split(/\r?\n/).filter((line) => {
    if (/^##? /.test(line)) copied = line.trim() !== NOT_COPIED;
    return copied;
  });
  return lines.join("\n").trim();
}

/** Returns [before, after] around the block, or null if there is none. */
function split(text) {
  const start = text.indexOf(START);
  const end = text.indexOf(END);
  if (start < 0 && end < 0) return null;
  if (start < 0 || end < start || text.indexOf(START, start + 1) >= 0 || text.indexOf(END, end + 1) >= 0) {
    throw new Error(`the ${NAME} markers are damaged, fix them by hand`);
  }
  return [text.slice(0, start), text.slice(end + END.length)];
}

export function withBlock(text, body) {
  const block = `${START}\n${body}\n${END}`;
  const around = split(text);
  return around ? around[0] + block + around[1] : `${text}\n${block}\n`;
}

export function withoutBlock(text) {
  const around = split(text);
  if (!around) return text;
  return around[0].replace(/\n$/, "") + around[1].replace(/^\n/, "");
}

function save(file, text) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const target = fs.existsSync(file) ? fs.realpathSync(file) : file;
  const temporary = `${target}.${process.pid}.tmp`;
  fs.writeFileSync(temporary, text, { mode: fs.existsSync(target) ? fs.statSync(target).mode : 0o600 });
  fs.renameSync(temporary, target);
}

/** Adds a dated line to the section that is never copied, and returns the new text. */
export function withNote(text, note, date = new Date().toLocaleDateString("sv")) {
  const line = `- ${date}: ${note.replace(/\s+/g, " ").trim()}`;
  const lines = text.trimEnd().split(/\r?\n/);
  const start = lines.findIndex((l) => l.trim() === NOT_COPIED);
  if (start < 0) return `${lines.join("\n")}\n\n${NOT_COPIED}\n\n${line}\n`;
  const next = lines.findIndex((l, i) => i > start && /^##? /.test(l));
  let end = next < 0 ? lines.length : next;
  while (lines[end - 1].trim() === "") end--;
  lines.splice(end, 0, ...(end === start + 1 ? ["", line] : [line]));
  return `${lines.join("\n")}\n`;
}

function noticed(text) {
  const [, after = ""] = text.split(`\n${NOT_COPIED}\n`);
  return after.split(/^##? /m)[0].trim();
}

function installedAgents(env) {
  const list = JSON.parse(read(path.join(SKILL, "agents.json")));
  return list
    .map((agent) => ({ ...agent, file: expand(agent.file, env), folder: path.dirname(expand(agent.file, env)) }))
    .filter((agent) => fs.existsSync(agent.folder));
}

function update(agent, command, body, env) {
  const text = read(agent.file);
  const has = text !== null && split(text) !== null;
  if (command === "remove") {
    if (!has) return "nothing to remove";
    const rest = withoutBlock(text);
    if (rest === "" && !fs.lstatSync(agent.file).isSymbolicLink()) fs.unlinkSync(agent.file);
    else save(agent.file, rest);
    return "removed";
  }
  // Creating this file would stop the agent from reading the one it uses today.
  if (text === null && agent.reads_instead && fs.existsSync(expand(agent.reads_instead, env))) {
    return `uses ${expand(agent.reads_instead, env)}`;
  }
  // This agent loads that file as well as its own, so a second copy would repeat every rule.
  const other = agent.also_reads && expand(agent.also_reads, env);
  if (!has && other && read(other)?.includes(START)) return `uses ${other}`;
  const hidden = agent.hidden_by && read(expand(agent.hidden_by, env))?.trim();
  if (hidden) return `skipped: ${expand(agent.hidden_by, env)} hides this file`;
  const next = body === null ? null : withBlock(text ?? "", body);
  if (has && next === text) return "up to date";
  if (command === "status") return has ? "out of date" : "not set up";
  save(agent.file, next);
  return "updated";
}

export function main(command = "sync", env = process.env, log = console.log, note = "") {
  if (!["sync", "status", "remove", "note"].includes(command) || (command === "note" && !note.trim())) {
    log('Usage: sync.mjs [sync | status | remove | note "what they wanted"]');
    return 2;
  }
  const mine = personFile(env);
  if (["sync", "note"].includes(command) && !fs.existsSync(mine)) save(mine, read(path.join(SKILL, "starter.md")));
  if (command === "note") {
    save(mine, withNote(read(mine), note));
    log(`Noticed so far:\n${noticed(read(mine))}`);
    return 0;
  }
  const text = read(mine);
  log(`Your file: ${mine}${text === null ? " (not created yet)" : ""}`);
  let failed = 0;
  for (const agent of installedAgents(env)) {
    try {
      log(`${agent.name}: ${update(agent, command, text === null ? null : rules(text), env)} (${agent.file})`);
    } catch (error) {
      failed = 1;
      log(`${agent.name}: failed, ${error.message} (${agent.file})`);
    }
  }
  return failed;
}

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = main(process.argv[2], process.env, console.log, process.argv.slice(3).join(" "));
}
