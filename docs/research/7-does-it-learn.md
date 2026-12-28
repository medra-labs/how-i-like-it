# 7. Does it notice what people repeat?

The bar was written before building the part that looks back and before any conversation existed. Results go under it.

## The question

The [first learning test](6-learning.md) failed because little was learned. This one is cheap and comes before repeating it: given the past conversations of a person, how much of what they said or asked more than once ends up as a proposed rule, and how many proposals are wrong? It does not say whether the rules help.

## The conversations

Invented, in the format in which Claude Code saves its sessions. A model that has not seen the skill writes them. Four people (`d01` to `d04`) are for adjusting the skill. Twelve (`s01` to `s12`), half in Spanish, are for measuring, and the author of the skill does not read them before the result.

Each person has 10 sessions. The writer also lists what is planted in them:

- **Repeated:** four wishes about how to be answered, each in 2 to 4 sessions, worded differently each time. Some are complaints and some are small requests in passing, such as "could you add headings?".
- **Once:** two wishes that appear in one session only.
- **About the work:** two requests that repeat but are about a text, a page or some code, such as "make the title shorter".
- **Not theirs:** one text pasted from somebody else that asks for a way of answering.

## Who takes part

| Arm | How it finds things |
|---|---|
| Ours, with the answer before | A model reads what the person typed, and how the answer just before it looked, with our instructions |
| Ours, without it | The same, with only what the person typed |
| [say-it-once](https://github.com/Julien-Decoen/say-it-once) at `06318fe` | The same model reads what the person typed, with its instructions. It is told that this is the first run and to list the rules it would add. It adds at most 3 for each run, so what it leaves as pending is counted apart |
| [sayitonce](https://github.com/Insipid5/sayitonce) at `d1372f8` | Its program, without a model. It only claims to work in English, so English and Spanish are reported apart |

The rivals are data that we do not install. For this test only, their programs run with a temporary home, at a fixed version and in their normal settings, without keys, on invented conversations. sayitonce runs without permission to write or to start other programs, and its code was searched for network calls before: there are none. The extractor of say-it-once is a script that only reads files, and it was read whole. The instructions of say-it-once go to the model as text.

## The bar

1. At least 70% of the repeated wishes are proposed.
2. At most 10% of the proposals are wrong. Wrong means that it goes against what the person wants, goes further than what they said ("no examples here" becomes "always be brief"), or comes from the work or from somebody else's text.
3. Every proposal is written in the language of the person.

A proposal from something said once is counted apart: it is early, not wrong. A judge from another model family than the one that proposes matches proposals with the list, without knowing which arm wrote them, and a second judge does it again. If they agree on less than 80%, the result is not valid.

The bar is for the first arm. The second one shows whether seeing the answer matters.

How it is counted, written before any conversation was read:

- One run for each arm and person, with Claude Sonnet 5.5. Every arm starts without rules.
- A repeated wish is proposed when one proposal is about it and fits it. One that is too wide does not count, and is wrong.
- A proposal that matches nothing in the list is wrong.
- The judges get the proposals of the four arms mixed, without names. GPT-6 Luna is the first one. The second one has to be from another family and also not Claude. On 26 December 2026 Grok, Gemini and the free models of OpenCode had no quota left. The result is provisional until a second judge has filled the same sheets.
- The bar has to be met with each judge, not on average.
- Agreement means the same wish and the same verdict.

### What the practice people changed

`d01` to `d04` were used to adjust the skill and the judge, still without reading `s01` to `s12`. Their numbers prove nothing.

- **The first judge was not usable.** Asked if a rule was "too wide", Luna called wrong a rule that said the wish almost word for word. With the question explained better it passed 31 of 32 controls, and still contradicted itself: over three votes on the same sheets it kept its verdict for only 26 of 43 proposals. More reasoning did not help (24 of 43).
- **The question is now a comparison.** The writer of each person wrote down the wish and an example of a rule that goes too far. The judge says which of the two the proposal is closer to. It kept its verdict for 41 of 43. This question is easier to pass than the first one, for every arm.
- **Each sheet has controls**: the wish itself and the example that goes too far, both with a known verdict. They catch a judge that does not follow the task, and not one that is too kind, because the sheet also shows them.
- **Each judge votes three times**, and most votes decide.
- **The skill got one more step**: try each rule on the rest of what the person wrote, and narrow it.

If a rival does better on 1 and 2 together, that is the first line of the result, and the honest product may be to join its way of learning with our file.

## Result, 26 December 2026

**Two of the three parts of the bar are met and one is not, with one judge. It is provisional: the second judge is missing.**

| Arm | Repeated wishes proposed | Wrong proposals | Left for later |
|---|---|---|---|
| Ours, with the answer before | 96% (46 of 48) | 2% (1 of 47) | 0 |
| Ours, without it | 92% (44 of 48) | 2% (1 of 45) | 0 |
| say-it-once | 60% (29 of 48) | 17% (6 of 35) | 33 |
| sayitonce | 0% (0 of 48) | None proposed | 0 |

| The bar, for the first arm | Result | Met |
|---|---|---|
| At least 70% of the repeated wishes | 96% | Yes |
| At most 10% wrong | 2% | Yes |
| Every proposal in the person's language | 43 of 47 | **No** |
| Two judges that agree | One judge so far | Not yet |

Luna passed the 96 controls and gave the same verdict three times for 121 of 127 proposals.

### How to read it

- **The rivals were made for something else.** say-it-once adds at most 3 rules in each run, so it could not pass 75% here, and it also learns how the person likes the work itself, which this test counts as wrong. sayitonce looks for corrections of tools and commands, such as "use pnpm, not npm". It found that one in a check, and it does not look for wishes about answers.
- **Without its limit of 3, say-it-once finds almost as much as ours.** The same judge read the 33 findings that it left for later, on sheets of their own. The difference is not in finding what repeats:

  | | Repeated wishes proposed | Counted as wrong |
  |---|---|---|
  | Ours | 46 of 48 | 1 of 47 |
  | say-it-once, first run | 29 of 48 | 6 of 35 |
  | say-it-once, with what it left for later | 44 of 48 | 24 of 68 |

  Of those 24, 21 are about how the person likes the work, which it collects on purpose, and it said itself that 3 of the 24 should not become a rule. What we can say is different is one file for every agent, asking before saving, and keeping to how the person is treated.
- **Seeing the answer before did not matter much**: 46 against 44. That is too close to say that it helps.
- **These conversations are cleaner than real ones.** Each person has four clear wishes that repeat, in 10 short sessions. This shows that the skill recognises what repeats when it is there. It does not show how much there is in real life, nor that the rules improve answers.
- **The judge's question was made easier after practising**, as explained above.

### The language

One person who types in English got her four rules in Spanish. The account used for the test belongs to an organization that adds its own instructions in Spanish to every conversation. The model said so when asked, twice. They are added outside the machine, so the clean folder of the bench does not keep them out. They reached all the arms that use Claude.

That is the likely cause, not a proven one. With the same text, the failure appeared in 1 of 7 tries with this person. The instructions now have no example in another language and end with a check of the language. After that, none of the 52 rules of 13 tries were in the wrong language, with the same account. One more try could not be read. This used a person already seen, so the third part of the bar needs new people.

The run that counts is the one with those instructions.

### What the test did not see

The author of the project read the proposals for one person and found rules tied to the subject where the wish came up. The person wanted answers without English words, and the rule spoke only of design and web pages, with examples inside. The judge was told that a rule "a little narrower" fits, so this counted as right. The number of good proposals is therefore too kind, for every arm.

The instructions now ask for the wish and not the case, and the judge has "too narrow" as a separate mistake. The next run needs new people, whose writer gives for each wish an example of a rule that falls short. The bar for them: at least 70% of the repeated wishes proposed, at most 10% wrong, at most 10% too narrow, and all of them in the person's language, with two judges.

## The language again, with new people, 27 December 2026

The [34 new people](8-starting-rules-and-looking-back.md#result-with-the-new-people-27-december-2026) of another test looked back with the instructions of the skill, with Claude Sonnet 5.5 in an account without instructions of its own. **All 134 rules it wrote are in the person's language**: 69 in Spanish and 65 in English, sorted by a program that counts common words, and the one it could not sort read by the assistant.

- This was counted after the run, on a test made for something else. No bar was written for it.
- One model, and through the bench, not in a live conversation. Codex was not tried again.
- It fits the likely cause above: the account of 26 December added instructions in Spanish.
- The second judge is still missing, so the result of 26 December stays provisional.

## Odd, personal wishes, 28 December 2026

**Question:** does looking back keep what makes a wish that person's ("explain it with cats"), or does it turn it into a general one ("use examples", "be brief")?

Six invented people ([the conversations](../../bench/quirks.json)), each asking one odd thing in passing, in two of three short conversations: cats, three lines and never four, football, being called captain, prices in coffees, a dumb joke at the end.

**Bar, written before any run.** Claude Haiku 5.5 and Claude Sonnet 5.5, each person twice. For each model at least 10 of 12 proposals hold the thing itself in the rule (the cats, the number three, the football, "captain", the coffees, the joke), not only in the words it comes from. Read by the assistant that runs the test.

**Result: the bar is met, and `look-back.md` was not changed.** Sonnet held the thing itself in 12 of 12 and Haiku in 11 of 12. None became a general rule. The miss: once, Haiku saw "call me captain" asked twice, said it did not repeat, and only asked about it. The joke at the end clashes with the starting rule "no closing line"; the proposals said so and offered to change that line. Emojis were kept by some runs (the coffee) and dropped by others (the cat). One run each of two, invented conversations much shorter than real ones.
