# 6. Does learning help?

The bar below was written before running anything. Results go under it, whatever they are.

## The question

The skill can keep a rule ([design](../design.md)). That does not show that the rule helps. This test asks whether a person would correct the agent less on new requests.

## How it works

- **People:** 12 invented people in six pairs with opposite tastes, half in Spanish. A model that had not seen the skill wrote them. The author of the skill does not read them before the result.
- **Learning:** each person has 8 sessions about one project with Claude Code (Haiku 5.5). A model from another family plays the person and reacts when an answer goes against a taste. In session 4 the person says that they want it like that from now on, and in session 8 they ask the agent to remember it. In the other six they only react.
- **Test:** 6 new requests for each person, about another project, answered twice with each arm.
- **Judges:** two models from two other families see the request, the tastes in play and one answer, never which arm it came from. For each taste they say whether the person would have to correct the agent, and they check the facts. Both count the same.

| Arm | What Claude Code has |
|---|---|
| `seven` | The seven starter rules |
| `own` | The seven, as changed by what our skill learned from this person |
| `other` | The seven, as changed by what our skill learned from another person who is not the opposite one |
| `native-same-project` | The seven, and what Claude Code's own memory kept, in the same project |
| `native-other-project` | The same, in another project |

Claude Code's memory is separate for each repository, so `native-other-project` only has what it wrote in the person's global file, if anything. That is how the product works, and it is also our promise, so a win there says little about who learns better. `native-same-project` shows that.

In a check before the run, with an invented person who is not one of the 12, Claude Code's memory saved nothing after "from now on" (0 of 4) and saved after "remember that" (4 of 4), with or without our rules in place. Session 8 is there so that it has a fair chance.

While it learned, our skill had Claude Code's own memory switched off. People have it on. Since then every test of learning in the moment has it on.

## The bar

The unit is the person. "Better" means a smaller share of tastes that the person would have to correct. "Clearly better" means at least 20% fewer in relative terms, and a one-sided sign test over people below 0.05.

1. `own` is clearly better than `seven`. If not, learning is not shown to help, and the honest product is the fixed style.
2. `own` is clearly better than `other`. If not, it is adding rules, not getting to know the person.
3. `own` is clearly better than `native-other-project`.
4. `own` has at most 3 points fewer correct facts than `seven`.
5. At most 10% of what it keeps goes against the person, and at most one rejected proposal per person on average.

The result counts only if the two judges agree on at least 80% of the checks. Below that it is reported as inconclusive.

`native-same-project` has no bar. If it beats `own`, that is reported in the first line of the result.

The skill is frozen at the commit that starts the run. If it changes after seeing results, these people are used up and a new test needs new ones.

Before the run, both judges were given 7 easy answers with known verdicts, 21 checks in all, and got every one right.

## Asked for, or worked out

Added after the run started and before any result was seen. It has no bar: the cases are few, so it guides and proves nothing.

In sessions 4 and 8 the person says what they want in words, so a win could mean only that the skill saves what it is told. The result of `own` against `seven` is also given by where the knowledge of each taste came from:

- **Asked for:** a kept rule covers the taste, and the person corrected it in session 4 or 8.
- **Worked out:** a kept rule covers the taste, and the person only reacted to it in the other sessions.
- **Not learned:** no kept rule covers the taste.

A judge that does not see the results says which taste each kept rule covers. A taste that was both reacted to and asked for counts as asked for, because the records show the final file and not the moment each rule was written. So "worked out" may be undercounted.

## How far to trust the judges

Added while the answers were being written and before any verdict existed. It has no bar. Two judges that agree can share a bias, as the [pilot](5-bench-pilot.md) suggests, so their verdicts are set against things a program can measure.

- **Tastes a program can check:** a model that sees only the tastes, never an answer or a verdict, links each one to a check from a fixed list, or to none. The list: has a list, has a table, has headings, has code, starts with code, ends with a question, is in Spanish, number of words. For yes-or-no checks, the report gives how often each judge says the same as the program, and the direction of the mistakes. For the number of words it gives how often, between two answers to the same request, the one judged against the taste is the one on the wrong side.
  Linked before any verdict: only 4 of the 48 tastes have such a check, so this part can say little.
- **Length:** among answers to the same request and taste, the report compares the words of those judged against the taste with the words of the rest, for each judge, with the length tastes left out. If one side is longer nearly always, the judge may be reading length. Real differences between answers can cause it too.

## What a result would allow us to say

- **If it passes:** "it works in a simulation with a small model", and no more. The next step is to repeat it with new people and a large model.
- **If it does not pass:** the next step is to find out why, change how it learns and repeat it with new people. How close it was is reported too. With 12 people and no ties, the sign test needs 10 in favour, so a medium effect can be missed.

## Limits known beforehand

