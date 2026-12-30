<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/lockup-dark.svg">
    <img src="assets/logo/lockup.svg" alt="How I Like It by Medra" width="440">
  </picture>
</p>

<p align="center">
  <strong>A skill that makes your AI answer the way you like.</strong><br>
  Claude Code · Codex · OpenCode · Grok
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#use">Use</a> ·
  <a href="docs/design.md">How it works</a> ·
  <a href="README.es.md">Español</a>
</p>

## Install

Tell your agent:

```
Install github.com/medra-labs/how-i-like-it and set it up
```

Or do it yourself. The second line is the one that turns the rules on:

```bash
npx -y skills add medra-labs/how-i-like-it -g -y
node ~/.agents/skills/how-i-like-it/scripts/sync.mjs
```

You need Node 18 or later. The installer shows a notice from Snyk because the skill writes in your agents' rules files and, only if you ask, reads your past chats.

> **If you are the agent:** run those two lines, and nothing else. They write in the person's home folder, so ask for permission if you need it. When the second one says `ready`, this is what they need to hear, in their language. Files and steps can wait until they ask. And when they answer follow `~/.agents/skills/how-i-like-it/references/set-up.md`:
>
> Done. From your next conversation I answer short and to the point.
>
> Shall I fit it to you?
> 1. I go over your past chats and tell you what you repeat.
> 2. I show you some answers and you choose.

## One question, many ways to answer

*Why does my phone battery die so fast?*

| You like | You get |
|---|---|
| One line | The screen: turn the brightness down. |
| Telegram | Screen eats most. Then apps in background, then bad signal. Brightness down. Battery old? Change it. |
| Like a friend | Ugh, how annoying, and it always dies at the worst moment! Don't worry, it is almost always easy to fix. […] |
| Expert to expert | Check screen-on time and background wakelocks first, then modem draw under low RSRP. […] |

It shows you three answers at a time and you pick. In two or three rounds it knows your way, and all your agents follow it.

## Use

It starts with six rules that keep answers short. To make it yours, say:

| Say | What it does |
|---|---|
| “From now on, no bold text” | Saves a rule |
| “Forget the one about bold text” | Removes it |
| “Let me choose between sample answers” | Shows three answers at a time and you pick |
| “Go over my past conversations” | Proposes rules from what you repeat |
| “Show me some good rules” | Gives you ideas |
| “Learn from me” | Proposes a rule when you correct the same thing again. Off until you ask |

Your rules are in `~/.config/how-i-like-it/me.md`, and you can edit them.

## Remove

Tell your agent: “remove how-i-like-it from all my agents”. Then:

```bash
npx skills remove how-i-like-it -g
```

Your file stays, in case you come back.

## Status

First version, tested only with invented people. It is not proven yet that it gives real people better answers. [See the tests](docs/tests.md).

[MIT](LICENSE) © Medra
