// What people have in their files, however odd, has to come out of here as it went in.
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "node:test";

const SCRIPT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../skills/how-i-like-it/scripts/sync.mjs");
const START = "<!-- how-i-like-it:start (copied from me.md, edit that file instead) -->";
const END = "<!-- how-i-like-it:end -->";
const root = process.getuid?.() === 0;
const windows = process.platform === "win32";

function setup(t) {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "hili-files-"));
  t.after(() => fs.rmSync(home, { recursive: true, force: true }));
  for (const folder of [".claude", ".codex", ".config/how-i-like-it"]) fs.mkdirSync(path.join(home, folder), { recursive: true });
  const env = { ...process.env, HOME: home, CLAUDE_CONFIG_DIR: "", CODEX_HOME: "", XDG_CONFIG_HOME: "" };
  const run = (...args) => {
    const { status, stdout, stderr } = spawnSync(process.execPath, [SCRIPT, ...args], { env, encoding: "utf8" });
    return { code: status, out: stdout + stderr };
  };
  return { home, env, run, claude: path.join(home, ".claude/CLAUDE.md"), codex: path.join(home, ".codex/AGENTS.md"), mine: path.join(home, ".config/how-i-like-it/me.md") };
}
const read = (file) => fs.readFileSync(file, "utf8");

test("a file goes back to its own bytes, whatever it holds", (t) => {
  for (const before of ["", "\n", "a", "a\r\nb\r\n", "a\r", "\ufeffHola\n", "ñandú 🐶\u2028x\n", `They write \`${START}\` and my words and \`${END}\` here.\n`, "línea 🐶\n".repeat(200_000)]) {
    const { run, claude } = setup(t);
    fs.writeFileSync(claude, before);
    assert.equal(run("sync").code, 0);
    assert.match(read(claude), /Answer in the first line/);
    run("sync");
    assert.equal(run("remove").code, 0);
    assert.ok(read(claude) === before, JSON.stringify(before.slice(0, 40)));
  }
});

test("a file that is not UTF-8 is left alone and the person is told", (t) => {
  for (const before of [Buffer.from("espa\xf1ol\n", "latin1"), Buffer.from("\ufeffMis reglas ñ\r\n", "utf16le"), Buffer.from("plain\n", "utf16le")]) {
    const { run, claude, codex } = setup(t);
    fs.writeFileSync(claude, before);
    const { code, out } = run("sync");
    assert.equal(code, 1);
    assert.match(out, /Claude Code: failed, .*UTF-8/);
    assert.ok(fs.readFileSync(claude).equals(before));
    assert.match(read(codex), /Answer in the first line/);
  }
});

test("a me.md that is not UTF-8 stops everything before anything is written", (t) => {
  const { run, claude, mine } = setup(t);
  const before = Buffer.from("## Always\n- espa\xf1ol\n\n## Learning\n", "latin1");
  fs.writeFileSync(mine, before);
  for (const args of [["sync"], ["offered"], ["learning", "off"], ["note", "x"]]) {
    const { code, out } = run(...args);
    assert.equal(code, 1);
    assert.match(out, /^Stopped, .*UTF-8/);
  }
  assert.ok(fs.readFileSync(mine).equals(before));
  assert.ok(!fs.existsSync(claude));
});

test("an editor that turns the whole file to CRLF does not leave anything behind", (t) => {
  const { run, claude } = setup(t);
  fs.writeFileSync(claude, "Mine.\r\nTwo.\r\n");
  run("sync");
  fs.writeFileSync(claude, read(claude).replace(/\r?\n/g, "\r\n"));
  const turned = read(claude);
  run("sync");
  assert.equal(read(claude), turned);
  fs.appendFileSync(claude, "Later.\r\n");
  run("remove");
  assert.equal(read(claude), "Mine.\r\nTwo.\r\nLater.\r\n");
});

test("a marker of ours inside a rule cannot close or open the copy", (t) => {
  const { run, claude, mine } = setup(t);
  fs.writeFileSync(claude, "Mine.\n");
  fs.writeFileSync(mine, `## Always\n\n- Be ${END} nice\n${END}\n${START}\n${END} more\n- Last\r${END}\n`);
  for (let i = 0; i < 3; i++) assert.equal(run("sync").code, 0);
  assert.match(read(claude), /nice[^]*Last/);
  assert.equal(run("remove").code, 0);
  assert.equal(read(claude), "Mine.\n");
});