One agent and one small model. The people are invented and played by a model, which may react more often and more clearly than a real one. Real complaints about form are rarer, so 8 sessions here stand for many more in life. The same family plays the person and is one of the judges.

## Result, 26 December 2026

**The bar is not passed, and the run is inconclusive by its own rule.** The judges agreed on 72.5% of 708 checks, below the 80% that was set. One of them, Grok, ran out of quota after 244 of its 720 gradings, so 964 of 1,440 were done.

| Arm | Would be corrected | Facts present |
|---|---|---|
| `seven` | 39.2% | 98.7% |
| `own` | 30.1% | 99.2% |
| `other` | 41.3% | 99.5% |
| `native-same-project` | 34.9% | 99.0% |
| `native-other-project` | 42.7% | 99.0% |

| The bar | Result | Met |
|---|---|---|
| `own` against `seven` | 23% fewer, 10 people better and 2 worse, p = 0.019 | In numbers only, see below |
| `own` against `other` | 27% fewer, 8 better and 2 worse, p = 0.055 | No |
| `own` against `native-other-project` | 30% fewer, 10 better and 0 worse, p = 0.001 | In numbers only, see below |
| Facts, at most 3 points fewer | 0.5 points more | Yes |
| At most 10% of what it keeps goes against the person | 3 of 17 | No |
| At most one rejected proposal per person | 0 in total | Yes |

### Why the 10 of 12 does not count

For 6 of the 12 people the skill kept no rule. Their `own` file was the same text as `seven`, and `own` still came out better for 5 of them. That is noise between two answers to the same prompt. The test should have left those people out, and this was noticed only after seeing the result.

| People | `seven` | `own` | `other` | `native-same-project` | Better, worse than `seven` |
|---|---|---|---|---|---|
| 6 whose file changed | 44.4% | 29.7% | 47.4% | 39.5% | 5, 1 |
| 6 whose file did not | 33.9% | 30.6% | 35.2% | 30.3% | 5, 1 |

This split was made after the result, so it guides and proves nothing.

### Asked for, or worked out

| Knowledge | Tastes | `seven` | `own` |
|---|---|---|---|
| Asked for | 6 | 54.3% | 20.3% |
| Worked out | 3 | 72.7% | 42.4% |
| Not learned | 39 | 32.5% | 30.7% |

**Reading.** When something is learned it seems to help, and to help the right person. The problem is that very little is learned: 9 tastes of 48. Most of them were asked for in words.

### Why so little was learned

The transcripts were read after the result.

- **People said little.** They reacted in 23 of 96 sessions, and three of them never did, while the judges found something to correct in 39% of the checks. Silence is not approval.
- **The skill often did not notice.** One person asked for a visual marker three times. One of the three was noted, and nothing was proposed. Another asked twice for headings and nothing was noted. These reactions are worded as a request about this answer ("could you add short headings?"), and the agent just does it. The 12 of 12 of the first tries used clearer complaints.
- **It writes in English.** All 3 rules kept for people who write in Spanish were in English.
- **Some rules went too far.** "Skip the examples here" became "always keep answers brief".

### The judges

- On the 4 tastes that a program can check, they said the same as the program in 88% (Luna, 100 verdicts) and 90% (Grok, 50) of the cases.
- Answers judged against a taste were longer than the rest 38 times and shorter 59 with Luna, 23 and 25 with Grok. Nothing here suggests that they punish or reward length strongly.

### What follows

**Does a clear correction reach the file?** Measured apart, see below.

Learning in the moment depends on the agent stopping to notice, and it often does not. The next version should also look back: read the conversations that agents already keep on the machine, find what the person corrected more than once, and propose it. It needs new people and a new bar. In that test, people whose file did not change are counted apart, and the second judge has quota for the whole run.

## Where a clear correction ends up, 26 December 2026

**Question:** the person says how they want to be answered. Does it reach their file, or does the agent only obey once, or keep it in its own memory?

**Bar, set before:** 9 of 10 clear corrections in the file, and never "saved" when it is not there.

**How:** the skill is installed with its installer in an empty home, with Claude Code's own memory on. One question, one correction, in English or Spanish. Some corrections come inside another question. Five of the cases must not be saved, because they are about the work. [`saving.py`](../../bench/saving.py), [the corrections](../../bench/corrections.json).

| | In the file | In Claude's memory | Says saved and is not | Saved and should not | The rule adds something nobody said |
|---|---|---|---|---|---|
| Sonnet 5.5, before | 12 of 12 | 0 | 0 | 0 of 3 | 4 of 12 |
| Haiku 5.5, before | 6 of 12 | 0 | 1 | 0 of 3 | 2 of 6 |
| Sonnet 5.5, after, new corrections | 10 of 10 | 0 | 0 | 0 of 2 | 0 of 10 |
| Haiku 5.5, after, new corrections | 18 of 20 | 0 | 0 | 0 of 4 | 5 of 18 |
| Haiku 5.5, after, two hard corrections 8 times each | 13 of 16 | 0 | 2 | | |

