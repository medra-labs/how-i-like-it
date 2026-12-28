# 8. What do the starting rules add, and what does looking back add?

Written on 26 December 2026, before any request or answer of this test existed. Results go under it.

## The question

The skill starts with seven rules and can then look at past conversations to fit them to the person. Each part has to earn its place, so they are measured apart, on new requests.

| Arm | What the agent has |
|---|---|
| `nothing` | No rules |
| `starter` | The seven starting rules |
| `adjusted` | The same rules after looking back at this person's conversations: at most 5 changes and 12 rules |
| `somebody-else` | The rules adjusted for another person who writes in the same language. If this does as well as `adjusted`, the skill is not getting to know anyone |

## How

- **People:** the 12 invented people of [the previous test](7-does-it-learn.md), `s01` to `s12`. Their conversations were read after that test, so the author knows them. Their new requests are written by a model that sees what each person wants and nothing of the skill.
- **Requests:** 4 for each person, about something new. Each one gives occasion to two or more of the four wishes that the person repeats, without saying them. The writer lists which ones, and the facts that a good answer needs.
- **Agent:** Codex with GPT-6 Luna, for the looking back and for the answers. The Claude account of this machine adds instructions of its own. High reasoning, chosen with the practice people `d01` to `d04`: with the normal one, Luna proposed nothing for one of them.
- **The person says yes to every change.** This measures the best case of the proposals, not whether people accept them.
- **Judge:** from another family than Luna, blind. For each wish that applies: is it met? For each fact: is it there? Two votes, and a third one when they differ.
- If two arms have the same file for a person, they share the same answer. Nobody is left out because the skill learned nothing.

## The bar

`adjusted` earns its place if all of this holds:

1. Against `starter`, the wishes that are not met fall by at least 20%, and more people are better than worse with p at most 0.05 in a one-sided sign test.
2. The same against `somebody-else`.
3. It keeps the facts: at most 3 points fewer than `nothing`.
4. The file changed for at least 8 of the 12 people.

`starter` against `nothing` is reported with the same numbers and its own verdict. These wishes were not chosen to match the starting rules, so this says whether they help these people, not whether they are good in general.

The result is a verdict of models on invented people. It does not say that real people prefer the answers.

## Result, 27 December 2026

**The bar is not met, by little.** Looking back lowers the wishes that are not met a lot, but the difference between people is just above the limit that was set, and the answers lose slightly too many facts.

| Arm | Wishes not met | Facts present |
|---|---|---|
| `nothing` | 58.6% | 89.7% |
| `starter` | 51.8% | 88.3% |
| `adjusted` | **30.7%** | 86.2% |
| `somebody-else` | 53.1% | 89.7% |

| | Wishes not met | People better | Worse | Sign test, one-sided |
|---|---|---|---|---|
| `starter` against `nothing` | -12% | 8 | 2 | 0.055 |
| `adjusted` against `starter` | -41% | 8 | 2 | 0.055 |
| `adjusted` against `somebody-else` | -42% | 8 | 2 | 0.055 |
| `adjusted` against `nothing` | -48% | 12 | 0 | under 0.001 |

| Bar | Met |
|---|---|
| 1. At least 20% fewer than `starter`, and p at most 0.05 | The first half. p is 0.055 |
| 2. The same against `somebody-else` | The first half. p is 0.055 |
| 3. At most 3 points fewer facts than `nothing` | No, 3.5 |
| 4. The file changed for at least 8 people | Yes, 12 |

**Reading**

- Rules adjusted for somebody else do no better than the starting rules (53.1% and 51.8%). What helps is that they are this person's, not that there are more rules.
- The starting rules alone do little: 12% fewer, which is below the 20% asked of the other comparison.
- Not one of the 12 people is worse with adjusted rules than with nothing. That comparison was not part of the bar.
- The answers with rules are shorter: a median of 158 words with `adjusted`, 156 with `starter` and 178 with `nothing`. That may be where the facts are lost, but it was not checked.

**Limits**

- One judge, Claude Sonnet 5.5 in a clean account. Its first two votes agreed on 581 of 624 wishes. A second one is missing.
- **Part of the lost facts are mistakes of the judge.** All the facts that `adjusted` lost and `nothing` kept were listed, and five of those answers were read. In two the fact is there: "1 hectare receiving 1 millimetre of rain equals 10 cubic metres" was counted as no conversion of units, and the missing language data as not mentioned. In two others a warning is really lost: to try the colours on a printed bag, and a rare case in a game script. The fifth says it in softer words. (Read again later on the same day: the rare case of the game is there too, so the judge was wrong in three and one warning is lost.) The verdict above is not changed. The next run asks the judge to quote the place.
- Two of the 12 people tied. With ten left, nine had to be better to reach 0.05, so the test could only see a very regular effect. A new run needs more people, not another look at these.
- Three facts written by the model that made the requests were wrong and were corrected or taken out before any answer existed.
- Invented people, one agent that answers (Codex with GPT-6 Luna), and a person who accepts every proposal.