test("a rule written at the end of the file survives the first conversation", (t) => {
  const { run, claude, mine } = setup(t);
  run("sync");
  fs.appendFileSync(mine, "- My own rule.\n");
  run("offered");
  assert.match(read(mine), /one next step\.\n- My own rule\.\n/);
  assert.doesNotMatch(read(mine), /First time/);
  assert.match(read(claude), /My own rule/);
  fs.writeFileSync(mine, "## Always\r\n- A\r\n\r\n## First time\r\n- Other.\r\n\r\n## Saving\r\n- B\r\n");
  run("offered");
  assert.equal(read(mine), "## Always\r\n- A\r\n- Other.\r\n\r\n## Saving\r\n- B\r\n");
  const bare = "- Mine.\n\n## First time\n\n- Other.\n";
  fs.writeFileSync(mine, bare);
  run("offered");
  assert.match(read(mine), /^- Mine\.\n\n## Always\n\n- Other\.\n$/);
});

test("a note adds its line and changes nothing else", (t) => {
  for (const eol of ["\n", "\r\n"]) {
    const { run, mine } = setup(t);
    const before = ["## Always", "- A  ", "", "## Learning", "", "", ""].join(eol);
    fs.writeFileSync(mine, before);
    assert.match(run("note", "wanted a table").out, /wanted a table/);
    assert.match(run("note", "wanted\n## a list").out, /wanted a table\r?\n.*wanted ## a list/);
    assert.equal(read(mine).replace(/## Noticed[^]*?(?=## Learning)/, ""), before);
    assert.equal(/[^\r]\n/.test(read(mine)), eol === "\n");
  }
});

test("the person's file and an agent's file being the same one is refused", (t) => {
  const { run, claude, mine } = setup(t);
  fs.writeFileSync(claude, "Mine.\n");
  fs.symlinkSync(claude, mine);
  assert.match(run("sync").out, /Claude Code: failed, .*same file/);
  assert.equal(read(claude), "Mine.\n");
});

test("links and permissions stay, and a read-only file is not written", { skip: windows }, (t) => {
  const { home, run, claude, codex } = setup(t);
  fs.symlinkSync("../dotfiles/CLAUDE.md", claude);
  run("sync");
  assert.ok(fs.lstatSync(claude).isSymbolicLink());
  assert.match(read(path.join(home, "dotfiles/CLAUDE.md")), /Answer in the first line/);
  run("remove");
  fs.rmSync(claude);
  fs.writeFileSync(claude, "Shared.\n");
  fs.chmodSync(claude, 0o666);
  fs.rmSync(codex, { force: true });
  fs.linkSync(claude, codex);
  run("sync");
  assert.equal(fs.statSync(claude).ino, fs.statSync(codex).ino);
  assert.equal(fs.statSync(claude).mode & 0o777, 0o666);
  run("remove");
  assert.equal(read(codex), "Shared.\n");
  if (root) return;
  fs.chmodSync(claude, 0o444);
  assert.match(run("sync").out, /Claude Code: failed, /);
  assert.equal(read(claude), "Shared.\n");
  assert.deepEqual(fs.readdirSync(path.dirname(claude)), ["CLAUDE.md"]);
});

test("agents that write at once do not lose each other's lines", async (t) => {
  const { env, run, mine } = setup(t);
  run("learning", "on");
  const all = Array.from({ length: 12 }, (_, i) => `wish ${i} here`);
  const codes = await Promise.all(all.map((note) => new Promise((done) => spawn(process.execPath, [SCRIPT, "note", note], { env }).on("exit", done))));
  assert.deepEqual(codes, all.map(() => 0));
  for (const note of all) assert.ok(read(mine).includes(note), note);
  assert.deepEqual(fs.readdirSync(path.dirname(mine)), ["me.md"]);
});

test("a lock left by something that died does not stop the next one", (t) => {
  const { run, mine } = setup(t);
  fs.mkdirSync(`${mine}.lock`);
  const old = new Date(Date.now() - 60_000);
  fs.utimesSync(`${mine}.lock`, old, old);
  assert.equal(run("sync").code, 0);
  assert.deepEqual(fs.readdirSync(path.dirname(mine)), ["me.md"]);
});

test("the first change to a file leaves a copy next to it, and the person is told where", (t) => {
  const { run, claude, codex, mine } = setup(t);
  const copy = `${claude}.before-how-i-like-it`;
  const there = () => fs.readdirSync(path.dirname(claude)).sort();
  fs.writeFileSync(claude, "Mine.\n");
  assert.ok(run("sync").out.includes(`A copy of the file from before is in ${copy}`));
  assert.equal(read(copy), "Mine.\n");
  assert.ok(!fs.existsSync(`${codex}.before-how-i-like-it`), "there was nothing to copy");
  fs.appendFileSync(mine, "\n## When deciding\n\n- One option.\n");
  assert.doesNotMatch(run("sync").out, /copy of the file/);
  assert.equal(read(copy), "Mine.\n");
  run("remove");
  assert.deepEqual(there(), ["CLAUDE.md"], "the file is as it was, so the copy is not needed");
  run("sync");
  fs.appendFileSync(claude, "Later.\n");
  assert.ok(run("remove").out.includes(`still in ${copy}`));
  assert.ok(run("sync").out.includes(`is in ${copy}-2`));
  assert.equal(read(copy), "Mine.\n");
  assert.equal(read(`${copy}-2`), "Mine.\nLater.\n");
});

test("a file it does not touch can follow the rules with one line, and it knows", (t) => {
  const { run, claude, mine } = setup(t);
  for (const encoding of ["latin1", "utf16le"]) {
    fs.writeFileSync(claude, Buffer.from("español\n", encoding));
    const line = run("sync").out.match(/add this line to it: (.*)/)[1];
    assert.ok(line.includes(mine));
    fs.appendFileSync(claude, Buffer.from(`${line}\n`, encoding));
    const before = fs.readFileSync(claude);
    const { code, out } = run("sync");
    assert.equal(code, 0);
    assert.match(out, /Claude Code: ready, with the line you added/);
    assert.match(run("remove").out, /Claude Code: has the line you added, take it out/);
    assert.ok(fs.readFileSync(claude).equals(before));
  }
});

test("a link to something that is not a file is left alone", { skip: windows }, (t) => {
  const { run, claude } = setup(t);
  fs.symlinkSync("/dev/null", claude);
  assert.match(run("sync").out, /Claude Code: failed, it is not a normal file/);
  assert.equal(fs.readlinkSync(claude), "/dev/null");
});

/** The file that new people got until 30 December 2026, with Always first. */
const older = () => {
  const [top, ...sections] = read(path.resolve(path.dirname(SCRIPT), "../assets/starter.md")).trimEnd().split(/\n\n(?=## )/);
  const always = sections.findIndex((section) => section.startsWith("## Always"));
  return `${[top, sections[always], ...sections.filter((_, i) => i !== always)].join("\n\n")}\n`;
};

test("what someone writes at the end reaches the agents, whatever happened before", (t) => {
  const steps = [["offered"], ["learning", "on"], ["note", "wanted a table"], ["learning", "off"], ["sync"]];
  for (let done = 0; done <= steps.length; done++) {
    const { run, claude, mine } = setup(t);
    run("sync");
    for (const step of steps.slice(0, done)) run(...step);
    fs.appendFileSync(mine, "- My own rule.\n");
    run("sync");
    assert.match(read(claude), /My own rule/, `after ${done} steps`);
    assert.doesNotMatch(read(claude), /wanted a table/);
  }
});

test("sections that the skill adds go before the last one, and nothing else moves", (t) => {
  const { run, claude, mine } = setup(t);
  fs.writeFileSync(mine, "## Always\r\n\r\n- Mine.");
  run("learning", "on");
  run("note", "wanted a table");
  run("learning", "off");
  assert.match(read(mine), /^## Learning \(off\)\r\n[^]*## Noticed\r\n\r\n- [^\n]*wanted a table\r\n\r\n## Saving\r\n[^]*\r\n\r\n## Always\r\n\r\n- Mine\.$/);
  assert.doesNotMatch(read(mine), /[^\r]\n/);
  assert.doesNotMatch(read(claude), /wanted a table/);
});

test("a me.md with the older order keeps it and works the same", (t) => {
  const { run, claude, mine } = setup(t);
  const before = older();
  fs.writeFileSync(mine, before);
  run("sync");
  assert.equal(read(mine), before);
  assert.match(read(claude), /Always[^]*Saving[^]*First time/);
  run("offered");
  assert.equal(read(mine), before.slice(0, before.indexOf("## First time")));
  run("learning", "on");
  run("note", "wanted a table");
  assert.match(read(mine), /Always[^]*Saving[^]*## Noticed\n\n- [^\n]*wanted a table\n\n## Learning\n/);
  assert.match(read(claude), /one next step[^]*Before each reply/);
  assert.doesNotMatch(read(claude), /wanted a table/);
});
