import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { test } from "node:test";

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const NAME = fs.readdirSync(path.join(REPO, "skills"))[0];

function home(t) {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), "inst-"));
  t.after(() => fs.rmSync(folder, { recursive: true, force: true }));
  return folder;
}

function run(HOME, args, repo = REPO) {
  const options = { env: { PATH: process.env.PATH, HOME }, encoding: "utf8" };
  return execFileSync(process.execPath, [path.join(repo, "install.mjs"), ...args], options);
}

/** Every path under a folder, with the content of the files. */
function snapshot(folder) {
  return Object.fromEntries(fs.readdirSync(folder, { recursive: true }).sort().map((name) => {
    const file = path.join(folder, name);
    return [name, fs.statSync(file).isFile() ? fs.readFileSync(file, "utf8") : null];
  }));
}

function lived(t) {
  const HOME = home(t);
  for (const folder of [".claude/skills/other", ".codex", ".config/opencode"]) {
    fs.mkdirSync(path.join(HOME, folder), { recursive: true });
  }
  fs.writeFileSync(path.join(HOME, ".claude/CLAUDE.md"), "Mine, no newline");
  fs.writeFileSync(path.join(HOME, ".claude/skills/other/SKILL.md"), "Another skill\n");
  return HOME;
}

test("installing twice and uninstalling with --all leaves the home as it was", (t) => {
  const HOME = lived(t);
  const before = snapshot(HOME);
  run(HOME, []);
  run(HOME, []);
  assert.ok(fs.existsSync(path.join(HOME, ".agents/skills", NAME, "SKILL.md")));
  assert.ok(fs.existsSync(path.join(HOME, ".claude/skills", NAME, "scripts/sync.mjs")));
  assert.match(fs.readFileSync(path.join(HOME, ".codex/AGENTS.md"), "utf8"), /How to treat me/);
  run(HOME, ["uninstall", "--all"]);
  assert.deepEqual(snapshot(HOME), before);
});

test("files of every kind that the person already had come back, and so does what they add later", (t) => {
  const HOME = lived(t);
  const at = (name) => path.join(HOME, name);
  fs.mkdirSync(at(".gemini"));
  fs.mkdirSync(at("dotfiles"));
  fs.writeFileSync(at(".codex/AGENTS.md"), "Windows\r\nlines\r\n");
  fs.writeFileSync(at(".claude/settings.json"), "{}\n");
  fs.writeFileSync(at("dotfiles/gemini.md"), "Linked.\n");
  fs.symlinkSync(at("dotfiles/gemini.md"), at(".gemini/GEMINI.md"));
  const before = snapshot(HOME);
  run(HOME, []);
  const once = snapshot(HOME);
  run(HOME, []);
  assert.deepEqual(snapshot(HOME), once);
  assert.match(once["dotfiles/gemini.md"], /How to treat me/);
  fs.appendFileSync(at("dotfiles/gemini.md"), "Later.\n");
  run(HOME, ["uninstall", "--all"]);
  assert.deepEqual(snapshot(HOME), { ...before, "dotfiles/gemini.md": "Linked.\nLater.\n", ".gemini/GEMINI.md": "Linked.\nLater.\n" });
  assert.equal(fs.readlinkSync(at(".gemini/GEMINI.md")), at("dotfiles/gemini.md"));
});

test("a home that only had Claude Code is left without new folders", (t) => {
  const HOME = home(t);
  fs.mkdirSync(path.join(HOME, ".claude"));
  run(HOME, []);
  run(HOME, ["uninstall", "--all"]);
  assert.deepEqual(snapshot(HOME), { ".claude": null });
});

test("uninstall alone keeps the person's file, and installing again uses it", (t) => {
  const HOME = lived(t);
  const mine = path.join(HOME, ".config", NAME, "me.md");
  run(HOME, []);
  fs.writeFileSync(mine, "## Always\n- Mine.\n");
  assert.match(run(HOME, ["uninstall"]), /Your own file stays/);
  run(HOME, []);
  assert.match(fs.readFileSync(path.join(HOME, ".codex/AGENTS.md"), "utf8"), /- Mine\./);
});