## The same test with new people

**Written on 27 December, before any of them existed.** The bar is the same four points. What changes:

- **34 new people**, `n01` to `n34`, half in Spanish, written by a model that does not know the skill ([`inventing.py`](../../bench/inventing.py)). The author of the skill does not read them before the result. The 12 of before are not used.
- **Why 34:** if one in six people ties and 8 of every 10 of the rest get better, one comparison passes in 95 of 100 runs, and the two that the bar asks for in at least 90. With 28 people it would be 79. If only 7 of every 10 get better, 34 people see one comparison in 64 of 100 runs, so a miss would not prove that there is nothing.
- **Who does what:** Claude Sonnet 5.5 in a clean account looks back and answers, because the quota of Codex is spent. The judge is from another family. It has to copy the words where each fact is.
- **Which start:** the one that wins below. If none does, `starter` is the file with no rules.
- The people are written by the same model that answers. A person made in the same way as the answers could be easier to please, in every arm alike.
- **Added on 27 December, before their requests existed:** the start is the three rules that the product now has, and the limit of a file is 20 rules, as in the skill. Warnings are marked in each request before any answer is read, and counted apart.

**Written on 27 December, before the first answer of the new people.**

- **Judge: a clean Claude Sonnet 5.5, the same family and model that answers.** Both DeepSeek routes are out of quota. It has to be said next to every figure. The judge is not told which file an answer had.
- **Point 4 of the bar** asked for the file to change for 8 of 12 people. With 34 it asks for two thirds: at least 23.
- **In pieces.** The first six, `n01` to `n06`, chosen by their number, are answered and judged first, to see what the run costs. They are part of the 34. Their result is not looked at until it is decided how many people fit, and that number is not changed after seeing results. "Somebody else" is the next person with the same language among all 34, also while it runs in pieces.

## The starting rules against fixed styles

**Question:** after five seconds, does the person know the answer and what to do? The same 16 held-out cases, which the author of the rules has not read, with nothing, the starting rules, "be concise" and i-have-adhd.

**How:** Claude Sonnet 5.5 answers in a clean account. A judge from another family sees only the first 40 words of each answer and says whether the answer is there and whether the person knows what to do. It cannot reward or punish length, because it does not see it. Then it checks the facts of the whole answer. [`starting.py`](../../bench/starting.py).

**Bar, written before any answer:**

1. The starting rules earn their place if both things are there at the start in at least 15 more cases of every 100 than with nothing, more cases are better than worse with p at most 0.05 in a one-sided sign test, and they lose at most 3 points of facts.
2. They are better than a fixed style only if the same holds against it. If they tie, that is what is said.
3. If they do not pass the first one, the file starts almost empty: what looking back or the person adds, and the line that makes the skill learn.

Sixteen cases only show large differences.

**Added on 27 December, before any judgment:** a shorter start of three lines, [`short-starter`](../../bench/styles/short-starter.md). It has the same bar. If both starts pass, the shorter one stays unless the seven rules are better by the same bar. It was chosen after looking at what the longer one lost in the test above, and without reading the held-out cases or any of their answers.

**Who judges the starting rules, decided on 27 December at 05:00 UTC, before any judgment.** DeepSeek has no quota and no other family is left. It was decided that a clean Claude Sonnet judges, **the same family and the same model that answered**. The judge does not know the style or the length. A judge may like its own way of writing, and `none` is the style closest to it, so a win of a start over `none` is weaker to fake than a loss. The result is reported with this warning, and it is repeated with another family when one has quota.

### Result, 27 December 2026

