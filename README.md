<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/lockup-dark.svg">
    <img src="assets/logo/lockup.svg" alt="How I Like It by Medra" width="420">
  </picture>
</h1>

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/cover/cover-dark.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/cover/cover.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/cover/cover-animated-dark.svg">
  <img src="assets/cover/cover-animated.svg" alt="A person says: Keep it short. The first agent answers: Got it. Two more agents have ditto marks below, meaning the same." width="100%">
</picture>

**Say once how you like to be answered, and all your coding agents know it.**

[Español](README.es.md)

How I Like It is a skill in its first version. It has not been shown to give better answers yet, so do not rely on it.

## The idea

Agents answer everybody in the same way. Some people want the file first and one next step, others want to know why. This skill keeps how you like to be treated in one file that you can read and edit. When you correct an answer, it proposes a rule in one line, and you accept it, change it or delete it. The same file works in all your projects and agents.

A saved rule has been seen working in Claude Code, Codex, OpenCode and Grok. Gemini CLI and Copilot CLI are written from their documentation and have not been tried.

## Try it

It needs Node 18 or later. From a copy of this repository:

```bash
node install.mjs                  # put it in every agent you have
node install.mjs uninstall        # take it out and keep your file
node install.mjs uninstall --all  # take it out and delete your file too
```

## Read next

- [How it is tested](docs/tests.md): what was compared, what went wrong and how to repeat it.
- [The product](docs/product.md): the problem, what exists and the main doubt.
- [Design](docs/design.md): the parts and what works in each agent.
- [Decisions](docs/DECISIONS.md): what is settled and what is open.
- [Roadmap](ROADMAP.md): what comes next.
