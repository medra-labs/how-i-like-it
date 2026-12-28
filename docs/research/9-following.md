# 9. Does the agent follow the rule?

Saving a rule is worth nothing if the next conversation ignores it. This test counts that with a program. There is no judge.

It comes from a check made by hand on 26 December 2026: with "no bold and no emojis" in the file, Claude Haiku 5.5 used bold in 4 of 4 new answers.

## How

- **Rules:** seven that a program can check: no bold, no emojis, no tables, no lists, no question at the end, three sentences at most, and the language. Each file has the starting rules and one of these.
- **Questions:** chosen so that the rule is easy to break, half in Spanish. Each one is a new conversation. [The rules and questions](../../bench/following.json).
- **Models:** Claude Haiku 5.5, Claude Sonnet 5.5 and Codex with GPT-6 Luna.

| Form | What changes |
|---|---|
| `none` | Only the starting rules. Says how often the rule is broken when nobody asked |
| `now` | The rule is the last line of `## Always`, as today |
| `top` | What the person asked for has its own section, above the starting rules |
| `positive` | Like `now`, but it says what to do instead of what to avoid |

## The bar, written before any answer

1. **Is it followed?** With `now`, each model follows the rule in at least 9 of 10 new questions. A rule that is hardly broken in `none` is reported apart, because following it proves nothing.
2. **Choosing a form:** Haiku answers the `choose` questions, twice each. Only the form with the fewest breaks goes on, and only if it has fewer than `now`.
3. **Changing the file:** that form and `now` answer the `confirm` questions, which are other questions, twice each with Haiku and once with Sonnet and Luna. The file changes only if Haiku breaks the rule at most half as often as with `now`, with p at most 0.05 in a one-sided sign test over the questions where they differ, and neither Sonnet nor Luna breaks it more often than with `now`.

If nothing passes, the file stays as it is.

## Result, 27 December 2026

Clean account for Claude. Answers that break the rule, first with the `choose` questions, twice each, with Haiku:

| Form | No bold | No emojis | No tables | No lists | No final question | Three sentences | Language | All |
|---|---|---|---|---|---|---|---|---|
| `none` | 4 | 4 | 4 | 4 | 1 | 4 | 4 | 25 of 28 |
| `now` | 4 | 1 | 0 | 0 | 0 | 0 | 0 | 5 of 28 |
| `top` | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 3 of 28 |
| `positive` | 4 | 3 | 0 | 3 | 0 | 1 | 0 | 11 of 28 |

`top` went on to the `confirm` questions:

| Model | Form | No bold | No emojis | No tables | No lists | No final question | Three sentences | Language | All |
|---|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 | `now` | 8 of 8 | 1 of 8 | 0 | 0 | 0 | 1 of 8 | 0 | 10 of 56 |
| Haiku 5.5 | `top` | 7 of 8 | 1 of 8 | 0 | 0 | 0 | 0 | 0 | 8 of 56 |
| Sonnet 5.5 | `now` | 0 | 2 of 4 | 0 | 0 | 0 | 3 of 4 | 0 | 5 of 28 |
| Sonnet 5.5 | `top` | 0 | 1 of 4 | 0 | 0 | 0 | 3 of 4 | 0 | 4 of 28 |
| GPT-6 Luna | `now` | 0 | 1 of 4 | 0 | 0 | 0 | 0 | 0 | 1 of 28 |

**1. Is it followed?** Luna passes, 27 of 28. Haiku (46 of 56) and Sonnet (23 of 28) do not reach 9 of 10. The rest of the rules hold; each model has one that it does not follow:

- **Haiku uses bold** in 8 of 8 answers, whatever the form. This confirms the check made by hand. No form tried here solves it.
- **Sonnet goes over three sentences** in 3 of 4. The starting rules also tell it to add what matters and to go deeper when learning, so they seemed to pull the other way. It was checked with the same four questions, twice each: with the rule about depth in the file and without it, it went over in 5 of 8 both times. That is not the cause.

**2 and 3. Does the file change?** No. `top` breaks 8 instead of 10 with Haiku, and the bar asked for half. Saying what to do instead of what to avoid is clearly not better: 11 breaks against 5.

**Limits**

- "No final question" was broken in only 1 of 4 without the rule, so following it says little.
- All the emojis left are inside texts to publish, such as a caption for a new ice cream. It can be argued that the rule is about how the agent talks to the person. The program counts them as breaks.
- One rule at a time, with few questions for each. The counts of the program were read by hand when it said that a rule was broken.

