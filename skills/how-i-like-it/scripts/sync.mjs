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
const NOTICED = "## Noticed";
/** Sections that stay in the person's file: reactions, facts about them, and rules of one app. */
const NOT_COPIED = /^## (Noticed|About me|In .+|Learning \(off\))$/;
const LEARNING = /^## Learning[ \t]*(?=\r?$)/m;
const LEARNING_OFF = /^## Learning \(off\)[ \t]*(?=\r?$)/m;
/** The question or offer of the first conversation. It is in the file until an agent makes it. */
const FIRST_TIME = /^## First time(?: \(learning decided\))?[ \t]*\r?$[^]*?(?=^##? |$(?![^]))/m;

/** Where the part about learning starts in an installed SKILL.md. */
const PART = "\n<!-- learning -->\n";

const read = (file) => (fs.existsSync(file) ? fs.readFileSync(file, "utf8") : null);

/** Replaces a leading ~ and ${VAR:-default}. */
export function expand(text, env = process.env) {
  const filled = text.replace(/\$\{(\w+):-([^}]*)\}/g, (_, name, fallback) => env[name] || fallback);
  return path.resolve(filled.replace(/^~(?=[\\/]|$)/, env.HOME || os.homedir()));
}

/** Where the person's file is. HOW_I_LIKE_IT_FILE changes it. */
export function personFile(env = process.env) {
  return expand(env.HOW_I_LIKE_IT_FILE || `\${XDG_CONFIG_HOME:-~/.config}/${NAME}/me.md`, env);
}

/** Codex, OpenCode, Gemini CLI, Copilot CLI and Grok read the first one. Claude Code reads its own. */
export function places(env = process.env) {
  const claude = expand("${CLAUDE_CONFIG_DIR:-~/.claude}", env);
  const all = [expand("~/.agents/skills", env), ...(fs.existsSync(claude) ? [path.join(claude, "skills")] : [])];
  return all.map((folder) => path.join(folder, NAME));
}

