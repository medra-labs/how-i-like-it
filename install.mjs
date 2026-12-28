#!/usr/bin/env node
// Puts the skill where agents look for it and copies the rules into them. `uninstall` undoes it.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const SKILLS = path.join(path.dirname(fileURLToPath(import.meta.url)), "skills");
const NAME = fs.readdirSync(SKILLS)[0];
const { main: sync, personFile, places } = await import(`./skills/${NAME}/scripts/sync.mjs`);

/** The one question of a new install, in the language of the computer. */
const QUESTIONS = {
  en: "Should I learn from how you correct my answers? If not, I only save what you ask me to. [y/N] ",
  es: "¿Quieres que aprenda de cómo corriges mis respuestas? Si no, solo guardo lo que tú me pidas. [s/N] ",
};
const YES = /^(y|yes|s|si|sí)$/i;

const language = (env) => (env.LC_ALL || env.LC_MESSAGES || env.LANG || "").slice(0, 2);

/** A rule to try, in the language of the computer. It must not clash with the starting rules. */
const EXAMPLES = {
  en: "From now on, answer without bold text.",
  es: "A partir de ahora, contéstame sin negritas.",
};

const exists = (file) => fs.lstatSync(file, { throwIfNoEntry: false }) !== undefined;
const isOurs = (folder) => {
  const skill = path.join(folder, "SKILL.md");
  return fs.existsSync(skill) && fs.readFileSync(skill, "utf8").includes(`\nname: ${NAME}\n`);
};

function removeEmpty(folder, levels) {
  for (; levels > 0 && fs.existsSync(folder) && fs.readdirSync(folder).length === 0; levels--) {
    fs.rmdirSync(folder);
    folder = path.dirname(folder);
  }
}

export function main(args = [], env = process.env, log = console.log) {
  const [command = "install", ...flags] = args;
  if (command === "learning") return sync("learning", env, log, flags.join(" "));
  const allowed = { install: ["--learn", "--no-learn"], uninstall: ["--all"] }[command];
  if (!allowed || flags.some((flag) => !allowed.includes(flag))) {
    log(`Usage: ${NAME} [install [--learn | --no-learn] | learning on | learning off | uninstall [--all]]\n  --all  delete your own file too`);
    return 2;
  }
  const foreign = places(env).find((folder) => exists(folder) && !isOurs(folder));
  if (foreign) {
    log(`Stopped, nothing changed: ${foreign} is something else.`);
    return 1;
  }
  if (command === "install") {
    for (const folder of places(env)) {
      fs.rmSync(folder, { recursive: true, force: true });
      fs.cpSync(path.join(SKILLS, NAME), folder, { recursive: true });
    }
    const answer = flags.includes("--learn") ? "on" : flags.includes("--no-learn") ? "off" : null;
    let failed = sync("sync", env, answer ? () => {} : log);
    if (answer) failed = sync("learning", env, log, answer) || failed;
    const mine = fs.readFileSync(personFile(env), "utf8");
    if (/^## Learning[ \t]*\r?$/m.test(mine)) {
      log("\nIt learns when you correct it. To turn that off: node install.mjs learning off");
      log("Make it yours: open Claude Code or Codex and say");
      log('  "Go over my past conversations and adapt to how I like my answers."');
      log("It asks before it reads anything.");
    } else {
      const pending = /^## First time/m.test(mine);
      log(`\nIt only saves what you ask.${pending ? " In your first conversation your agent asks if it should learn too." : ""}`);
      log("To let it learn from your corrections: node install.mjs learning on");
    }
    log("\nTry it: open a new session, ask something, and then say how you would rather have it. For example:");
    log(`  "${EXAMPLES[language(env)] ?? EXAMPLES.en}"`);
    return failed;
  }
  const failed = sync("remove", env, log);
  if (failed) return failed;
  for (const folder of places(env)) {
    fs.rmSync(folder, { recursive: true, force: true });
    removeEmpty(path.dirname(folder), folder.includes(`${path.sep}.agents${path.sep}`) ? 2 : 1);
  }
  const mine = personFile(env);
  if (flags.includes("--all")) {
    fs.rmSync(mine, { force: true });
    removeEmpty(path.dirname(mine), 2);
  }
  log(fs.existsSync(mine) ? `Removed. Your own file stays: ${mine}` : "Removed. Nothing is left.");
  return 0;
}

if (process.argv[1] && fs.realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  const installing = (args[0] ?? "install") === "install" && !args.some((arg) => /learn/.test(arg));
  if (installing && process.stdin.isTTY && !fs.existsSync(personFile())) {
    const { createInterface } = await import("node:readline/promises");
    const reader = createInterface({ input: process.stdin, output: process.stdout });
    const said = await reader.question(QUESTIONS[language(process.env)] ?? QUESTIONS.en);
    reader.close();
    args.splice(0, 1, "install", YES.test(said.trim()) ? "--learn" : "--no-learn");
  }
  process.exitCode = main(args);
}
