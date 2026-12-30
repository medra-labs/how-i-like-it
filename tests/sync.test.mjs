import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { test } from "node:test";

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../skills/how-i-like-it");
const AGENTS = JSON.parse(fs.readFileSync(path.join(SKILL, "assets/agents.json"), "utf8"));
const { main, rules, withNote } = await import(pathToFileURL(path.join(SKILL, "scripts/sync.mjs")));

function setup(t, names = AGENTS.map((a) => a.name)) {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "hili-"));
  t.after(() => fs.rmSync(home, { recursive: true, force: true }));
  const files = {};
  for (const agent of AGENTS.filter((a) => names.includes(a.name))) {
    files[agent.name] = agent.file.replace(/\$\{\w+:-([^}]*)\}/, "$1").replace("~", home);
    fs.mkdirSync(path.dirname(files[agent.name]), { recursive: true });
  }
  const mine = path.join(home, ".config/how-i-like-it/me.md");
  const run = (command, script = main) => {
    const lines = [];
    const code = script(command, { HOME: home }, (line) => lines.push(line));
    return { code, out: lines.join("\n") };
  };
  return { home, files, mine, run };
}

const read = (file) => fs.readFileSync(file, "utf8");

test("sync creates the person's file and reaches every installed agent", (t) => {
  const { files, mine, run } = setup(t);
  for (const file of Object.values(files)) fs.writeFileSync(file, "Mine.\n");
  assert.equal(run("sync").code, 0);
  assert.equal(read(mine), read(path.join(SKILL, "assets/starter.md")));
  assert.equal(read(files.Grok), "Mine.\n", "Grok already reads Claude's file");
  delete files.Grok;
  for (const file of Object.values(files)) assert.match(read(file), /^Mine\.\n[^]*Answer in the first line/);
});

test("remove gives back each file byte for byte", (t) => {
  for (const before of ["Mine.\n", "No newline at the end", "Windows\r\n", "\n\n", "Ends blank\n\n"]) {
    const { files, mine, run } = setup(t, ["Claude Code"]);
    const file = files["Claude Code"];
    fs.writeFileSync(file, before);
    run("sync");
    run("sync");
    run("remove");
    assert.equal(read(file), before);
    assert.ok(fs.existsSync(mine));
  }
});

test("remove keeps what the person wrote before, after and around the copy", (t) => {
  for (const [before, after, left] of [
    ["Mine.\n", "Later.\n", "Mine.\nLater.\n"],
    ["No newline", "Later.\n", "No newline\nLater.\n"],
    ["Mine.\n", "\n## Mine too\n", "Mine.\n\n## Mine too\n"],
    [null, "Later.\n", "Later.\n"],
  ]) {
    const { files, run } = setup(t, ["Claude Code"]);
    const file = files["Claude Code"];
    if (before !== null) fs.writeFileSync(file, before);
    run("sync");
    fs.appendFileSync(file, after);
    fs.writeFileSync(file, `Top.\n${read(file)}`);
    run("sync");
    run("remove");
    assert.equal(read(file), `Top.\n${left}`);
  }
});

test("remove deletes a rules file that only sync had created", (t) => {
  const { files, run } = setup(t, ["Codex"]);
  run("sync");
  assert.ok(fs.existsSync(files.Codex));
  run("remove");
  assert.ok(!fs.existsSync(files.Codex));
});

test("an edit in the person's file replaces the old copy", (t) => {
  const { files, mine, run } = setup(t, ["Codex"]);
  run("sync");
  fs.writeFileSync(mine, "## Always\n- Only this.\n");
  assert.match(run("status").out, /Codex: has an older copy/);
  run("sync");
  assert.match(read(files.Codex), /Only this/);
  assert.doesNotMatch(read(files.Codex), /Answer in the first line/);
  assert.match(run("status").out, /Codex: ready/);
});

