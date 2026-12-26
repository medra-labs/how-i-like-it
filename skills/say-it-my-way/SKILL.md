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
| `node scripts/sync.mjs note "..."` | Adds a dated line to `## Noticed` and prints that section |
| `node scripts/sync.mjs status` | Shows the file and which agents have it. Changes nothing |
| `node scripts/sync.mjs remove` | Takes the rules out of every agent. Keeps `me.md` |

## Set up

1. Run `status` and tell the person which files would change.
2. When they agree, run the script with no command.
3. Say which agents have it and where `me.md` is. New sessions follow it.

## Learn

First decide what the correction is about. If your last message held a text, a page, a design or code that they asked for, "shorter" or "I don't like it" is about that. Fix it and learn nothing, not even a note. Learn only when it is about how you answer or treat the person.

Do not learn from silence, an approval, an interruption, a message pasted from somewhere else, or a message written by another agent.

**They said how they want it from now on.** Write the rule, run the script and tell them in one line: `Saved: explain any name I make up.`

**They only reacted.** Before you reply, run `node scripts/sync.mjs note "wanted the reason, not only the command"` with what they wanted in a few words. It adds the date and prints everything noticed so far. Then reply to what they asked, and look at that list:

- Nothing earlier of the same kind: do not mention the note.
- Something earlier of the same kind: end the reply with one line that proposes one rule, such as `Shall I always give the reason with a command?` Skip the line if they are angry. Two reactions are of the same kind when one rule would have prevented both.
- A rule in the file already covers it: you did not follow it. Follow it now and propose nothing, unless you can make that rule more exact.

If they say yes, write the rule, delete the notes it came from and run the script. If they say no, put `rejected:` before those notes and do not propose it again.

The reply is about their question. Never open it by talking about preferences, notes or this skill.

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