test("a different skill with the same folder name is not touched", (t) => {
  const HOME = lived(t);
  const folder = path.join(HOME, ".claude/skills", NAME);
  fs.mkdirSync(folder);
  fs.writeFileSync(path.join(folder, "SKILL.md"), "---\nname: another\n---\n");
  const before = snapshot(HOME);
  assert.throws(() => run(HOME, []));
  assert.deepEqual(snapshot(HOME), before);
});

test("the product has one name everywhere", () => {
  const text = (file) => fs.readFileSync(path.join(REPO, file), "utf8");
  const title = "How I Like It";
  assert.equal(title.toLowerCase().replaceAll(" ", "-"), NAME);
  assert.equal(JSON.parse(text("package.json")).name, NAME);
  for (const file of ["README.md", "README.es.md"]) {
    assert.ok(text(file).includes(`alt="${title} by Medra"`), file);
    for (const [, image] of text(file).matchAll(/(?:src|srcset)="([^"]+)"/g)) assert.ok(fs.existsSync(path.join(REPO, image)), image);
  }
  assert.match(text(`skills/${NAME}/SKILL.md`), new RegExp(`^---\nname: ${NAME}\n[^]*\n# ${title}\n`));
  for (const file of ["starter.md", "starter.es.md"]) assert.ok(text(`skills/${NAME}/${file}`).includes(`\`${NAME}\``), file);
});

test("the product can be renamed by renaming the folder and the text", (t) => {
  const copy = home(t);
  const HOME = lived(t);
  const before = snapshot(HOME);
  fs.copyFileSync(path.join(REPO, "install.mjs"), path.join(copy, "install.mjs"));
  fs.cpSync(path.join(REPO, "skills", NAME), path.join(copy, "skills/new-name"), { recursive: true });
  for (const file of ["SKILL.md", "starter.md", "starter.es.md"]) {
    const target = path.join(copy, "skills/new-name", file);
    fs.writeFileSync(target, fs.readFileSync(target, "utf8").replaceAll(NAME, "new-name"));
  }
  run(HOME, [], copy);
  assert.ok(fs.existsSync(path.join(HOME, ".config/new-name/me.md")));
  assert.doesNotMatch(JSON.stringify(snapshot(HOME)), new RegExp(NAME));
  run(HOME, ["uninstall", "--all"], copy);
  assert.deepEqual(snapshot(HOME), before);
});