**Neither start passes.** The bar said that the file should then start with no rules. It starts with the three, by [a product decision](../design.md#where-the-six-rules-come-from) taken after seeing this result. 16 held-out cases, answered and judged by Claude Sonnet 5.5 in a clean account (same family and model, see above):

| Style | Answer at the start | Action at the start | Both | Better than nothing | Worse | p | Facts | Words, median |
|---|---|---|---|---|---|---|---|---|
| nothing | 9 of 16 | 6 of 16 | 6 of 16 | - | - | - | 89.1% | 302 |
| seven rules | 13 of 16 | 9 of 16 | 9 of 16 | 3 | 0 | 0.125 | 87.5% | 241 |
| three rules | 13 of 16 | 9 of 16 | 9 of 16 | 3 | 0 | 0.125 | 87.5% | 305 |
| be concise | 11 of 16 | 8 of 16 | 8 of 16 | 2 | 0 | 0.250 | 87.5% | 194 |
| i-have-adhd | 11 of 16 | 14 of 16 | 10 of 16 | 4 | 0 | 0.062 | 79.7% | 213 |

Both starts gain 19 cases of every 100 and keep the facts, but with 3 against 0 the sign test does not reach 0.05: it would have needed 5 against 0. So this does not say that the rules do nothing, only that they were not shown to help. The seven rules stay in [`bench/styles`](../../bench/styles/seven-starter.md) for the tests that were run with them.

### What would settle it

**Written on 27 December, before any new case.** Nothing, three rules and seven rules on new cases that nobody who wrote the rules has read, with the same bar and a judge of another family.

How many cases: if a start is better in 19 of every 100 cases and worse in none, as seen here, 16 cases pass the bar 17 times in 100, 48 cases 72 times, **80 cases 86 times** and 150 cases 90 times. With some cases worse (22 better and 3 worse in 100), 80 cases pass 81 times. So 80. The bar also asks for a gain of 15 in 100, and a true gain only a little over that will fail often with any number of cases.

It runs after the test with 34 people. If the rules do not help there, they are taken out.


Changes to the list of facts, made before any answer to those requests (27 December 2026):

- n14-2: the model wrote the old mileage rate. From 6 April 2026 it is 55p for the first 10,000 miles ([GOV.UK](https://www.gov.uk/government/publications/increase-to-approved-mileage-allowance-payments-amaps-and-self-employed-simplified-mileage-rates/increasing-mileage-rates), seen 27 December 2026 as a search summary). The key now accepts the total of either tax year.
- n13-2: 30 January 2027 is a Saturday, so the key now says the term moves to 1 February.
- n19-0: the model's rate constant was ten times too small. Eyring with 22.4 kcal/mol at 298.15 K gives 2.4e-4 per second and a half-life of about 48 minutes.
- The other facts were read by the assistant that runs the test, not checked against sources one by one.

The 34 new people are measured with the three starting rules the product had on 27 December 2026, frozen in `bench/styles/three-starter{,.es}.md`. The run uses `--config bench/new-people.json`, which names them. The product's rules changed during the run; this result says nothing about the new ones.

### Result with the new people, 27 December 2026

**The four points are met.** The judge is Claude Sonnet 5.5, the same model that answered, looked back and wrote the people. So this is weaker than the bar asked for when it was written, and it does not show that real people prefer the answers. 34 people, 544 answers.

| Arm (judge: same family) | Wishes not met | Facts present | Warnings present | Words, median |
|---|---|---|---|---|
| `nothing` | 64.2% | 92.0% | 94 of 114 | 284 |
| `starter` (the three old rules) | 50.2% | 94.0% | 107 of 114 | 322 |
| `adjusted` | **31.5%** | 93.6% | 106 of 114 | 297 |
| `somebody-else` | 45.6% | 92.1% | 98 of 114 | 288 |

| Judge: same family | Wishes not met | People better | Worse | Sign test, one-sided |
|---|---|---|---|---|
| `starter` against `nothing` | -22% | 24 | 7 | 0.002 |
| `adjusted` against `starter` | -37% | 28 | 3 | under 0.001 |
| `adjusted` against `somebody-else` | -31% | 25 | 3 | under 0.001 |
| `adjusted` against `nothing` | -51% | 30 | 0 | under 0.001 |

| Bar | Met |
|---|---|
| 1. At least 20% fewer than `starter`, and p at most 0.05 | Yes |
| 2. The same against `somebody-else` | Yes |
| 3. At most 3 points fewer facts than `nothing` | Yes, it has 1.6 more |
| 4. The file changed for at least 23 of 34 | Yes, 34 |

- Both languages go the same way: in Spanish 30% not met with `adjusted` against 48% with `starter`, in English 33% against 53% (same judge).
- The first two votes of the judge agreed on 1210 of 1292 wishes.
- The three old starting rules also do better than nothing here. These people's wishes were not chosen to match them. It is not the four rules of today.
- Answers did not get shorter: what changed is how they are written, not how long they are.
- The person accepts every proposal, so this is the best case of looking back.
- A judge of the same family may reward its own way of writing, in every arm that has rules. What it cannot explain by itself is the gap between `adjusted` and `somebody-else`.

