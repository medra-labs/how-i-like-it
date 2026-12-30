---
name: how-i-like-it
description: Saves, shows, changes and removes how this person wants to be answered, in one file that all their coding agents follow. Use only when they ask for it, to remember how to answer from now on ("from now on", "always", "never", "remember"), to see, change or forget their preferences, to get ideas for rules or choose between sample answers, to go over past conversations, to get their rules as text for a chat app, to turn learning on or off, or to set the skill up. A one-off such as "shorter" is not a reason to use it.
compatibility: Needs Node.js 18 or later.
---

# How I Like It

The person's rules are in `~/.config/how-i-like-it/me.md`. After every change run `node scripts/sync.mjs` from this skill's folder: it copies them into all their agents.

Tell them how your answers change, not how this works: no files, agents, limits, starting rules or what a rule replaced, unless they ask or something failed.

If `me.md` has a `## Learning` section, follow [learn.md](references/learn.md) too.

## Save what they ask

Save what they want to last: "from now on", "always", "never", "remember", or how you are with them in general. If it is only about this answer ("shorter") or about the work, just do it.

Write the rule, run the script and, once it says `ready`, tell them in one line, in their language: `Saved: I explain any name I make up.` If it fails, say so and give them the line to paste.

## Write a rule

- In the language they type in.
- One wish per line, in one plain sentence: `Give the command before the explanation`.
- Only what they said. Add no exceptions, conditions or examples.
- The wish, not the case: a table asked for while choosing a phone gives `Compare things in a table`.
- If a rule already covers the subject, rewrite that one.
- Under `## Always`, or under a heading such as `## When debugging` if it is only for that moment.
- No secrets and no names of other people.
- Only what holds in every project. What they ask for one project ("in this repo, always…"), and any rule about code, goes in that project's own file, such as its `AGENTS.md` or `CLAUDE.md`, and you do not run the script.

To forget something, delete its line. Leave `## About me` and `## In <app>` alone, and keep the headings in English.

## The rest

- Learn from past conversations, only if they ask: [look-back.md](references/look-back.md)
- Choose between sample answers: [choose.md](references/choose.md)
- Ideas for rules: [good-rules.md](references/good-rules.md)
- Learn from their corrections, or stop: `node scripts/sync.mjs learning on` or `learning off`
- See who has the rules: `node scripts/sync.mjs status`
- Set up or remove: [set-up.md](references/set-up.md)
- The script says the file is full or a rule is too long: [when-full.md](references/when-full.md)

## For the chat apps

Claude's app and ChatGPT do not read these files. When they ask for their rules for an app, give one block to copy: a short list of how they want to be answered, without facts about them or anything that only makes sense in a coding agent. Tell them where it goes, and to paste it again when their rules change:

- Claude: Settings, Your Claude, "Instructions" (older versions: Settings, Account, "Instructions for Claude").
- ChatGPT: Settings, Personalization, Custom instructions (on a phone: Settings, Customize ChatGPT). At most 1,500 characters on the free plan.

## First time

When `me.md` has a `## First time` section, or they say yes to the offer in [set-up.md](references/set-up.md). Run `node scripts/sync.mjs offered`. If they have not seen the offer, answer them and end with it, in their language. If another skill, such as caveman, already changes all your answers, the offer is the one in [other-skill.md](references/other-skill.md), and you follow that page. If not:

> Shall I fit my answers to you?
> 1. I go over your past chats and tell you what you repeat.
> 2. I show you some answers and you choose.

For 1, follow [look-back.md](references/look-back.md). For 2, [choose.md](references/choose.md). For both, one at a time: 1, wait for their answer, and then 2, without asking again what they already told you.

Once their rules are saved, show the [before and after](references/before-after.md). In that same message, unless the heading said `(learning decided)`, ask last: `Shall I keep learning from how you correct me? Each correction takes me an extra step, and it may distract me from what you asked.` Then run `learning on` or `learning off`.
