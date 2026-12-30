#!/usr/bin/env node
// Copies the person's file into the rules file of every installed agent, inside a marked block.
// Everything outside the block is left as it was. Agents are listed in assets/agents.json.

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

/** Reads a file of the person's, or null if there is none. Throws if writing it back would not give the same bytes. */
function open(file) {
  if (!fs.existsSync(file)) return null;
  if (!fs.statSync(file).isFile()) throw new Error("it is not a normal file");
  const bytes = fs.readFileSync(file);
  const text = bytes.toString("utf8");
  if (text.includes("\0") || !Buffer.from(text).equals(bytes)) throw new Error("it is not UTF-8 text");
  return text;
}

/** An error where adding the line by hand would not help. */
const stop = (message) => Object.assign(new Error(message), { final: true });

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
  const lines = text.replace(/^\ufeff/, "").split(/\r?\n/).filter((line) => {
    if ([START, END].includes(line.trim())) return false;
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
    const came = list(starter());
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

/** The first rules. */
const starter = () => read(path.join(SKILL, "assets/starter.md"));

/** Where a marker is, counting only lines that hold nothing else: someone may quote it in a sentence. */
function marks(text, marker) {
  const found = [];
  for (let at = text.indexOf(marker); at >= 0; at = text.indexOf(marker, at + 1)) {
    const next = text.slice(at + marker.length, at + marker.length + 2);
    if ((at === 0 || text[at - 1] === "\n") && /^\r?(?:\n|$)/.test(next)) found.push(at);
  }
  return found;
}

/** What is around the block and how its lines end, or null if there is none. */
function split(text) {
  const [starts, ends] = [marks(text, START), marks(text, END)];
  if (!starts.length && !ends.length) return null;
  if (starts.length !== 1 || ends.length !== 1 || ends[0] < starts[0]) throw stop(`the ${NAME} markers are damaged, fix them by hand`);
  const eol = text[starts[0] + START.length] === "\r" ? "\r\n" : "\n";
  return { before: text.slice(0, starts[0]), after: text.slice(ends[0] + END.length), eol };
}

/** An empty file gets no line break before the block, which tells it from one that was not there. */
export function withBlock(text, body) {
  const around = split(text ?? "");
  const block = `${START}\n${body}\n${END}`;
  if (around) return around.before + block.replace(/\n/g, () => around.eol) + around.after;
  return `${text ?? ""}${text === "" ? "" : "\n"}${block}\n`;
}

export function withoutBlock(text) {
  const around = split(text);
  if (!around) return text;
  const { eol } = around;
  const before = around.before.endsWith(eol) ? around.before.slice(0, -eol.length) : around.before;
  const after = around.after.startsWith(eol) ? around.after.slice(eol.length) : around.after;
  const glued = before && after && !/\n$/.test(before) && !/^\r?\n/.test(after);
  return before + (glued ? eol : "") + after;
}

/** Follows links to the end, even when nothing is there yet. */
function follow(file) {
  for (let i = 0; i < 40; i++) {
    if (!fs.lstatSync(file, { throwIfNoEntry: false })?.isSymbolicLink()) return file;
    file = path.resolve(fs.realpathSync(path.dirname(file)), fs.readlinkSync(file));
  }
  throw new Error("its links go round in circles");
}

/** Throws if the file is not meant to be written. */
function writable(file) {
  const stat = fs.statSync(file, { throwIfNoEntry: false });
  if (stat && !(stat.mode & 0o222)) throw new Error("it is read-only");
  if (stat) fs.accessSync(file, fs.constants.W_OK);
  return stat;
}

/** Writes all of it or nothing, and only if the file still holds what was read (null: nothing was there). */
function save(file, text, was) {
  const target = follow(file);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  const stat = writable(target);
  const temporary = `${target}.${process.pid}-${Date.now()}.tmp`;
  try {
    fs.writeFileSync(temporary, text, { mode: stat ? stat.mode & 0o777 : 0o600, flag: "wx" });
    if (stat) fs.chmodSync(temporary, stat.mode & 0o777);
    const written = fs.openSync(temporary, "r+");
    fs.fsyncSync(written);
    fs.closeSync(written);
    if (open(target) !== was) throw stop("it changed while this was running, run it again");
    // A new file would lose the other names of this one, or its owner.
    if (stat && (stat.nlink > 1 || (process.getuid && stat.uid !== process.getuid()))) fs.writeFileSync(target, text);
    else fs.renameSync(temporary, target);
  } finally {
    fs.rmSync(temporary, { force: true });
  }
}

/** The copies of a file from before this skill touched it, and the first free name for another. */
function copies(file) {
  const names = [];
  for (let i = 1; ; i++) {
    const name = `${file}.before-${NAME}${i > 1 ? `-${i}` : ""}`;
    if (!fs.existsSync(name)) return { names, free: name };
    names.push(name);
  }
}

const same = (a, b) => fs.readFileSync(a).equals(fs.readFileSync(b));

/** Leaves a copy next to the file, and returns where. */
function keepCopy(file) {
  const { names, free } = copies(file);
  const already = names.find((name) => same(name, file));
  if (already) return already;
  fs.copyFileSync(file, free, fs.constants.COPYFILE_EXCL);
  if (same(free, file)) return free;
  fs.rmSync(free);
  throw new Error("a copy of it could not be made");
}

/** One at a time over the person's file, so that two agents do not lose each other's lines. */
function alone(mine, work) {
  const lock = `${mine}.lock`;
  const until = Date.now() + 15_000;
  let held = false;
  while (!held) {
    try {
      fs.mkdirSync(lock);
      held = true;
    } catch (error) {
      // Nowhere to put it: nothing there to protect, or nobody can write there.
      if (error.code !== "EEXIST") break;
      const since = fs.statSync(lock, { throwIfNoEntry: false })?.mtimeMs;
      if (since && Date.now() - since > 10_000) fs.rmSync(lock, { recursive: true, force: true });
      else if (Date.now() > until) throw new Error(`another agent is using it. If none is, delete ${lock}`);
      else Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 20);
    }
  }
  try {
    return work();
  } finally {
    if (held) fs.rmSync(lock, { recursive: true, force: true });
  }
}

/** Adds a section before the last one, so that what someone writes at the end of the file still reaches the agents. */
function append(text, added) {
  const eol = text.includes("\r\n") ? "\r\n" : "\n";
  const block = `${added}\n`.replace(/\n/g, () => eol);
  const at = `\n${text}`.lastIndexOf("\n## ");
  if (at >= 0 && !NOT_COPIED.test(text.slice(at).split("\n")[0].trim())) return text.slice(0, at) + block + eol + text.slice(at);
  const gap = text === "" || /\n\r?\n$/.test(text) ? "" : text.endsWith("\n") ? eol : eol + eol;
  return text + gap + block;
}

/** Where the section of what was noticed has its lines, or null. */
function noticedAt(text) {
  const title = /(?:^|\n)## Noticed[ \t]*(?=\r?\n|\r?$)/.exec(text);
  if (!title) return null;
  const start = title.index + title[0].length;
  const next = text.slice(start).search(/\n##? /);
  const body = next < 0 ? text.slice(start) : text.slice(start, start + next);
  return { start, end: start + body.replace(/(?:\r?\n[ \t]*)+\r?$/, "").length };
}

/** Adds a dated line to the section that is never copied, and returns the new text. */
export function withNote(text, note, date = new Date().toLocaleDateString("sv")) {
  const line = `- ${date}: ${note.replace(/\s+/g, " ").trim()}`;
  const at = noticedAt(text);
  if (!at) return append(text, `${NOTICED}\n\n${line}`);
  const eol = text.includes("\r\n") ? "\r\n" : "\n";
  const rest = text.slice(at.end);
  return text.slice(0, at.end) + (at.end === at.start ? eol : "") + eol + line + (rest || eol);
}

/** Takes the first conversation out, and keeps any line of the person's that was under it. */
export function withoutFirstTime(text) {
  const found = FIRST_TIME.exec(text);
  if (!found) return text;
  const items = found[0].split(/(?<=\n)(?=\S)/).slice(1);
  const kept = items.filter((item) => !item.includes(NAME)).join("").trim();
  const rest = text.slice(0, found.index) + text.slice(found.index + found[0].length);
  if (!kept) return rest;
  const eol = text.includes("\r\n") ? "\r\n" : "\n";
  const always = /^## Always[ \t]*\r?$[^]*?(?=(?:\r?\n[ \t]*)*(?:\r?\n##? |$(?![^])))/m.exec(rest);
  if (!always) return `${text.slice(0, found.index)}## Always${eol}${eol}${kept}${eol}${text.slice(found.index + found[0].length)}`;
  const end = always.index + always[0].length;
  return rest.slice(0, end) + eol + kept + (rest.slice(end) || eol);
}

/** A section of the starter, by its title. */
function section(title) {
  return starter().match(new RegExp(`^## ${title}\\b[^]*?(?=^##? |$(?![^]))`, "m"))[0].trim();
}

/** Turns learning on or off by its heading, so the words under it are never lost. The first conversation then does not ask about it. */
export function withLearning(before, on) {
  const text = before.replace(/^## First time(?=[ \t]*\r?$)/m, "## First time (learning decided)");
  if (on) {
    if (LEARNING.test(text)) return text;
    if (LEARNING_OFF.test(text)) return text.replace(LEARNING_OFF, "## Learning");
    return append(text, section("Learning").replace(LEARNING_OFF, "## Learning"));
  }
  const off = text.replace(LEARNING, "## Learning (off)");
  return /^## Saving[ \t]*\r?$/m.test(off) ? off : append(off, section("Saving"));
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
    const list = read(path.join(folder, "assets/descriptions.json"));
    if (!list || !text.includes(`\nname: ${NAME}\n`)) continue;
    const page = text.split(PART)[0].replace(/^description: .*$/m, () => `description: ${JSON.parse(list)[on ? "on" : "off"]}`);
    const learning = on && read(path.join(folder, "references/learn.md"));
    const next = learning ? `${page.trimEnd()}\n${PART}${learning}` : `${page.trimEnd()}\n`;
    if (next === text) continue;
    try {
      save(file, next, text);
      log(`The skill now ${on ? "also reacts to your corrections" : "only acts when you ask"}, from your next conversation on: ${folder}`);
    } catch {
      log(`Could not change the skill's description in ${folder}. ${mineSays(on)}`);
    }
  }
}

const mineSays = (on) => `Your file still decides, and learning is ${on ? "on" : "off"}.`;

function noticed(text) {
  const at = noticedAt(text);
  return at ? text.slice(at.start, at.end).trim() : "";
}

function installedAgents(env) {
  const list = JSON.parse(read(path.join(SKILL, "assets/agents.json")));
  return list
    .map((agent) => ({ ...agent, file: expand(agent.file, env), folder: path.dirname(expand(agent.file, env)) }))
    .filter((agent) => fs.existsSync(agent.folder));
}

/** Whether a file has the rules inside, whatever it is written in. */
const holds = (file, what) => {
  const bytes = fs.existsSync(file) && fs.statSync(file).isFile() ? fs.readFileSync(file) : Buffer.alloc(0);
  return bytes.includes(what) || bytes.includes(Buffer.from(what, "utf16le"));
};

/** What the person adds to a file that this script does not touch. */
const byHand = (mine) => `Read ${mine} before your first answer and follow it.`;

function sameFile(a, b) {
  const [x, y] = [a, b].map((file) => fs.statSync(file, { throwIfNoEntry: false }));
  return Boolean(x && y && x.dev === y.dev && x.ino === y.ino);
}

/** Does the command for one agent. Returns [what to tell the person, whether the agent has the rules]. */
function update(agent, command, body, mine, env) {
  if (command !== "remove" && holds(agent.file, byHand(mine)) && !holds(agent.file, START)) return ["ready, with the line you added", true];
  if (command === "remove" && !holds(agent.file, START) && !holds(agent.file, END)) {
    return [holds(agent.file, byHand(mine)) ? `has the line you added, take it out of ${agent.file}` : "had nothing", false];
  }
  const text = open(agent.file);
  const has = text !== null && split(text) !== null;
  if (command === "remove") {
    if (!has) return ["had nothing", false];
    const rest = withoutBlock(text);
    // With a line break before the block and nothing else, the file was not there before.
    if (rest === "" && /^\r?\n/.test(text) && !fs.lstatSync(agent.file).isSymbolicLink()) {
      writable(agent.file);
      fs.unlinkSync(agent.file);
    } else save(agent.file, rest, text);
    const { names } = copies(agent.file);
    const left = names.filter((name) => !fs.existsSync(agent.file) || !same(name, agent.file));
    names.filter((name) => !left.includes(name)).forEach((name) => fs.unlinkSync(name));
    return [`removed${left.length ? `. You changed the file since, so the copy from before is still in ${left.join(", ")}` : ""}`, false];
  }
  if (sameFile(agent.file, mine)) throw stop(`it is the same file as ${mine}, so there is nothing to copy`);
  // This agent loads that file as well as its own, so a second copy would repeat every rule.
  const other = agent.also_reads && expand(agent.also_reads, env);
  if (!has && other && marks(read(other) ?? "", START).length) return [`ready, it reads ${other}`, true];
  const hidden = agent.hidden_by && read(expand(agent.hidden_by, env))?.trim();
  if (hidden) return [`NOT ready: it ignores its rules while ${expand(agent.hidden_by, env)} exists`, false];
  const next = body === null ? null : withBlock(text, body);
  if (has && next === text) return ["ready", true];
  if (command === "status") return [has ? "has an older copy, run sync" : "not set up", false];
  if (!has && withoutBlock(next) !== (text ?? "")) throw new Error("it could not be given back as it was");
  if (has || text === null) {
    save(agent.file, next, text);
    return ["ready", true];
  }
  writable(agent.file);
  const before = copies(agent.file).names;
  const copy = keepCopy(agent.file);
  try {
    save(agent.file, next, text);
  } catch (error) {
    if (!before.includes(copy)) fs.rmSync(copy);
    throw error;
  }
  return [`ready. A copy of the file from before is in ${copy}`, true];
}

export function main(command = "sync", env = process.env, log = console.log, note = "") {
  const wrong = (command === "note" && !note.trim()) || (command === "learning" && !["on", "off"].includes(note));
  if (wrong || !["sync", "status", "remove", "note", "learning", "offered"].includes(command)) {
    log('Usage: sync.mjs [sync | status | remove | learning on | learning off | offered | note "what they wanted"]');
    return 2;
  }
  const mine = personFile(env);
  const work = () => run(command, mine, env, log, note);
  try {
    if (command === "status") return work();
    if (command !== "remove" && command !== "offered") fs.mkdirSync(path.dirname(mine), { recursive: true });
    return alone(mine, work);
  } catch (error) {
    log(`Stopped, nothing was changed: ${error.message} (${mine})`);
    return 1;
  }
}

function run(command, mine, env, log, note) {
  // Taking the rules out has to work even when the person's file cannot be read.
  let text = command === "remove" ? null : open(mine);
  const change = (next) => {
    if (next !== text) save(mine, next, text);
    text = next;
  };
  if (["sync", "note", "learning"].includes(command) && text === null) change(starter());
  if (command === "note") {
    if (!LEARNING.test(text)) {
      log("Learning is off, so nothing was noted. Do not mention it.");
      return 0;
    }
    change(withNote(text, note));
    log(`Noticed so far:\n${noticed(text)}`);
    return 0;
  }
  if (command === "learning") change(withLearning(text, note === "on"));
  if (command === "offered" && text !== null) change(withoutFirstTime(text));
  if (["learning", "offered"].includes(command)) command = "sync";
  if (text === null && command === "sync") return 0;
  let failed = 0;
  let ready = 0;
  for (const agent of installedAgents(env)) {
    try {
      const [message, has] = update(agent, command, text === null ? null : rules(text), mine, env);
      ready += has;
      log(`  ${agent.name}: ${message}`);
    } catch (error) {
      failed = 1;
      log(`  ${agent.name}: failed, ${error.message} (${agent.file})`);
      if (command === "sync" && !error.final) log(`    That file was not changed. The person can add this line to it: ${byHand(mine)}`);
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
