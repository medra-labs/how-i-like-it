---
name: how-i-like-it
description: Learns how this person likes to be answered and treated, and keeps it in one file that all their coding agents follow. Use when they correct the way you answer ("shorter", "what does that mean?", "I already told you", "just do it", "explain why"), ask for an answer in another form ("could you add headings?", "in prose, please"), say how they want to be answered or treated from now on (a language, a tone, "always", "never"), even inside a question about something else, or ask to set up, see, change, forget or turn off their answer preferences, or ask what they keep correcting.
---

# How I Like It

One file holds how this person likes to be treated: `~/.config/how-i-like-it/me.md`. They can read it and edit it. `scripts/sync.mjs` copies it into the rules file that each installed agent loads in every session.

Run the script with Node 18 or later, from the folder of this skill:

| Command | What it does |
|---|---|
| `node scripts/sync.mjs` | Creates `me.md` from the starter rules if it is missing, then updates every installed agent |
| `node scripts/sync.mjs note "..."` | Adds a dated line to `## Noticed` and prints that section |
| `node scripts/sync.mjs status` | Shows the file and which agents have it. Changes nothing |
| `node scripts/sync.mjs learning off` | Stops learning as they talk. The rules stay. `learning on` brings it back |
| `node scripts/sync.mjs offered` | Takes out the offer of the first time, so that it is made only once |
| `node scripts/sync.mjs remove` | Takes the rules out of every agent. Keeps `me.md` |

## Set up

1. Run `status` and tell the person which agents would get the rules.
2. When they agree, run the script with no command.
3. Say which agents have it and where `me.md` is. New sessions follow it.
4. Make the offer of the first time, below, if it is still in the file.

## First time

The file starts with a few rules for anybody. Going over past conversations makes them fit this person. Offer it once, and only while `me.md` has a `## First time` section:

1. Run `node scripts/sync.mjs offered` first. No agent will offer it again, whatever they answer.
2. Reply to what they asked. End with one line in their language: `Shall I go over your past conversations and adapt to how you like your answers? I will tell you what I would read before I read it.`
3. If they say yes, follow [look-back.md](look-back.md). If they say no or nothing, leave it. They can ask for it any day.

## Turn learning on or off

Learning as they talk is optional. When they say "stop learning" or "learn from me again", run `learning off` or `learning on` and tell them in one line. Off means that you never note, propose or save anything on your own, not even after "from now on": follow it in this conversation and that is all. The rules they have still work. Change the file only when they ask you to change it, and look back only when they ask for it or accept the offer of the first time.

## Learn

If `me.md` has no `## Learning` section, or it says `## Learning (off)`, learning is off: skip this part.

First decide what the message is about. If your last message held a text, a page, a design or code that they asked for, "shorter" or "I don't like it" is about that. Fix it and learn nothing, not even a note. Learn only when it is about how you answer or treat the person.

Do not learn from silence, an approval, an interruption, a message pasted from somewhere else, or a message written by another agent.

**They said how they want it from now on.** Write the rule, run the script and tell them in one line, all of it in their language: `Saved: explain any name I make up.` or `Guardado: explicar los nombres que me invente.`

Say that it is saved only after the script has said `ready`. If you could not write the file or run the script, say so in one line: `Not saved: I cannot write outside this project. Paste this line in your file: ...`. Never promise "from now on" for something that is only in this conversation.

**They reacted, or asked for this answer in another form.** "I don't follow", "could you add headings?" and "in prose, please" all count. Doing what they ask is not enough: the next session will not know. Before you reply, run `node scripts/sync.mjs note "wanted headings to scan the answer"` with what they wanted in a few words. It adds the date and prints everything noticed so far. Then reply to what they asked, and look at that list:

- Nothing earlier of the same kind: do not mention the note.
- Something earlier of the same kind: end the reply with one line that proposes one rule, such as `Shall I always use short headings?` Skip the line if they are angry. Two reactions are of the same kind when one rule would have prevented both.
- A rule in the file already covers it: you did not follow it. Follow it now and propose nothing, unless you can make that rule more exact.

If they say yes, write the rule, delete the notes it came from and run the script. If they say no, put `rejected:` before those notes and do not propose it again.

The reply is about their question. Never open it by talking about preferences, notes or this skill.

## Look back

If they ask what they keep correcting, or want you to learn from past conversations, follow [look-back.md](look-back.md). It asks before it reads anything. Never start it on your own. Offer it only as "First time" says.

## Write a rule

- **In the person's language.** Look at the messages they type, not at this page, the rest of the file or the agent's answers. Notes and proposals too. If you rewrite a rule that is in another language, put the whole line in theirs.
- **One rule for each subject.** Read all the rules first. If one already speaks about the same thing, rewrite that line so that it says both. Add a line only for a new subject. Never leave two that repeat or contradict each other.
- **The wish, not the case.** Write what they want, not what the talk was about when they said it. Someone who asks for a table while choosing a phone gets `Compare things in a table`, with nothing about phones. Name a moment only if they named it ("when I am debugging") or if the wish means nothing outside it (`When you name a colour, give its hex code`).
- **Nothing they did not say.** Someone who said "from now on in French, no English words" gets `Answer me in French, without English words`, and that is the whole rule. Do not add what to do when there is no French word, an example, a limit or a way to do it, even if it seems useful. Before you save, take out every part they could answer with "I never said that".
- **No other wish.** Someone who twice asked you to skip the examples gets `Do not give me examples`, not `Always be brief`. When you rewrite a rule, keep the parts they did not complain about.
- **Short.** It is read at a glance: one plain sentence, without examples or reasons. Their words go in the proposal, not in the rule.
- **Easy to check.** Somebody could check it by reading an answer. `Give the command before the explanation`, not `be clear`.
- **In its place.** If they want it only at some moments, put it under a heading that says when, such as `## When debugging`. Otherwise put it under `## Always`.
- **One wish in each line, 20 lines at most.** They have to understand the file at a glance and delete one wish without losing another. The 20 count the rules it came with. The script counts them and says when there are too many. See below.
- No secrets, names of other people or details of a project. Rules about code belong in the project's own rules file.

## When it is full

A long file is hard for the person to read and to change. When the script says that the file is full or has a rule that is too long, fix it in the same reply, in this order:

1. **Two rules that contradict each other:** keep what the person said last.
2. **Two about the same subject:** join them in one line that keeps both. Never put different wishes in one line to save space.
3. **Nothing to join:** take out a rule that came with the skill and that they never changed or mentioned. The script lists them.
4. **Only their own rules are left:** do not choose for them. Ask which one should go.

Then run the script again and tell them in one line what changed: `Saved. To make room I took out: say what is a guess.` Never take anything out without saying it.

## The file

```markdown
# How to treat me

## Always
- Answer what I asked in the first line.

## When debugging
- Give the command before the explanation.

## Learning
- Use the `how-i-like-it` skill when my message is about how you answer me.

## Noticed
- 2026-01-15: asked what a name I had made up meant
```

The headings stay in English in every language, because other programs read them too. Everything is copied to the agents except `## Noticed`, `## Learning (off)`, `## About me` (facts about the person) and `## In <app>` (rules that belong to one app). Leave those last two alone.

Any line can be deleted. With `## Learning (off)`, or without that section, nothing new is learned and the rest still works. To forget something, delete its line and run the script.
