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
  assert.equal(read(mine), "## Always\r\n- A\r\n\r\n## Always\r\n\r\n- Other.\r\n\r\n## Saving\r\n- B\r\n");
  const bare = "- Mine.\n\n## First time\n\n- Other.\n";
  fs.writeFileSync(mine, bare);
  run("offered");
  assert.match(read(mine), /^- Mine\.\n\n## Always\n\n- Other\.\n+$/);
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

test("the person's file and an agent's file can be the same one", (t) => {
  const { run, claude, mine } = setup(t);
  fs.writeFileSync(claude, "Mine.\n");
  fs.symlinkSync(claude, mine);
  assert.match(run("sync").out, /Claude Code: ready, it reads your own file/);
  assert.equal(read(claude), "Mine.\n");
});

test("permissions stay, and a read-only file or a link to nothing is not written", { skip: windows }, (t) => {
  const { run, claude } = setup(t);
  fs.symlinkSync("../dotfiles/CLAUDE.md", claude);
  assert.match(run("sync").out, /Claude Code: failed, /);
  assert.equal(fs.readlinkSync(claude), "../dotfiles/CLAUDE.md");
  fs.rmSync(claude);
  fs.writeFileSync(claude, "Mine.\n");
  fs.chmodSync(claude, 0o666);
  run("sync");
  assert.equal(fs.statSync(claude).mode & 0o777, 0o666);
  run("remove");
  if (root) return;
  fs.chmodSync(claude, 0o444);
  assert.match(run("sync").out, /Claude Code: failed, /);
  assert.equal(read(claude), "Mine.\n");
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

test("copies that one version left next to the files go away, unless they hold something else", (t) => {
  for (const command of ["sync", "remove"]) {
    const { run, claude } = setup(t);
    fs.writeFileSync(claude, "Mine.\n");
    run("sync");
    assert.deepEqual(fs.readdirSync(path.dirname(claude)), ["CLAUDE.md"]);
    fs.writeFileSync(`${claude}.before-how-i-like-it`, "Mine.\n");
    fs.writeFileSync(`${claude}.before-how-i-like-it-2`, "Something else.\n");
    run(command);
    assert.deepEqual(fs.readdirSync(path.dirname(claude)).sort(), ["CLAUDE.md", "CLAUDE.md.before-how-i-like-it-2"]);
  }
});

test("a file that cannot be read does not stop the person from removing the rules", (t) => {
  const { run, claude, codex } = setup(t);
  fs.writeFileSync(claude, Buffer.from("espa\xf1ol\n", "latin1"));
  run("sync");
  assert.equal(run("remove").code, 0);
  assert.ok(!fs.existsSync(codex));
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
