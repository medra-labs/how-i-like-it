import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { test } from "node:test";

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SKILL = path.join(REPO, "skills", fs.readdirSync(path.join(REPO, "skills"))[0]);
const { look, main } = await import(pathToFileURL(path.join(SKILL, "scripts/history.mjs")));

const NOW = new Date().toISOString();
const OLD = "2020-01-01T10:00:00Z";
const claude = (type, content, more = {}) => ({ type, timestamp: NOW, cwd: "/work/shop", message: { content }, ...more });
const codex = (type, item) => ({ type: "event_msg", timestamp: NOW, payload: { type: "item_completed", item: { type, content: [item] } } });

function setup(t, file, lines) {
  const HOME = fs.mkdtempSync(path.join(os.tmpdir(), "hist-"));
  t.after(() => fs.rmSync(HOME, { recursive: true, force: true }));
  const target = path.join(HOME, file);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, `${lines.map((l) => JSON.stringify(l)).join("\n")}\nnot json\n`);
  return (...args) => {
    const out = [];
    const code = main(args, { HOME }, (line) => out.push(line));
    return { code, out: out.join("\n") };
  };
}

const CLAUDE = [
  claude("user", "hidden: old", { timestamp: OLD }),
  claude("user", "why is the export empty"),
  claude("assistant", [{ type: "text", text: "# Cause\n- The job runs first." }, { type: "tool_use", name: "Read" }]),
  claude("user", [{ type: "tool_result", content: "hidden: a file" }]),
  claude("user", "hidden: a subagent", { isSidechain: true }),
  claude("user", "hidden: another agent", { origin: { kind: "peer" } }),
  claude("user", "<system-reminder>hidden: the program</system-reminder>"),
  claude("assistant", [{ type: "text", text: "Swap them." }]),
  claude("user", [{ type: "text", text: "and the command?" }]),
];

test("without --read it says what there is and shows no conversation", (t) => {
  const run = setup(t, ".claude/projects/x/1.jsonl", CLAUDE);
  const { code, out } = run("--agent", "claude");
  assert.equal(code, 0);
  assert.match(out, /^1 conversations of claude, .* 2 messages typed\.\nProjects: shop\n/);
  assert.doesNotMatch(out, /export|command/);
});

test("--read shows only what the person typed, with how the answer before it looked", (t) => {
  const run = setup(t, ".claude/projects/x/1.jsonl", CLAUDE);
  const { out } = run("--agent", "claude", "--read");
  assert.match(out, /PERSON: why is the export empty\n\(answer: .*1 list items, 1 headings\. It starts: # Cause - The job runs first\. Swap them\.\)\nPERSON: and the command\?$/);
  assert.doesNotMatch(out, /hidden/);
  assert.doesNotMatch(run("--agent", "claude", "--read", "--without-answers").out, /answer|Swap/);
});

test("Codex conversations are read, each message once", (t) => {
  const run = setup(t, ".codex/sessions/2026/01/02/rollout.jsonl", [
    { type: "session_meta", timestamp: NOW, payload: { cwd: "/work/api" } },
    { type: "event_msg", timestamp: NOW, payload: { type: "user_message", message: "fix the login" } },
    codex("UserMessage", { type: "text", text: "fix the login" }),
    { type: "response_item", timestamp: NOW, payload: { role: "user", content: [{ type: "input_text", text: "hidden rules" }] } },
    codex("AgentMessage", { type: "Text", text: "Done." }),
    codex("UserMessage", { type: "text", text: "how did you check it" }),
  ]);
  const { out } = run("--agent", "codex", "--read");
  assert.match(out, /, api\nPERSON: fix the login\n\(answer: 1 words\. It starts: Done\.\)\nPERSON: how did you check it$/);
});

test("an agent only reads its own, and has to say which one it is", (t) => {
  const run = setup(t, ".claude/projects/x/1.jsonl", CLAUDE);
  assert.match(run("--agent", "codex", "--read").out, /^No conversations of codex/);
  assert.equal(run("--read").code, 2);
  assert.equal(run("--agent", "claude", "--all").code, 2);
});

test("a code block is counted as one and not as words", () => {
  assert.equal(look("Run this:\n```\n- a b c\n```\n| x | y |\n"), "7 words, 1 table lines, 1 code blocks");
});

test("looking back can be deleted and the rest does not notice", () => {
  const rest = ["agents.json", "starter.md", "starter.es.md", "scripts/sync.mjs"];
  for (const file of rest) assert.doesNotMatch(fs.readFileSync(path.join(SKILL, file), "utf8"), /look-back|history\.mjs/, file);
});
