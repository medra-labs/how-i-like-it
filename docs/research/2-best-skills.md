# 2. Which rules on answer form the most used skills carry

Read on 26 December 2026: `SKILL.md`, references, hooks, scripts, tests and evals, from shallow clones. No third-party code was run.

## The 17 skills

[caveman](https://github.com/JuliusBrussee/caveman), [i-have-adhd](https://github.com/ayghri/i-have-adhd), [claude-reflect](https://github.com/BayramAnnakov/claude-reflect), [claude-smart](https://github.com/ReflexioAI/claude-smart), [claude-reflect-system](https://github.com/haddock-development/claude-reflect-system), [unslop](https://github.com/heydamir/unslop), [unslop-anything](https://github.com/erkamyaman/unslop-anything), [visual-explainer](https://github.com/nicobailon/visual-explainer), [humanizer](https://github.com/blader/humanizer), [find-skills](https://github.com/vercel-labs/skills), [grill-me / grilling](https://github.com/mattpocock/skills), [frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design), [writing-for-agents](https://github.com/mattpocock/skills), [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator), [systematic-debugging](https://github.com/obra/superpowers), [writing-skills](https://github.com/obra/superpowers), [webapp-testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing).

## Rules on answer form, and how many skills carry them

Counted across the 17 skills above, as our own reading. A rule counts only when the skill states it, not when a hook enforces it.

| Rule | Skills | Where |
|---|---:|---|
| Explicit exceptions or stop rules | 9 | caveman, i-have-adhd, humanizer, unslop, unslop-anything, visual-explainer, skill-creator, writing-for-agents, find-skills |
| Check before sending | 6 | caveman, i-have-adhd, humanizer, unslop, unslop-anything, visual-explainer |
| Keep facts, code, quotes exact | 5 | caveman, humanizer, unslop, unslop-anything, visual-explainer |
| No emoji or decorative layout | 5 | caveman, humanizer, unslop, unslop-anything, frontend-design |
| Answer or action first | 4 | caveman, i-have-adhd, humanizer (§26), visual-explainer |
| No preamble, recap or closer | 3 | caveman, i-have-adhd, humanizer (§22) |
| Numbered steps or questions | 3 | i-have-adhd, grilling, visual-explainer |
| Harness or user outranks the skill | 3 | caveman, i-have-adhd, visual-explainer |
| Applies to every reply until turned off | 2 | caveman, i-have-adhd |
| One next step at the end | 2 | caveman, i-have-adhd |
| Short sentences, one idea (<20 words) | 2 | caveman, visual-explainer |
| Keep the user's language | 2 | caveman, humanizer (quotes; English-only text) |
| Show with figures or screenshots | 2 | visual-explainer, frontend-design |
| Bounded or ranked lists | 1 | i-have-adhd |
| Specific time estimates | 1 | i-have-adhd |
