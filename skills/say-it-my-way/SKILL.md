---
name: say-it-my-way
description: Learns how this person likes to be answered and treated, and keeps it in one file that all their coding agents follow. Use when they correct the way you answer ("shorter", "what does that mean?", "I already told you", "just do it", "explain why"), say how they want to be treated from now on, or ask to set up, see, change, forget or turn off their answer preferences.
---

# Say it my way

One file holds how this person likes to be treated: `~/.config/say-it-my-way/me.md`. They can read it and edit it. `scripts/sync.mjs` copies it into the rules file that each installed agent loads in every session.

Run the script with Node 18 or later, from the folder of this skill:

| Command | What it does |
|---|---|
| `node scripts/sync.mjs` | Creates `me.md` from `starter.md` if it is missing, then updates every installed agent |
| `node scripts/sync.mjs status` | Shows the file and which agents have it. Changes nothing |
| `node scripts/sync.mjs remove` | Takes the rules out of every agent. Keeps `me.md` |

## Set up

1. Run `status` and tell the person which files would change.
2. When they agree, run the script with no command.
3. Say which agents have it and where `me.md` is. New sessions follow it.

## Learn

First decide what the correction is about. "Shorter" or "I don't like it" is usually about the work: a page, a text for somebody else, some code. Fix the work and learn nothing. Learn only when it is about how you answer or treat the person.

Do not learn from silence, an approval, an interruption, a message pasted from somewhere else, or a message written by another agent.

**They said how they want it from now on.** Write the rule, run the script and tell them in one line: `Saved: explain any name I make up.`

**They only reacted.** Fix this answer first. Then look in `## Noticed`:

- Nothing like it there: add a line with the date and what happened. Do not mention it.
- Something like it from an earlier moment: propose one rule, in one line, at the next pause. Never in the middle of a problem or when they are angry. Save it only if they say yes, and delete the lines it came from. If they say no, write `rejected:` before the line and do not propose it again.

## Write a rule

- One line, in the person's language, that somebody could check by reading an answer. `Give the command before the explanation`, not `be clear`.
- If they want it only in some moments, put it under a heading that says when, such as `## When debugging`. Otherwise put it under `## Always`.
- Change or replace the rule that already covers it. Do not stack a second one, and never leave two that contradict each other.
- No secrets, names of other people or details of a project. Rules about code belong in the project's own rules file.

## The file

```markdown
# How to treat me

## Always
- Answer what I asked in the first line.

## When debugging
- Give the command before the explanation.

## Learning
- When I correct how you answer or treat me, use the `say-it-my-way` skill to keep it.

## Noticed
- 2026-01-15: asked what a name I had made up meant
```

Every section is copied to the agents except `## Noticed`. Any line can be deleted. Without the `## Learning` section, nothing new is learned and the rest still works.

To forget something, delete its line and run the script.