/** The part of me.md that agents receive. */
export function rules(text) {
  let copied = true;
  const lines = text.split(/\r?\n/).filter((line) => {
    if (/^##? /.test(line)) copied = !NOT_COPIED.test(line.trim());
    return copied;
  });
  return lines.join("\n").trim();
}

/** How many rules and how long, before the person is told. HOW_I_LIKE_IT_RULES and HOW_I_LIKE_IT_LENGTH change them. */
const LIMITS = { rules: 20, length: 300 };

/** What makes the file too much to follow, in lines for the person. Changes nothing. The lines of Saving, Learning and First time are not rules. */
export function tooMuch(text, env = process.env) {
  const most = Number(env.HOW_I_LIKE_IT_RULES) || LIMITS.rules;
  const longest = Number(env.HOW_I_LIKE_IT_LENGTH) || LIMITS.length;
  const list = (body) => rules(body.replace(FIRST_TIME, "").replace(/^## (?:Learning|Saving)[ \t]*\r?$[^]*?(?=^##? |$(?![^]))/gm, "")).split("\n").filter((line) => line.startsWith("- "));
  const mine = list(text);
  const out = [];
  if (mine.length > most) {
    const came = fs.readdirSync(SKILL).filter((name) => /^starter.*\.md$/.test(name)).flatMap((name) => list(read(path.join(SKILL, name))));
    out.push(`TOO MANY RULES: ${mine.length}, and the limit is ${most}. Join two that ask for the same thing or take one out, and tell the person which.`);
    const untouched = mine.filter((line) => came.includes(line));
    if (untouched.length) out.push("These came with the skill and the person never changed them:", ...untouched.map((line) => `  ${line}`));
  } else if (mine.length === most) {
    out.push(`${mine.length} rules, the limit. The next one has to take the place of another.`);
  }
  for (const line of mine.filter((rule) => rule.length > longest)) out.push(`TOO LONG, more than ${longest} characters: ${line.slice(0, 60)}...`);
  return out;
}

/** Titles of the sections that no agent receives. */
function keptBack(text) {
  return text.split(/\r?\n/).map((line) => line.trim()).filter((line) => NOT_COPIED.test(line)).map((line) => line.slice(3));
}

/** The first rules, in the language of the computer if there is a file for it. */
function starter(env) {
  const language = (env.LC_ALL || env.LC_MESSAGES || env.LANG || "").slice(0, 2);
  return read(path.join(SKILL, `starter.${language}.md`)) ?? read(path.join(SKILL, "starter.md"));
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
  const [before, after] = [around[0].replace(/\n$/, ""), around[1].replace(/^\n/, "")];
  const glued = before && after && !/\n$/.test(before) && !/^\r?\n/.test(after);
  return before + (glued ? "\n" : "") + after;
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
  const start = lines.findIndex((l) => l.trim() === NOTICED);
  if (start < 0) return `${lines.join("\n")}\n\n${NOTICED}\n\n${line}\n`;
  const next = lines.findIndex((l, i) => i > start && /^##? /.test(l));
  let end = next < 0 ? lines.length : next;
  while (lines[end - 1].trim() === "") end--;
  lines.splice(end, 0, ...(end === start + 1 ? ["", line] : [line]));
  return `${lines.join("\n")}\n`;
}

/** A section of the starter, by its title. */
function section(title, env) {
  return starter(env).match(new RegExp(`^## ${title}\\b[^]*?(?=^##? |$(?![^]))`, "m"))[0].trim();
}

/** Turns learning on or off by its heading, so the words under it are never lost. The first conversation then does not ask about it. */
export function withLearning(before, on, env = process.env) {
  const text = before.replace(/^## First time(?=[ \t]*\r?$)/m, "## First time (learning decided)");
  if (on) {
    if (LEARNING.test(text)) return text;
    if (LEARNING_OFF.test(text)) return text.replace(LEARNING_OFF, "## Learning");
    return `${text.trimEnd()}\n\n${section("Learning", env).replace(LEARNING_OFF, "## Learning")}\n`;
  }
  const off = text.replace(LEARNING, "## Learning (off)");
  return /^## Saving[ \t]*\r?$/m.test(off) ? off : `${off.trimEnd()}\n\n${section("Saving", env)}\n`;
}

/**
 * Gives the installed copies of the skill the description and the pages that fit: the one that reacts, and learn.md
 * at the end of SKILL.md, only with learning on.
 * A repository that holds the skill is left alone. A copy that cannot be written keeps its own, and me.md still decides.
 */
function describe(on, env, log) {
  const seen = new Set();
  for (const folder of [...places(env), SKILL]) {
    const file = path.join(folder, "SKILL.md");
    if (!fs.existsSync(file)) continue;
    const real = fs.realpathSync(folder);
    if (seen.has(real) || fs.existsSync(path.join(real, "../../install.mjs"))) continue;
    seen.add(real);
    const text = read(file);
    const list = read(path.join(folder, "descriptions.json"));
    if (!list || !text.includes(`\nname: ${NAME}\n`)) continue;
    const page = text.split(PART)[0].replace(/^description: .*$/m, () => `description: ${JSON.parse(list)[on ? "on" : "off"]}`);
    const learning = on && read(path.join(folder, "learn.md"));
    const next = learning ? `${page.trimEnd()}\n${PART}${learning}` : `${page.trimEnd()}\n`;
    if (next === text) continue;
    try {
      save(file, next);
      log(`The skill now ${on ? "also reacts to your corrections" : "only acts when you ask"}, from your next conversation on: ${folder}`);
    } catch {
      log(`Could not change the skill's description in ${folder}. ${mineSays(on)}`);
    }
  }
}

const mineSays = (on) => `Your file still decides, and learning is ${on ? "on" : "off"}.`;

function noticed(text) {
  const [, after = ""] = text.split(`\n${NOTICED}\n`);
  return after.split(/^##? /m)[0].trim();
}

function installedAgents(env) {
  const list = JSON.parse(read(path.join(SKILL, "agents.json")));
  return list
    .map((agent) => ({ ...agent, file: expand(agent.file, env), folder: path.dirname(expand(agent.file, env)) }))
    .filter((agent) => fs.existsSync(agent.folder));
}

/** Does the command for one agent. Returns [what to tell the person, whether the agent has the rules]. */
function update(agent, command, body, env) {
  const text = read(agent.file);
  const has = text !== null && split(text) !== null;
  if (command === "remove") {
    if (!has) return ["had nothing", false];
    const rest = withoutBlock(text);
    if (rest === "" && !fs.lstatSync(agent.file).isSymbolicLink()) fs.unlinkSync(agent.file);
    else save(agent.file, rest);
    return ["removed", false];
  }
  // This agent loads that file as well as its own, so a second copy would repeat every rule.
  const other = agent.also_reads && expand(agent.also_reads, env);
  if (!has && other && read(other)?.includes(START)) return [`ready, it reads ${other}`, true];
  const hidden = agent.hidden_by && read(expand(agent.hidden_by, env))?.trim();
  if (hidden) return [`NOT ready: it ignores its rules while ${expand(agent.hidden_by, env)} exists`, false];
  const next = body === null ? null : withBlock(text ?? "", body);
  if (has && next === text) return ["ready", true];
  if (command === "status") return [has ? "has an older copy, run sync" : "not set up", false];
  save(agent.file, next);
  return ["ready", true];
}

export function main(command = "sync", env = process.env, log = console.log, note = "") {
  const wrong = (command === "note" && !note.trim()) || (command === "learning" && !["on", "off"].includes(note));
  if (wrong || !["sync", "status", "remove", "note", "learning", "offered"].includes(command)) {
    log('Usage: sync.mjs [sync | status | remove | learning on | learning off | offered | note "what they wanted"]');
    return 2;
  }
  const mine = personFile(env);
  if (["sync", "note", "learning"].includes(command) && !fs.existsSync(mine)) save(mine, starter(env));
  if (command === "note") {
    if (!LEARNING.test(read(mine))) {
      log("Learning is off, so nothing was noted. Do not mention it.");
      return 0;
    }
    save(mine, withNote(read(mine), note));
    log(`Noticed so far:\n${noticed(read(mine))}`);
    return 0;
  }
  if (command === "learning") save(mine, withLearning(read(mine), note === "on", env));
  if (command === "offered" && fs.existsSync(mine)) save(mine, read(mine).replace(FIRST_TIME, ""));
  if (["learning", "offered"].includes(command)) command = "sync";
  const text = read(mine);
  if (text === null && command === "sync") return 0;
  let failed = 0;
  let ready = 0;
  for (const agent of installedAgents(env)) {
    try {
      const [message, has] = update(agent, command, text === null ? null : rules(text), env);
      ready += has;
      log(`  ${agent.name}: ${message}`);
    } catch (error) {
      failed = 1;
      log(`  ${agent.name}: failed, ${error.message} (${agent.file})`);
    }
  }
  if (command === "remove") return failed;
  if (command === "sync" && text !== null) describe(LEARNING.test(text), env, log);
  if (ready === 0) log("  No agent has your rules yet.");
  log(`\nYour file: ${mine}${text === null ? " (not created yet)" : ""}`);
  if (text) log(`Learning as you talk: ${LEARNING.test(text) ? "on" : "off"}`);
  if (text && keptBack(text).length) log(`Kept out of the agents: ${keptBack(text).join(", ")}`);
  if (text) tooMuch(text, env).forEach((line) => log(line));
  return failed;
}

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = main(process.argv[2], process.env, console.log, process.argv.slice(3).join(" "));
}
