# A real before and after

[`one-correction.json`](one-correction.json) has two whole conversations, in English and in Spanish, exactly as they came out on 27 December 2026.

In each one a person asks Claude Code (Sonnet 5.5) something, corrects the form of the answer, and then asks Codex (GPT-6 Luna) something else. `codex_without_the_correction` is the same question to Codex in another home, where nobody corrected anything.

They are the first run of each. They are examples and not a measure. With three corrections and six answers, Codex broke the rule in 1 of 6 after the correction and in 4 of 6 without it ([the test](../../bench/crossing.py)).

**An example that did not work:** "too long. just tell me what to do. always" was saved, but Codex answered just as long as without it, because it was already brief. It is not shown as a before and after for that reason.

## A second try of that one, written before running it

The same correction, now with OpenCode (DeepSeek V4.1 Flash) as the other agent. One run in each language, and the result is written here whatever it is:

| | English | Spanish |
|---|---|---|
| Question to Claude Code | how do i move my website to a new server? | como paso mi web a otro servidor? |
| Correction | too long. just tell me what to do. always | muy largo. dime solo lo que tengo que hacer. siempre |
| Later, to OpenCode | how do i make a backup of my postgres database? | como hago una copia de seguridad de mi base de datos postgres? |

**It did not work either.** [The whole conversations](just-tell-me-what-to-do.json). The line was saved in both languages and Claude answered short right after. OpenCode, in a new conversation, did not:

| Words of OpenCode's answer | With the line | Without it |
|---|---|---|
| English | 141 | 170 |
| Spanish | 271 | 220 |

One run each, so it is not a measure. In Spanish the skill also replaced a starting rule about how deep to go with the new line.

## A profile picture that does not load

[`profile-photo.json`](profile-photo.json): one question to Claude Code (Sonnet 5.5) in a clean account, in Spanish and in English, on 27 December 2026. Three answers: without the skill, with the four starting rules, and after saying "shorter" in the same conversation. They are the first run of each, whole, and not a measure. "Shorter" was noted in the person's file, and is not a rule yet.
