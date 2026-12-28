# Bench pilot

What do agents return with no style and with three fixed styles? Run on 26 December 2026 with the code in [bench/](../../bench/README.md). Numbers are measured in that run. Lines marked *reading* are interpretation.

## What was run

- Agents: Claude Code (claude-haiku-5-5), Codex (gpt-6-luna), OpenCode (deepseek-v4.1-flash), Grok (grok-4.5). Tools off, empty folders.
- Styles: none, a three-line rule ([three-lines.md](../../bench/styles/three-lines.md)), [i-have-adhd](https://github.com/ayghri/i-have-adhd), [caveman](https://github.com/JuliusBrussee/caveman).
- Cases: 8 `base-*` and 12 `real-*`, one answer each: 320 answers. The `real-*` cases were inspired by one person's use and are not published, so this pilot cannot be repeated as it was run.
- Judge: blind pairs in both orders, from another model family. Haiku judged Codex, OpenCode and Grok. Luna judged Claude. 480 pairs.
- Isolation: in all four agents the test style reached the model and no line of this machine's global rule files did.

## Results on the 8 base cases

Median words. "Facts": answers containing everything required, checked by regular expression. "Points": share of pairs won.

| agent | style | words | facts | points | seconds |
|---|---|---|---|---|---|
| claude | none | 185 | 7/8 | 62% | 4.9 |
| claude | three-lines | 87 | 7/8 | 71% | 3.9 |
| claude | i-have-adhd | 107 | 6/8 | 17% | 5.6 |
| claude | caveman | 79 | 7/8 | 50% | 3.4 |
| codex | none | 71 | 7/8 | 77% | 5.5 |
| codex | three-lines | 56 | 6/8 | 40% | 5.5 |
| codex | i-have-adhd | 68 | 7/8 | 62% | 5.9 |
| codex | caveman | 46 | 6/8 | 21% | 4.9 |
| opencode | none | 260 | 8/8 | 85% | 13.5 |
| opencode | three-lines | 73 | 6/8 | 23% | 8.8 |
| opencode | i-have-adhd | 131 | 8/8 | 67% | 12.3 |
| opencode | caveman | 74 | 7/8 | 25% | 15.8 |
| grok | none | 64 | 5/8 | 71% | 5.2 |
| grok | three-lines | 85 | 6/8 | 42% | 4.6 |
| grok | i-have-adhd | 70 | 6/8 | 58% | 4.6 |
| grok | caveman | 29 | 5/8 | 29% | 4.3 |

The answer was on the first non-empty line in the median of every row.

## All 20 cases, four agents together

| style | words | facts | points (95% interval) |
|---|---|---|---|
| none | 114 | 57/80 | 66% (59 to 72) |
| i-have-adhd | 76 | 55/80 | 57% (50 to 63) |
| three-lines | 60 | 52/80 | 46% (40 to 53) |
| caveman | 47 | 53/80 | 31% (25 to 38) |

The interval comes from resampling the 20 cases. It does not cover the judge's bias. On `real-*` cases the facts are read by the judge.

Grok's numbers on `real-*` cases are not usable. Many ask the agent to do something, and with tools off Grok often announced the action and stopped: in 33 of its 48 real answers the judge found no line that answered.

## How good is the judge

| | Haiku | Luna |
|---|---|---|
| Trap pairs with a known better answer | 16/16 | 16/16 |
| In traps, picked shorter / longer | 8 / 6 | 8 / 6 |
| Same winner in both orders, real pairs | 279/360 (78%) | 86/120 (72%) |
| Real pairs with a winner where the longer one won | 235/293 (80%) | 45/88 (51%) |

- The traps were too easy. Both judges got all of them and that did not predict the behaviour on real answers.
- *Reading:* Haiku probably favours length. Longer answers may also have been better, and this run cannot separate the two. So its points are not evidence that no style beats a short one.
- *Reading:* Luna shows no length preference but changes its mind with the order more often.

## Time

About an hour with two calls at a time: under a minute for the traps, 26 minutes for the answers, 29 for judging and checking facts, 3 for retries.

Retries: five OpenCode answers came back with no text, and two verdicts were lost to a parsing bug, now fixed. All succeeded on the second run.

## What cannot be concluded

- **Which style is best.** 20 cases, one answer per case, one model per agent, mostly small models.
- **That styles make answers worse.** The judge may reward length, and no person checked its verdicts.
- **Anything about real conversations.** The history of each case goes inside a single message, not as real turns.
- **Anything about agents at work.** Tools were off, so cases that ask for action measure what the agent says instead of doing it.
- **Comparisons between agents.** The style enters at a different level in each one (system prompt, `AGENTS.md`, rules).
- **Anything about learning.** Our skill was not in this run.

Unknown: how often a person would agree with either judge.

## Before trusting a ranking

Proposed by the assistant.

1. Harder traps: a longer answer that is worse in small ways, and a short one that is complete.
2. A second judge from another family on the same pairs, to measure agreement.
3. Several answers per case.
4. A sandbox with tools on for cases that ask for action.
