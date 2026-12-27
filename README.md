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

## Before and after

You told Claude Code, once: *no more bullet lists, write it to me in sentences. always*

It saved one line in your file: **`Write to me in sentences, not bullet lists.`**

Later you ask Codex, another agent, what to pack for three days of hiking:

| Without that line | With it |
|---|---|
| For a three-day hike, pack enough for the weather and route, and keep your load as light as you can:<br>• **Water:** bottles or a reservoir, plus a filter…<br>• **Food:** three days of meals and snacks…<br>*and six more* | For a three-day hike, pack the basics for staying safe, warm, hydrated, and fed…<br><br>Bring a comfortable, broken-in backpack, hiking boots or shoes, three days of food plus a little extra, and enough water… |

Real answers from 27 December 2026, cut at the "…". [The whole conversations](docs/examples/README.md).

## Install

You need git and Node 18 or later. This puts it in every agent you have:

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs
```

To take it out and keep your file: `node install.mjs uninstall`. Your file is `~/.config/how-i-like-it/me.md`, and you can change or delete any line.

## What is known

A first version, measured only with invented people and questions. **It has not been shown yet that it gives better answers.**

- **It saves what you tell it:** 20 of 20 clear corrections with Claude Sonnet, and 20 of 20 with Claude Haiku.
- **Agents follow it most of the time, not always:** Codex in 27 of 28 answers, Sonnet in 23 of 28 and Haiku in 46 of 56.
- **Seen working** in Claude Code, Codex, OpenCode and Grok. Gemini CLI and Copilot CLI have not been tried.

## More

[How it is tested](docs/tests.md) · [Why it exists](docs/product.md) · [How it works](docs/design.md) · [Decisions](docs/DECISIONS.md) · [Roadmap](ROADMAP.md)

## Licence

[MIT](LICENSE).