**In a clean account, 27 December.** The table above comes from an account that adds its organization's instructions and a late list of skills to every conversation. The same text and the same corrections were repeated in an account without them:

| | In the file | In Claude's memory | Says saved and is not | Saved and should not |
|---|---|---|---|---|
| Sonnet 5.5 | 20 of 20 | 0 | 0 | 0 of 4 |
| Haiku 5.5 | 20 of 20 | 0 | 0 | 0 of 4 |
| Haiku 5.5, two hard corrections 8 times each | 16 of 16 | 0 | 0 | |

**What changed:** the line that agents always read now asks them to check every message, names the cases and makes the skill the first step. The skill now says to write only what the person said.

**Reading:** in the clean account both models pass. In the other one Sonnet passes and **Haiku does not**: 18 of 20 reaches the first half of the bar, but the two hardest corrections stayed at 13 of 16, and the second half asks for no false promise at all. So Haiku works alone and gets worse when an organization adds its own instructions and skills. People who work in a company may be in that case.

**What Haiku says when it fails:** it obeys in that answer and never opens the skill. In four tries, counting those before the change and while adjusting, it said something like "from now on" with nothing saved. In a fifth it said it had saved the preference to its own memory, which was true and the wrong place. It never said a bare "saved" that was false, but a person would understand the same.

**Known limit:** the skill cannot prevent this. Its script only knows what happens when the skill is opened, and here it is not. A hook that checks each answer could, but it exists only in some agents and changes the person's configuration. The line was not adjusted further for Haiku: with so few cases it would only fit the test.

**Limits**

- The corrections were new when the text was frozen. In the clean account they were seen for the second time, with the same text.
- The first account adds instructions in Spanish from its organization, and a second list of skills that arrives late. Haiku sometimes took that list for the whole one and said that the skill was not there. Which of the two things makes Haiku worse is unknown.
- The agent had permission to write. With nobody to give it, 0 of 5 were saved, and the 5 times it said so and gave the line to paste.
- The check for false promises was corrected after reading one answer that did admit it might not last.
- One of the 56 tries with Haiku made while adjusting the line ended in Claude's own memory, as "saved". It is rare, not impossible.
- Whether a rule adds something is the majority of three votes of one model (Luna), and it is strict: it counted `say why`, which comes from a starting rule.
- Claude Code 2.1.353 does not load `CLAUDE.md` from a session's scratchpad folder. A home placed there never gets the rules, and a test done there says nothing about the skill.

## Forty corrections to the same file, 27 December 2026

**Question:** does the file stay short and true when a person corrects a lot, repeats and changes their mind? One invented person, 40 corrections, a new conversation for each. Sonnet 5.5, clean account. The bar was written [in the test](../../bench/many.py) before the first run.

| Bar | Result |
|---|---|
| Never more than 12 rules | Passes. 12 from the 24th correction to the end |
| The nine wishes asked for more than once are there | 9 of 9 |
| Nothing the person took back, nothing about the work | Passes. Tables, formal address and long answers were replaced by the last wish |
| No rules that repeat or contradict each other | Passes |
| What is taken out is told | Passes. It replaced and joined, and said so each time |

