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

## What it looks like

**1.** You ask Claude Code what to check before renting a flat. It answers with 18 bullet points:

> **Contract and money**
> - **Total monthly cost:** rent plus service charges, utilities, internet and any fees. Ask what is and isn't included.
> - **Deposit:** the amount, where it's held, and when and how you get it back. …

**2.** You tell it: *no more bullet lists, write it to me in sentences. always*

**3.** One line is saved in your file: **`Write to me in sentences, not bullet lists.`**

**4.** Later you ask Codex, another agent, what to pack for three days of hiking:

| Codex, if you had not said anything | Codex, after what you told Claude Code |
|---|---|
| For a three-day hike, pack enough for the weather and route, and keep your load as light as you can:<br>• **Water:** bottles or a reservoir, plus a filter…<br>• **Food:** three days of meals and snacks…<br>• **Navigation:** map and compass or a GPS device…<br>*and five more* | For a three-day hike, pack the basics for staying safe, warm, hydrated, and fed; adjust for the weather and whether you’ll camp overnight.<br><br>Bring a comfortable, broken-in backpack, hiking boots or shoes, three days of food plus a little extra, and enough water… |

Real answers from 27 December 2026, cut at the "…": [the whole conversations and the test they come from](docs/examples/README.md).

## The idea

Agents answer everybody in the same way. Some people want the file first and one next step, others want to know why. This skill keeps how you like to be treated in one file that you can read and edit. When you say how you want it from now on, it saves one line and tells you. When you only react, it waits until it happens again and proposes a line. You can change or delete any of them. The same file works in all your projects and agents.

## Try it

It needs git and Node 18 or later.

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs                  # put it in every agent you have
```

To take it out:

```bash
node install.mjs uninstall        # take it out and keep your file
node install.mjs uninstall --all  # take it out and delete your file too
```

## What is known and what is missing

This is a first version. It has not been shown yet that it gives better answers, so do not rely on it. All of this was measured with invented people and questions, and [here is how](docs/tests.md).

- **It saves what you tell it.** Claude Sonnet and Claude Haiku saved 20 of 20 clear corrections each.
- **Agents do not always follow it.** In new conversations Codex followed the rule in 27 of 28 answers, Sonnet in 23 of 28 and Haiku in 46 of 56. Haiku ignores "no bold".
- **Where it works:** a saved rule has been seen working in Claude Code, Codex, OpenCode and Grok. Gemini CLI and Copilot CLI are written from their documentation and have not been tried.
- **Missing:** people. Nobody has compared the answers yet, only programs and models.

## Read next

- [How it is tested](docs/tests.md): what was compared, what went wrong and how to repeat it.
- [The product](docs/product.md): the problem, what exists and the main doubt.
- [Design](docs/design.md): the parts and what works in each agent.
- [Decisions](docs/DECISIONS.md): what is settled and what is open.
- [Roadmap](ROADMAP.md): what comes next.

## Licence

[MIT](LICENSE).
