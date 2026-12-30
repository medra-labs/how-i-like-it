# How it is tested

A one-minute read. The short version: it installs cleanly, it saves what you tell it, most of it is followed, and it has not been shown yet that learning helps.

## What is tested

| Question | Against | Who judges | Result |
|---|---|---|---|
| Does it install and leave without a trace? | The same home folder, before and after | Automatic tests | Passes on Linux. Not tried on macOS or Windows |
| Does it notice a preference and keep it? | What it should have done in 12 tries | The author of the skill, reading each one | 12 of 12, with one small model (Claude Haiku 5.5) |
| Does a clear correction reach the person's file? | A bar of 9 of 10, with Claude Code's own memory on | A program | [Passes](research/6-learning.md#where-a-clear-correction-ends-up-26-december-2026) in a clean account: 20 of 20 with Sonnet and with Haiku. In an account where an organization adds its own instructions, Sonnet passes and Haiku does not (18 of 20, and 13 of 16 with two hard ones) |
| Does the file stay short after 40 corrections? | A bar written before | The author of the skill, reading it | [Passes once](research/6-learning.md#forty-corrections-to-the-same-file-27-december-2026): 12 lines, with the last wish. Some lines hold several wishes |
| Is a saved rule followed in a new conversation? | A bar of 9 of 10, seven rules | A program | [Not always](research/9-following.md#result-27-december-2026): GPT-6 Luna 27 of 28, Sonnet 23 of 28, Haiku 46 of 56. Haiku ignores "no bold" and Sonnet goes over "three sentences" |
| Do the rules fade in a long conversation? | The same questions at the start and at the end | A program | [Not in 24 turns](research/9-following.md#in-a-long-conversation), with Haiku and Sonnet |
| You correct one agent. Do the others follow? | The same questions without the correction | A program | Corrected in Claude Code, Codex breaks the rule in 1 of 6 answers, and in 4 of 6 without it. OpenCode is missing |
| Does looking back make new answers fit better? | Nothing, the starting rules, rules of somebody else | A model from another family, blind. A second one is missing | [Just short of the bar](research/8-starting-rules-and-looking-back.md#result-27-december-2026): 41% fewer wishes not met than with the starting rules, better for 8 people and worse for 2. [With 34 new people it is met](research/8-starting-rules-and-looking-back.md#result-with-the-new-people-27-december-2026), judged by the same family that answered |
| Which fixed style is better? | Nothing, a three-line rule, i-have-adhd, caveman | Two small models, blind | [Not settled](research/5-bench-pilot.md). One judge mostly picked the longer answer, so it does not show that any style is better or worse |
| Are the starting rules better? | Nothing, "be concise", i-have-adhd | A judge of the same family, which sees 40 words | [Did not pass](research/8-starting-rules-and-looking-back.md). The bar asked to start with no rules; three were kept by a product decision, and six others, not measured with people, [replaced them](design.md#where-the-six-rules-come-from) |
| Does it find what people repeat in past conversations? | Two other tools, and a list of what was planted | A small model from another family, blind. A second one is missing | [Provisional](research/7-does-it-learn.md): 46 of 48 found and 1 of 47 wrong, in invented conversations. It wrote 4 in the wrong language, so the bar is not met yet. Measured with a longer text and a script that is now in `bench/` |
| Does learning help on later requests? | The starting rules alone, rules learned from somebody else, Claude Code's own memory | Two models from other families, blind | [Not shown](research/6-learning.md). The two judges agreed too little, and it learned something for only 6 of 12 invented people. For those 6, answers to correct went from 44% to 30% |

No person has compared the answers yet. Every judge is a model.

## What went wrong on the way

- **It did not learn from reactions.** The first version saved what it was told, and ignored "I don't understand you". It never opened the skill.
- **It noticed and never asked.** The second version wrote the reaction down in 3 of 3 tries and proposed a rule in 0 of 3. It was told to wait for a pause, and nothing brought it back.
- **A good score that was not real.** The next one got 11 of 12, with a test case that matched an example inside the skill. The 12 of 12 above comes from cases the skill does not mention.
- **The script could damage a rules file.** Attacked on purpose on 30 December 2026, it broke the accents of files that were not UTF-8, erased text between two quoted markers, dropped rules written at the end of `me.md`, and lost notes when several agents wrote at once: 77 of 108 in one run, and none after the fix. Each case is now a test.
- **OpenCode did not get the rules.** The installer trusted its documentation, which says it reads Claude's file. Looking at what the model received showed that it did not. It now gets its own file.
- **The simulated person cheated.** It said "I told you already" when it had not, and answered "yes" to messages that asked nothing. Both were fixed before the real run.
- **It learned too little.** People reacted in 23 of 96 sessions, and the skill missed many of those. It kept 9 of 48 tastes.
- **Claude Code's own memory was off.** Our skill was tested without it, and people have it on. Every test of learning in the moment now has it on.
- **It wrote things nobody said.** "In Spanish, no English words" became a rule with an exception and an example. The skill now says to write only what the person said.
- **A win that was noise.** Our arm looked better for 10 of 12 people. For 5 of them its file was the same as the one it was compared with.

## What keeps it honest

- The bar for the learning test was committed before running it. The public history leaves out the older versions of these pages, where the bars were written, so that order cannot be checked here.
- The invented people and the held-out cases were written by another model. The author of the skill does not read them before the result.
- The skill is frozen while it is tested. If it changes after a result, the next test needs new people.
- Our skill is compared with rules learned from **somebody else**. If those help as much, it is not getting to know anyone.

## Does the agent follow the skill?

On 26 December 2026, five situations were played twice with each model in an empty home: a first request about form, a second one, and something said directly in Spanish that is new or overlaps with a rule in English. The starter rules were the English ones.

| Model | As expected | What failed |
|---|---|---|
| Claude Sonnet 5.5 | 10 of 10 | Nothing |
| Claude Haiku 5.5 | 5 of 10 | It did not propose a rule in 3 of 4 second requests. It wrote 2 of 4 rules in English for somebody who writes in Spanish, and one of them repeated a rule |

They are few, and the author of the skill wrote and read them. The account adds instructions in Spanish from its organization to every conversation, which may have helped with the language. The skill was adjusted with these same situations.

## Repeat it

```bash
npm test                          # no model is called
python3 bench/learning.py train   # then test, judge and report. Uses your own agent accounts
```

The details are in the [bench](../bench/README.md).

## What a judge can see

Every judge runs in a new empty folder under `/tmp`, with another home, outside git and without tools, so it cannot read this repository or its commits. Checked on 27 December 2026 by reading what is really sent:

- **Claude, in the clean account** (the judge of the test of looking back): no commits, rules, memories or organization instructions. 0 of the 51 long lines in this machine's rule files.
- **Codex** (the judge of what a saved rule adds, and of what is noticed): the same, 0 of 51. Read from its session file without reaching the model.
- **OpenCode with DeepSeek:** the instructions it sends hold none of the 51 lines. As judge of facts it also got [seven known answers](../bench/fact_controls.json) right out of seven.

The other Claude account sends its organization's instructions even from an empty folder. It judged nothing in those tests.