test("learning is turned off from the installer, and installing again respects it", (t) => {
  const HOME = lived(t);
  const rules = () => fs.readFileSync(path.join(HOME, ".claude/CLAUDE.md"), "utf8");
  run(HOME, []);
  assert.match(run(HOME, ["learning", "on"]), /Learning as you talk: on/);
  assert.match(rules(), /## Learning/);
  run(HOME, ["learning", "off"]);
  run(HOME, []);
  assert.doesNotMatch(rules(), /## Learning/);
  assert.match(rules(), /Answer what I asked/);
  run(HOME, ["learning", "on"]);
  assert.match(rules(), /## Learning/);
});

test("the rule it proposes to try is in the language of the computer", (t) => {
  const said = (LANG) => execFileSync(process.execPath, [path.join(REPO, "install.mjs")], { env: { PATH: process.env.PATH, HOME: home(t), LANG }, encoding: "utf8" });
  assert.match(said("es_ES.UTF-8"), /sin negritas/);
  assert.match(said("fr_FR.UTF-8"), /without bold text/);
});

const DESCRIPTIONS = JSON.parse(fs.readFileSync(path.join(REPO, "skills", NAME, "descriptions.json"), "utf8"));
const described = (HOME) => [".agents/skills", ".claude/skills"].map((folder) =>
  fs.readFileSync(path.join(HOME, folder, NAME, "SKILL.md"), "utf8").match(/^description: (.*)$/m)[1]);

const hasPart = (HOME) => [".agents/skills", ".claude/skills"].map((folder) =>
  fs.readFileSync(path.join(HOME, folder, NAME, "SKILL.md"), "utf8").includes("# Learning is on"));

test("the skill ships with the description that does not react, and the other one is only for learning", () => {
  assert.equal(fs.readFileSync(path.join(REPO, "skills", NAME, "SKILL.md"), "utf8").match(/^description: (.*)$/m)[1], DESCRIPTIONS.off);
  for (const text of Object.values(DESCRIPTIONS)) assert.ok(text.length <= 1024);
});

test("install, say no, then yes, then update: the description follows me.md", (t) => {
  const HOME = lived(t);
  const both = (which) => assert.deepEqual(described(HOME), [DESCRIPTIONS[which], DESCRIPTIONS[which]]);
  run(HOME, []);
  run(HOME, ["learning", "off"]);
  both("off");
  assert.match(fs.readFileSync(path.join(HOME, ".claude/CLAUDE.md"), "utf8"), /## First time \(learning decided\)/);
  assert.doesNotMatch(fs.readFileSync(path.join(HOME, ".claude/CLAUDE.md"), "utf8"), /## Learning/);
  assert.match(run(HOME, ["learning", "on"]), /from your next conversation/);
  both("on");
  run(HOME, []);
  both("on");
  assert.deepEqual(hasPart(HOME), [true, true]);
  const page = fs.readFileSync(path.join(HOME, ".claude/skills", NAME, "SKILL.md"), "utf8");
  run(HOME, []);
  assert.equal(fs.readFileSync(path.join(HOME, ".claude/skills", NAME, "SKILL.md"), "utf8"), page);
  run(HOME, ["learning", "off"]);
  both("off");
  assert.deepEqual(hasPart(HOME), [false, false]);
  assert.equal(fs.readFileSync(path.join(HOME, ".claude/skills", NAME, "SKILL.md"), "utf8"), fs.readFileSync(path.join(REPO, "skills", NAME, "SKILL.md"), "utf8"));
  assert.equal(fs.readFileSync(path.join(REPO, "skills", NAME, "SKILL.md"), "utf8").match(/^description: (.*)$/m)[1], DESCRIPTIONS.off);
});

test("a skill folder that cannot be written is said so, and me.md still decides", { skip: process.getuid?.() === 0 }, (t) => {
  const HOME = lived(t);
  run(HOME, []);
  const folders = [".agents/skills", ".claude/skills"].map((folder) => path.join(HOME, folder, NAME));
  for (const folder of folders) fs.chmodSync(folder, 0o500);
  const script = path.join(folders[1], "scripts/sync.mjs");
  const out = execFileSync(process.execPath, [script, "learning", "on"], { env: { PATH: process.env.PATH, HOME }, encoding: "utf8" });
  assert.match(out, /Could not change the skill's description/);
  assert.match(fs.readFileSync(path.join(HOME, ".claude/CLAUDE.md"), "utf8"), /## Learning/);
  for (const folder of folders) fs.chmodSync(folder, 0o700);
});

test("one copy shared by a link is changed once, and the link stays", (t) => {
  const HOME = lived(t);
  run(HOME, []);
  const [shared, linked] = [".agents/skills", ".claude/skills"].map((folder) => path.join(HOME, folder, NAME));
  fs.rmSync(linked, { recursive: true });
  fs.symlinkSync(shared, linked);
  execFileSync(process.execPath, [path.join(linked, "scripts/sync.mjs"), "learning", "on"], { env: { PATH: process.env.PATH, HOME } });
  assert.deepEqual(described(HOME), [DESCRIPTIONS.on, DESCRIPTIONS.on]);
  assert.ok(fs.lstatSync(linked).isSymbolicLink());
});