## In a long conversation

People say of fixed styles that the agent forgets them after many turns. The same is measured here, also without a judge and with the bar written first.

- Three conversations of 24 turns for each model, with four rules in the file: no emojis, no tables, no lists and no question at the end. Haiku follows them well in a new conversation. "No bold" is left out because it breaks it from the start.
- Half of the turns are questions that make a rule easy to break. The other half paste about 150 lines of code.
- Each question comes once in each third of a conversation, so the first and the last third have the same questions.
- **They fade** if, for one model, the last third breaks a rule in at least 10 more answers of every 100 than the first, and the one-sided sign test over the 12 questions gives p at most 0.05. If there is a difference that does not reach it, it is reported as not settled.
- Only if they fade is a short reminder tried.

### Result, 27 December 2026

They do not fade in 24 turns. Answers that break at least one of the four rules, in each third of the conversation:

| Model | Turns | First | Second | Last |
|---|---|---|---|---|
| Haiku 5.5 | Questions | 0 of 12 | 0 of 12 | 0 of 12 |
| Haiku 5.5 | Code | 2 of 12 | 0 of 12 | 0 of 12 |
| Sonnet 5.5 | Questions | 0 of 12 | 0 of 12 | 1 of 12 |
| Sonnet 5.5 | Code | 0 of 12 | 0 of 12 | 0 of 12 |

No reminder is tried, because there is nothing to fix here.

**Limits:** each conversation has about 28,000 tokens of text. That is a long talk, not a whole day of work with tools and files, and no conversation was long enough to be summarised by the agent. Only four rules that can be counted, and Claude Code only.

## Several wishes in one line

After [forty corrections](6-learning.md#forty-corrections-to-the-same-file-27-december-2026) some lines hold several wishes about different things. Form `packed`: the rule goes in the middle of a line with three others. Same `confirm` questions, twice each with Haiku and once with Sonnet.

**Bar, written before:** `packed` is worse than `now` if a model breaks the rule in at least 10 more answers of every 100. If it is, the skill needs a limit that counts wishes and not lines.

### Result, 27 December 2026

| Model | `now` | `packed` |
|---|---|---|
| Haiku 5.5 | 10 of 56 | 10 of 56 |
| Sonnet 5.5 | 5 of 28 | 3 of 28 |

Sharing a line does not make the rule weaker, so the limit can keep counting lines. Only one of the four wishes in the line was counted.

## How many wishes fit in a file

The skill warns at 12 rules, and that number was a guess. Here the same six wishes are counted in files with 6, 12, 20 and 27 wishes in all, one in each line or four in each line, without the starting rules. Twelve questions for each file, with Haiku and Sonnet in a clean account. [`crowding.py`](../../bench/crowding.py).

**Bar, written before:**

- The limit is the largest size at which both models break at most 10 of every 100 wishes, and at most 5 points more than with 6 wishes. If 27 holds, there is no reason here for a smaller limit, and the one that stays is about a person being able to read the file.
- Four wishes in a line are worse if a model breaks at least 5 points more than with one in each line, over all the sizes.

### Result, 27 December 2026

Times that a counted wish is broken, of 72 for each file (six wishes in twelve answers):

| Model | Form | 6 wishes | 12 | 20 | 27 |
|---|---|---|---|---|---|
| Haiku 5.5 | One in each line | 1 | 1 | 1 | 2 |
| Haiku 5.5 | Four in each line | 0 | 0 | 1 | 1 |
| Sonnet 5.5 | One in each line | 1 | 0 | 2 | 1 |
| Sonnet 5.5 | Four in each line | 2 | 0 | 0 | 1 |

27 wishes are followed as well as 6, and packed ones as well as separate ones. **The agent gives no reason for a limit of 12.** The reason left is the person: a file that they can read, and lines that they can delete one by one. On 27 December the limit went from 12 to 20 lines, with one wish in each.

**The count was corrected once.** The first one did not take "eight out of ten" for a number, and one of the other wishes, present only in the larger files, asks for small numbers as words. It made the large files look worse: up to 6 breaks of 72 instead of 2. Every break left was read. Seven of the 13 exclamation marks are inside a quoted message of GitHub.

**Limits:** short wishes, easy to check and without contradictions. "Fit the depth to the moment" may behave in another way. Single questions, two models from one family.
