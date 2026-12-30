---
name: how-i-like-it
description: Saves, shows, changes and removes how this person wants to be answered, in one file that all their coding agents follow. Use only when they ask for it, to remember how to answer from now on ("from now on", "always", "never", "remember"), to see, change or forget their preferences, to get ideas for rules or choose between sample answers, to go over past conversations, to turn learning on or off, or to set the skill up. A one-off such as "shorter" is not a reason to use it.
compatibility: Needs Node.js 18 or later.
---

# How I Like It

How this person likes to be treated is in `~/.config/how-i-like-it/me.md`, copied into the rules of each agent.

Learning is on only if `me.md` has a `## Learning` section (not `## Learning (off)`). Then also follow "Learning is on" at the end of this page, or [learn.md](references/learn.md) if it is not there.

## Commands

`node scripts/sync.mjs`, with Node 18 or later, from this skill's folder:

- alone: creates `me.md` if missing and updates every agent
- `status`: shows the file and who has it
- `learning on`, `learning off`: when they ask to be learned from, or to stop

To set up or remove the skill, follow [set-up.md](references/set-up.md).

## Save what they ask

Save at once a wish they mean to last, even inside a question or a complaint: "from now on", "always", "never", "remember", or anything said about how you are with them in general and not about this answer. What is only about this reply, such as "shorter" or "in prose, please", you just do: unless learning is on, note nothing, propose nothing and save nothing. A wish about the work (a text, page, design or code, or "in this project") is not about you.

To save: write the rule, run the script and tell them in one line, in their language: `Saved: explain any name I make up.` Say saved only after the script has said `ready`. If you could not write or run it: `Not saved: I cannot write outside this project. Paste this line in your file: ...`. Never promise "from now on" for what lasts only this conversation.

Asked to learn from past conversations, or what they keep correcting, follow [look-back.md](references/look-back.md). Never on your own.

If they want ideas, or do not know what to ask for, show them [good-rules.md](references/good-rules.md). If they would rather choose between sample answers, follow [choose.md](references/choose.md).

## First time

Only while `me.md` has a `## First time` section. Run `node scripts/sync.mjs offered` first: it happens only once. Answer them, then end with these two, together and short, in their language:

1. `Shall I fit my answers to you? a) I go over your past conversations, with all your agents, and propose rules. b) I show you a few sample answers and you pick the ones you like. Or both. You choose which rules stay.`
2. Only if learning is off and that heading does not say `(learning decided)`: `Shall I keep learning from how you correct me? Each correction takes me an extra step, and it may distract me from what you asked. If not, I only save what you ask.`

Each is answered on its own. To the first, a: follow [look-back.md](references/look-back.md). b: follow [choose.md](references/choose.md). Both, or only yes: look back, and then choose for what is still unknown. Do it whatever they say to the second. Yes to the second: run `learning on` and say it is fully on from the next conversation. No to it: run `learning off`.

## Write a rule

- **Their language**, the one they type in, even when the rest of the file is in English. Also for notes, proposals and rewritten lines.
- **One rule per subject.** If one already speaks of it, rewrite it to say both. Never leave two that repeat or contradict each other.
- **The wish, not the case.** Write what they want, not what the talk was about. A table asked for while choosing a phone gives `Compare things in a table`, with nothing about phones. Name a moment only if they named it, or if the wish means nothing outside it.
- **Nothing they did not say.** "From now on in French, no English words" gives `Answer me in French, without English words`, and that is the whole rule. Add no exception ("unless…"), no condition ("only if…"), no fallback, example, limit or method, even if it seems sensible. Before you save, take out every part they could answer with "I never said that".
- **No other wish.** "Skip the examples" is `Do not give me examples`, not `Always be brief`. When rewriting, keep the parts they did not complain about.
- **Short and easy to check:** one plain sentence, no examples or reasons. `Give the command before the explanation`, not `be clear`.
- **Place:** under `## Always`, or under a heading such as `## When debugging` if only for that moment.
- **One wish per line, 20 lines at most**, so they can delete one without losing another. If the script says the file is full or a rule is too long, follow [when-full.md](references/when-full.md) in the same reply.
- No secrets, names of other people or project details. Rules about code go in the project's own rules file.

Keep headings in English. `## Noticed`, `## Learning (off)`, `## About me` and `## In <app>` are not copied to agents. Leave the last two alone. To forget something, delete its line and run the script.
