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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/before-after/en-dark.png">
  <img src="assets/before-after/en.png" width="900" alt="Why is the sky blue? By default, 174 words: The sky is blue because of Rayleigh scattering. Sunlight contains all the visible colors, and as it passes through the atmosphere, gas molecules (mostly nitrogen and oxygen) scatter shorter wavelengths far more strongly than longer ones. The strength of the effect goes as 1/λ⁴, so blue light at about 450 nm scatters roughly 4 times more than red light at about 650 nm. That scattered blue light reaches your eyes from every direction, so the whole sky looks blue. Why not violet? Violet scatters even more than blue, but the sun emits less of it, some is absorbed high in the atmosphere, and our eyes are less sensitive to it. The mix that reaches us registers as blue. Why are sunsets red? When the sun is low, its light travels through much more atmosphere. Most of the blue is scattered out of the direct path, leaving the reds and oranges. Why are clouds white? Cloud droplets are much larger than the wavelengths of visible light, so they scatter all colors about equally (Mie scattering). — With your rules, 45 words: Air scatters sunlight&#x27;s short blue waves far more than its long red ones, like small ripples bouncing off pebbles while big waves roll past, so blue reaches your eyes from every direction (at sunset, the light crosses more air and loses its blue, leaving red).">
</picture>

<sub>Real answers from Claude Opus 5.6, one run each, with someone’s rules: one line, and an everyday comparison when they ask why. [Read them as text](docs/examples/before-after.md).</sub>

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

*Why do my glasses fog up when I come in?*

| You like | You get |
|---|---|
| One line | Warm, damp air touches the cold glass and its water turns into tiny drops. |
| Telegram | Air inside warm, damp. Glasses cold. They touch. Water turns into tiny drops. |
| Like a friend | Ugh, so annoying, right when you walk in! It's the warm, damp air: it touches your cold glasses and its water turns into tiny drops. |
| Expert to expert | The lens is below the dew point of the indoor air, so the vapour condenses on it. |

It shows you three answers at a time and you pick. In about five short rounds it learns how you like them, and all your agents follow it.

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

The Claude and ChatGPT apps do not read that file. Say “give me my rules for the app” and paste the text in their settings. If your rules change, paste it again.

## Remove

Tell your agent: “remove how-i-like-it from all my agents”. Then:

```bash
npx skills remove how-i-like-it -g
```

Your file stays, in case you come back.

## Status

First version, tested only with invented people. It is not proven yet that it gives real people better answers. [See the tests](docs/tests.md).

[MIT](LICENSE) © Medra
