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
  <img src="assets/cover/cover-animated.svg" alt="An invented example. It comes with good rules, but the same question, why does my battery die so fast, has two answers: one with cats and one with dogs, as each person had asked. Then what one person said in past conversations becomes three rules. They choose two, and it can keep learning, or not." width="100%">
</picture>
<sub>A made-up example.</sub>

**A skill that makes your AI answer the way you like.** · [Español](README.es.md)

It comes with a few rules that make answers short and easy to read. Then you make it yours:

- It goes through your past conversations with all your agents, finds what you keep asking for and proposes rules.
- Or it shows you the same answer written in seven ways, and you pick.
- It can keep learning from how you correct it, or not.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/example/example-en-dark.svg">
    <img src="assets/example/example-en.svg" alt="You ask Claude Code: what should i check before renting a flat? It answers with a long bullet list. You reply: no more bullet lists, write it to me in sentences. always. One line is saved: Write to me in sentences, not bullet lists. In a new conversation, Codex reads the same file and you ask: what do i need to pack for three days of hiking? It answers in sentences." width="480">
  </picture>
  <br><sub>A real run with made-up questions, cut where you see “…”. It is one example, not a measurement.</sub>
</p>

## Install

You need git and Node 18 or later.

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs
```

Open your agent and ask it anything. The first time, it offers all three.

Your preferences live in `~/.config/how-i-like-it/me.md`. You can edit it, and every agent gets the same rules. It has been seen working in Claude Code, Codex, OpenCode and Grok.

| To | Say or run |
|---|---|
| Learn from your past conversations | “go over my past conversations and adapt to how I like my answers” |
| Keep learning, or stop | “learn from me” / “stop learning”, or `node install.mjs learning on` / `off` |
| Choose between sample answers | “let me choose between sample answers” |
| Get ideas for rules | “show me some good rules” |
| Take it out and keep your file | `node install.mjs uninstall` |
| Take it out, your file too | `node install.mjs uninstall --all` |

## What is known

It has only been measured with invented people and questions, and **it has not been shown yet that it gives real people better answers.** With 34 invented people and an earlier version of the skill, the wishes not met fell from 50% with the starting rules of that day to 32% after going through past conversations. A model of the same family that answered judged it, and each person accepted every proposal.

[How it is tested](docs/tests.md) · [Why it exists](docs/product.md) · [How it works](docs/design.md) · [Decisions](docs/DECISIONS.md) · [Roadmap](ROADMAP.md)

## Licence

[MIT](LICENSE).
