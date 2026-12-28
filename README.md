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
  <img src="assets/cover/cover-animated.svg" alt="An invented example. The same answer, first as one solid paragraph and then with what matters first and three steps. Then phrases said in different conversations become a proposal, and what is accepted stays on a page." width="100%">
</picture>
<sub>A made-up example.</sub>

**How I Like It is a skill that makes your AI answer the way you like.** · [Español](README.es.md)

You correct your AI on the same things again and again, and it forgets. How I Like It comes with a few rules that make answers easy to read, and it saves what you ask it to. But what is best for one person is not for another: it can go over your past conversations and propose your own rules, and you choose which to keep. It can also keep learning from how you correct it, or not. The first time, it asks about both: your past conversations and whether to keep learning. Until you say yes to that, it does not learn by itself. The same rules work in Claude Code, Codex, OpenCode and Grok.

Going over past conversations works only in Claude Code and Codex for now.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/example/example-en-dark.svg">
    <img src="assets/example/example-en.svg" alt="You ask Claude Code: what should i check before renting a flat? It answers with a long bullet list. You reply: no more bullet lists, write it to me in sentences. always. One line is saved: Write to me in sentences, not bullet lists. In a new conversation, Codex reads the same file and you ask: what do i need to pack for three days of hiking? It answers in sentences." width="480">
  </picture>
  <br><sub>A real run with made-up questions, cut where you see “…”. It is one example, not a measurement.</sub>
</p>

Your preferences live in one file, `~/.config/how-i-like-it/me.md`. You can read it and edit it, and the skill copies it to each agent. [Read the whole conversations](docs/examples/README.md).

## Install

You need git and Node 18 or later. This puts it in the agents it finds on your computer, and they all follow the same file:

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs
```

Then open your agent and ask it anything. In that first conversation it asks whether to go over your past ones and whether to keep learning. You can change your mind at any time.

| To | Do this |
|---|---|
| Let it learn from your corrections | Say “learn from me”, or run `node install.mjs learning on` |
| Stop it | Say “stop learning”, or run `node install.mjs learning off` |
| Adapt to your past conversations | Say “go over my past conversations and adapt to how I like my answers” |
| Take it out and keep your file | `node install.mjs uninstall` |
| Take it out, your file too | `node install.mjs uninstall --all` |

## What is known

A first version, measured only with invented people and questions. **It has not been shown yet that it gives real people better answers.**

- **It saves what you tell it:** 20 of 20 clear corrections with Claude Sonnet, and 20 of 20 with Claude Haiku.
- **Agents follow it most of the time, not always:** Codex in 27 of 28 answers, Sonnet in 23 of 28 and Haiku in 46 of 56.
- **Correct one agent and another one follows:** after a correction to Claude Code, Codex broke the rule in 1 of 6 answers. Without the correction, in 4 of 6.
- **Looking back was measured once:** on invented conversations it found 46 of 48 things that repeated, and 4 of its 47 rules came out in another language. One judge only, so it is provisional.
- **And what it saves fits new answers better:** with 34 invented people, the wishes not met fell from 50% with the starting rules of that day (three, since replaced) to 32% after looking back. A model of [the same family that answered](docs/research/8-starting-rules-and-looking-back.md#result-with-the-new-people-27-december-2026) judged it, and each person accepted every proposal.
- **Seen working** in Claude Code, Codex, OpenCode and Grok. Gemini CLI and Copilot CLI have not been tried.

## More

[How it is tested](docs/tests.md) · [Why it exists](docs/product.md) · [How it works](docs/design.md) · [Decisions](docs/DECISIONS.md) · [Roadmap](ROADMAP.md)

## Licence

[MIT](LICENSE).