test("facts about the person and rules of an app stay in the file, and the person is told", (t) => {
  const { files, mine, run } = setup(t, ["Codex"]);
  run("sync");
  fs.writeFileSync(mine, "## Always\n- A\n## About me\n- diet\n## In Home Budget\n- refunds\n## When deciding\n- B\n## Inbox\n- C\n");
  assert.match(run("sync").out, /Kept out of the agents: About me, In Home Budget$/);
  assert.doesNotMatch(read(files.Codex), /diet|refunds/);
  assert.match(read(files.Codex), /- A\n## When deciding\n- B\n## Inbox\n- C/);
});

test("the first rules are the same in any computer", (t) => {
  const { home, mine } = setup(t, ["Codex"]);
  main("sync", { HOME: home, LANG: "es_ES.UTF-8" }, () => {});
  assert.equal(read(mine), read(path.join(SKILL, "assets/starter.md")));
});

test("what was only noticed never reaches an agent", () => {
  const text = "# Me\n## Always\n- A\n## Noticed\n- secret\n### Detail\n- secret\n## When debugging\n- B\n";
  assert.equal(rules(text), "# Me\n## Always\n- A\n## When debugging\n- B");
});

test("a note goes under Noticed, wherever that section is", () => {
  const note = "- 2026-01-02: wanted the reason";
  const add = (text) => withNote(text, "wanted\n the reason", "2026-01-02");
  assert.equal(add("## Always\n- A\n"), `## Noticed\n\n${note}\n\n## Always\n- A\n`);
  assert.equal(add("- A\n"), `- A\n\n## Noticed\n\n${note}\n`);
  assert.equal(add("## Noticed\n\n- old\n\n## Always\n- A\n"), `## Noticed\n\n- old\n${note}\n\n## Always\n- A\n`);
  assert.equal(add("## Always\n- A\n\n## Noticed\n"), `## Always\n- A\n\n## Noticed\n\n${note}\n`);
});

test("note keeps the rules, prints what was noticed and does not touch the agents", (t) => {
  const { files, mine, run } = setup(t, ["Codex"]);
  const lines = [];
  main("learning", { HOME: path.dirname(path.dirname(path.dirname(mine))) }, () => {}, "on");
  fs.rmSync(files.Codex, { force: true });
  main("note", { HOME: path.dirname(path.dirname(path.dirname(mine))) }, (l) => lines.push(l), "wanted the reason");
  assert.match(lines.join("\n"), /Noticed so far:\n- \d{4}-\d\d-\d\d: wanted the reason$/);
  assert.equal(rules(read(mine)), rules(read(path.join(SKILL, "assets/starter.md")).replace("## Learning (off)", "## Learning").replace("## First time", "## First time (learning decided)")));
  assert.ok(!fs.existsSync(files.Codex));
  assert.equal(run("note").code, 2);
});

test("too many rules, or one that is too long, are reported and nothing is lost", (t) => {
  const { home, files, mine, run } = setup(t, ["Codex"]);
  assert.doesNotMatch(run("sync").out, /limit|TOO/);
  const starter = read(mine);
  const add = (n) => starter.replace("## Saving", `${Array.from({ length: n }, (_, i) => `- Mine ${i}.`).join("\n")}\n\n## Saving`);
  const own = starter.match(/^- /gm).length - 3; // the lines of Saving, Learning and First time are not rules
  fs.writeFileSync(mine, `${add(20 - own)}\n## Noticed\n- one\n- two\n`);
  assert.match(run("sync").out, /^20 rules, the limit/m);
  fs.writeFileSync(mine, add(21 - own));
  const { code, out } = run("sync");
  assert.equal(code, 0);
  assert.match(out, /TOO MANY RULES: 21, and the limit is 20/);
  assert.match(out, /never changed them:\n  - Answer in the first line/);
  assert.doesNotMatch(out, /  - Mine/);
  assert.equal(read(mine), add(21 - own));
  assert.match(read(files.Codex), new RegExp(`- Mine ${20 - own}\\.`));
  const lines = [];
  main("status", { HOME: home, HOW_I_LIKE_IT_RULES: "30" }, (l) => lines.push(l));
  assert.doesNotMatch(lines.join("\n"), /limit/);
  fs.writeFileSync(mine, `## Always\n- ${"long ".repeat(70)}\n`);
  assert.match(run("sync").out, /TOO LONG, more than 300 characters: - long/);
});

test("status changes nothing", (t) => {
  const { files, mine, run } = setup(t);
  assert.match(run("status").out, /not created yet/);
  assert.match(run("status").out, /Claude Code: not set up/);
  assert.ok(!fs.existsSync(mine));
  for (const file of Object.values(files)) assert.ok(!fs.existsSync(file));
});

test("agents that share one file through links get one copy and keep the links", (t) => {
  const { home, files, run } = setup(t, ["Claude Code", "Codex"]);
  const shared = path.join(home, "shared.md");
  fs.writeFileSync(shared, "Shared.\n");
  for (const file of Object.values(files)) fs.symlinkSync(shared, file);
  run("sync");
  assert.equal(read(shared).split("how-i-like-it:start").length, 2);
  for (const file of Object.values(files)) assert.ok(fs.lstatSync(file).isSymbolicLink());
  run("remove");
  assert.equal(read(shared), "Shared.\n");
});

test("OpenCode gets its own file even when Claude's exists", (t) => {
  // Its documentation says it falls back to Claude's file. Version 2.2.6 did not.
  const { files, run } = setup(t, ["Claude Code", "OpenCode"]);
  fs.writeFileSync(files["Claude Code"], "Mine.\n");
  run("sync");
  assert.match(read(files.OpenCode), /Answer in the first line/);
});

test("a Codex override file is reported instead of writing where nobody reads", (t) => {
  const { files, run } = setup(t, ["Codex"]);
  fs.writeFileSync(path.join(path.dirname(files.Codex), "AGENTS.override.md"), "Override.\n");
  assert.match(run("sync").out, /Codex: NOT ready/);
  assert.ok(!fs.existsSync(files.Codex));
});

test("damaged markers stop that agent only, and its file is not touched", (t) => {
  const { files, run } = setup(t, ["Claude Code", "Codex"]);
  const damaged = "Mine.\n<!-- how-i-like-it:end -->\n";
  fs.writeFileSync(files["Claude Code"], damaged);
  const { code, out } = run("sync");
  assert.equal(code, 1);
  assert.match(out, /Claude Code: failed/);
  assert.equal(read(files["Claude Code"]), damaged);
  assert.match(read(files.Codex), /Answer in the first line/);
});

test("each agent can be taken off the list and the rest still work", async (t) => {
  for (const gone of AGENTS) {
    const { home, files, run } = setup(t);
    const copy = path.join(home, "skill");
    fs.cpSync(SKILL, copy, { recursive: true });
    fs.writeFileSync(path.join(copy, "assets/agents.json"), JSON.stringify(AGENTS.filter((a) => a !== gone)));
    const script = await import(pathToFileURL(path.join(copy, "scripts/sync.mjs")));
    for (const file of Object.values(files)) fs.writeFileSync(file, "Mine.\n");
    assert.equal(run("sync", script.main).code, 0);
    for (const [name, file] of Object.entries(files)) {
      const expected = name === "Grok" ? gone.name === "Claude Code" : name !== gone.name;
      assert.equal(read(file).includes("Answer in the first line"), expected, `${name} without ${gone.name}`);
    }
  }
});

test("each line of the starter, learning included, can be deleted", (t) => {
  const { files, mine, run } = setup(t, ["Codex"]);
  main("learning", { HOME: path.dirname(path.dirname(path.dirname(mine))) }, () => {}, "on");
  const starter = read(mine);
  for (const line of starter.split("\n").filter((l) => l.startsWith("- "))) {
    fs.writeFileSync(mine, starter.replace(`${line}\n`, ""));
    assert.equal(run("sync").code, 0);
    assert.ok(!read(files.Codex).includes(line));
    assert.equal(read(files.Codex).match(/^- /gm).length, starter.match(/^- /gm).length - 1);
  }
});

test("SKILL.md follows the open format", () => {
  const [, front] = read(path.join(SKILL, "SKILL.md")).split("---\n");
  const { name, description, compatibility } = Object.fromEntries(front.trim().split("\n").map((l) => l.split(/: (.*)/s)));
  assert.equal(name, path.basename(SKILL));
  assert.ok(description.length <= 1024);
  assert.ok(compatibility.length <= 500);
  assert.ok(compatibility.includes(`Node.js ${JSON.parse(read(path.join(SKILL, "../../package.json"))).engines.node.match(/\d+/)[0]}`));
});

test("every page that SKILL.md sends to is there, and none is left out", () => {
  const links = [...read(path.join(SKILL, "SKILL.md")).matchAll(/\]\(([^)#]+)\)/g)].map(([, link]) => link);
  const pages = fs.readdirSync(path.join(SKILL, "references")).map((name) => `references/${name}`);
  assert.deepEqual([...new Set(links)].sort(), pages.sort());
});

test("learning can be turned off and on, and the person's own words under it are kept", (t) => {
  const { home, files, mine, run } = setup(t, ["Codex"]);
  const ask = (...args) => {
    const lines = [];
    const code = main(args[0], { HOME: home }, (line) => lines.push(line), args[1]);
    return { code, out: lines.join("\n") };
  };
  run("sync");
  assert.match(run("status").out, /Learning as you talk: off/);
  ask("learning", "on");
  fs.writeFileSync(mine, read(mine).replace("## Learning\n", "## Learning\n\n- My own line.\n"));
  const before = read(mine);
  assert.match(run("status").out, /Learning as you talk: on/);
  assert.match(ask("learning", "off").out, /Learning as you talk: off/);
  assert.doesNotMatch(read(files.Codex), /My own line|## Learning/);
  assert.match(read(files.Codex), /Answer in the first line/);
  const off = read(mine);
  assert.match(off, /## First time \(learning decided\)/);
  assert.match(ask("note", "wanted a table").out, /Learning is off/);
  ask("learning", "off");
  run("sync");
  assert.equal(read(mine), off);
  ask("learning", "on");
  assert.equal(read(mine), before);
  assert.match(read(files.Codex), /My own line/);
  assert.equal(ask("learning", "maybe").code, 2);
});

test("learning comes back even if the person deleted its section", (t) => {
  const { home, mine, run } = setup(t, ["Codex"]);
  fs.mkdirSync(path.dirname(mine), { recursive: true });
  fs.writeFileSync(mine, "## Always\n- Mine.\n");
  assert.match(run("status").out, /Learning as you talk: off/);
  main("learning", { HOME: home }, () => {}, "on");
  assert.match(read(mine), /^## Learning\n\n- Before each reply[^\n]*\n\n## Always\n- Mine\.\n$/);
});

test("the offer to look back is made once and never comes back", (t) => {
  const { files, mine, run } = setup(t, ["Codex"]);
  run("sync");
  assert.match(read(files.Codex), /## First time/);
  run("offered");
  const after = read(mine);
  assert.doesNotMatch(after + read(files.Codex), /First time|past conversations/);
  assert.match(after, /## Learning/);
  run("offered");
  run("sync");
  assert.equal(read(mine), after);
});

test("a new install does not learn, and asks only until it is answered", (t) => {
  const { files, mine, run } = setup(t, ["Codex"]);
  run("sync");
  assert.match(read(mine), /^## Learning \(off\)$/m);
  assert.match(read(files.Codex), /## Saving/);
  assert.doesNotMatch(read(files.Codex), /## Learning|Before each reply/);
  assert.match(read(files.Codex), /## First time/);
  assert.match(run("sync").out, /Not offered yet/);
  run("offered");
  assert.doesNotMatch(read(files.Codex), /## First time/);
  assert.doesNotMatch(run("sync").out, /Not offered yet/);
});
