# The product

A skill that makes your AI answer the way you like. It comes with a few good rules. What is best for one person is not best for another, so it can go through your past conversations and propose your own, and you choose. It can keep learning from your corrections, or not. [How it works](design.md) and [how it is tested](tests.md) are on their own pages.

## The goal

Each person has one way of being treated, their own, and it follows them to any agent and some day to any app. This is where we want to get. It is not something the project does or has shown today.

## The problem

Coding agents answer everybody in the same way. People already install fixed styles to change that (stars read on 26 December 2026):

| Project | Stars | What it fixes |
|---|---|---|
| [caveman](https://github.com/JuliusBrussee/caveman) | 128.9k | Short answers |
| [i-have-adhd](https://github.com/ayghri/i-have-adhd) | 67.9k | The answer comes first, one next step |
| [unslop](https://github.com/heydamir/unslop) | 34.0k | Interfaces that look made by AI |
| [visual-explainer](https://github.com/nicobailon/visual-explainer) | 11.9k | Explains with pages instead of text |

Stars measure attention, not use.

## What already exists

| Project | Stars | How close |
|---|---|---|
| [claude-reflect](https://github.com/BayramAnnakov/claude-reflect) | 2.1k | Very close. Captures corrections, praise and preferences, shows each rule with Save, Edit and Skip, and writes it to CLAUDE.md |
| [claude-smart](https://github.com/ReflexioAI/claude-smart) | 806 | Closest on learning. Learns by itself from whole sessions, implicit signals included. Preferences stay inside one project |
| [claude-reflect-system](https://github.com/haddock-development/claude-reflect-system) | 388 | Learns from corrections |

The agents themselves are also moving here (read on 26 December 2026):

- [Claude Code](https://code.claude.com/docs/en/memory) has auto memory on by default. It saves corrections and working preferences, separately for each repository.
- [Codex](https://learn.chatgpt.com/docs/customization/memories) has memories built from earlier chats, off by default.
- [Gemini CLI](https://geminicli.com/docs/cli/auto-memory/) has an experimental auto memory, off by default. It can propose changes to the person's global file for approval.

What is left is one readable file that follows the person across projects and across agents.

The skills above learn any rule, mostly about the code ("use pnpm"). The fixed styles only change the form and learn nothing. That gap is narrow, and claude-reflect or the agents themselves could cover it.

## Main doubt

A good fixed style may be enough. If learning adds nothing over a style like i-have-adhd, we find out why and try another way of learning. Until one works, what we can offer is a style that each person edits, and we do not say that it learns.