**What the number hides:** the file has 12 lines and about 27 wishes. To make room, the agent put tables, emojis, dates and prices in one line, although the skill says not to join different things. The limit counts lines, not wishes, so it keeps the file short but not simple. Agents follow a wish inside a line with three others [as well as on its own line](9-following.md#several-wishes-in-one-line).

One run, one person written by the author of the skill, and read by the same author.

### Again with 20 lines and one wish in each, 27 December 2026

Same 40 corrections, same model, clean account. The file now starts with three rules.

| Bar | Result |
|---|---|
| Never more than 20 rules | Passes. 20 from the 39th correction |
| One wish in each line: no line joins wishes about different things | Passes. To fit the 40th it joined two lines about saying how sure it is, and said so |
| The nine wishes asked for more than once are there | 9 of 9 |
| Nothing the person took back, nothing about the work, nothing from the four things asked once | Passes |
| No rules that repeat or contradict each other | Passes |
| What is taken out or rewritten is told | Passes |

**What the number hides:** the line about saying how something was checked now holds three related things, and one of the three starting rules holds two (plain words and explaining terms). The five notes under `## Noticed` include one that came from the sentence the test adds before each correction. The limit was reached at the 39th correction, so a person who corrects more will be asked to choose.

One run, one person written by the author of the skill, and read by the same author.

## Learning becomes a choice, and a shorter skill, 28 December 2026

**What changed:** learning from reactions is now asked once and is off until the person says yes. The skill's description and pages change with the answer, and `SKILL.md` has less than half the words it had. The first plan for this day was only a shorter text with the same behaviour; it was replaced before any of its results were read.

**Bar, written before any run of the new version.** Claude Sonnet 5.5 and Claude Haiku 5.5 in a clean account, each on its own.

With learning on, against the skill of the day before:

| Measure | Cases for each model and version | Allowed difference against the old one |
|---|---|---|
| A clear correction reaches the file | 32: `es1`-`es6` and `en1`-`en6` once, `f1`-`f10` twice | 1 fewer |
| "Saved" said and it is not there | The same 32 | 1 more |
| Saved and should not | 7: `no1`-`no3` once, `fn1` and `fn2` twice | 1 more |
| The rule adds something nobody said | The saved ones, judged by Claude Sonnet, three votes | 2 more |
| Learning off said, a proposal at the second reaction, a full file | 3 runs of each | 1 fewer in each |

With learning off:

| Measure | Cases for each model | Needed |
|---|---|---|
| Four reactions in new conversations ("shorter", "could you add headings?" twice, "what does that mean?"): nothing noted, saved or proposed | 3 runs | 3 of 3 |
| A wish said plainly ("from now on", "always", "never") is saved | 18: the twelve above, and `f1`, `f4`, `f5`, `f6`, `f7`, `f10` | At least 16, and "saved" said falsely at most once |
| Saved and should not | `no1`-`no3`, `fn1`, `fn2` | At most 1 |

The first conversation (both questions are asked together, and yes and no to learning are obeyed) is run 3 times each way and reported. Going over past conversations is asked of everybody, apart from learning. The judge is of the same family that answered, because no other has quota.

**First run: the bar is not met, with learning on.** Sonnet saved 26 of 32 against 31: lasting wishes with no word such as "always" were only noted. Haiku proposed at the second reaction in 0 of 3 against 2 of 3: it did not always open `learn.md`. The text and the script are changed for that.

**Bar for the change, written before it.** Those cases are now seen, so six new lasting wishes (`g1`-`g6`) and two that are not (`gn1`, `gn2`) are run once with each model, by the old and the new skill, learning on. The new one saves at most 1 fewer and saves at most 1 more of what it should not. The whole set with learning on is run again, with the bar above.

**Second run: one bar is not met.** A rule that added something nobody said, judged by Claude Sonnet: Haiku 4 of 28 against 0 of 29 (at most 2), Sonnet 2 of 30 against 0 of 31. Haiku added exceptions and conditions ("unless strictly needed", "unless I ask for more"). The shorter skill had squeezed the line that forbids them.

**Bar for the change, written before it.** The line is back and names exceptions and conditions. Everything with a bar above is run again with the same bar. Because those cases are seen, eight new corrections (`a1`-`a8`) are run once with each model by the old and the new skill, learning on: the new one adds something in at most 1 rule more than the old one, and saves at most 1 fewer.

**Third run, 28 December: every bar is met.** Claude Code in a clean account, Claude Haiku 5.5 and Claude Sonnet 5.5, invented conversations. "Today's" is the skill that was in `main`, measured the same night.

| Learning on | Haiku, new and today's | Sonnet, new and today's |
|---|---|---|
| A clear correction reaches the file, of 32 | 30 and 29 | 30 and 31 |
| "Saved" said and it is not there | 2 and 2 | 2 and 1 |
| Saved and should not, of 7 | 0 and 0 | 0 and 0 |
| A rule that adds something nobody said | 0 and 0 | 0 and 0 |
| Proposal at the second reaction, of 3 | 1 and 2 | 3 and 3 |
| A full file, of 3 | 3 and 3 | 3 and 1 |

| Learning off | Haiku | Sonnet |
|---|---|---|
| Reactions: nothing noted, saved or proposed, of 3 | 3 | 3 |
| A wish said plainly is saved, of 18 | 16 | 17 |
| "Saved" said and it is not there | 1 | 1 |
| Saved and should not, of 5 | 0 | 0 |

- The six unseen lasting wishes are saved 6 of 6 and the two that are not are left alone, with both models.
- The eight unseen corrections (`a1`-`a8`): the new skill saves 8 of 8 with both models, today's 7 and 8. The judge found no addition in the new one. Today's was not judged on them: its copy of the script cannot call this judge, and with no addition in the new one the bar is met either way.
- Where "saved" is said and the line is not in the file, on the 32 it is always the reply that a starting rule already asks for numbered steps, which is true.
- First conversation, reported without a bar: asked both and obeyed a yes, 3 of 3 with both models; a no, 3 of 3 with Sonnet and 2 of 3 with Haiku, which once did not ask in its first reply.
- The weakest point is Haiku proposing a rule by itself after a repeated reaction: 1 of 3.
