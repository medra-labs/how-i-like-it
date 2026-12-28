# Bench

Compares how agents answer the same requests with no style, with each fixed style and with ours.

Python 3.10 or later, standard library only. It needs the CLIs of the agents you run (`claude`, `codex`, `opencode`, `grok`), already signed in.

## Commands

```sh
python3 bench/bench.py check                 # does any rule file of this machine reach a model?
python3 bench/bench.py traps                 # how good is each judge, on pairs with a known answer
python3 bench/bench.py run    --cases '*'    # collect the answers
python3 bench/bench.py judge  --cases '*'    # blind pairs in both orders, and fact checks
python3 bench/bench.py report --cases '*'    # table in bench/out/results-all.md
python3 bench/bench.py page   --cases '*'    # bench/out/blind.html, to choose by hand
python3 -m unittest discover -s bench/tests  # no model is called
```

Without `--cases`, only `base-*` runs. `--agents claude,grok` limits the agents. Every command can be stopped and started again: each result is saved as it arrives and is reused while its prompt, style and model stay the same.

Run `check` first, and again after updating a CLI.

## Adding our style

Give it a path, with no other change:

```sh
python3 bench/bench.py run    --cases '*' --style ours=path/to/SKILL.md
python3 bench/bench.py judge  --cases '*' --style ours=path/to/SKILL.md
python3 bench/bench.py report --cases '*' --style ours=path/to/SKILL.md
```

To keep it, add `{ "id": "ours", "label": "...", "file": "..." }` to `styles.json`. The front matter is removed and the text is passed as a style. Nothing in it is run.

## Parts

Each one can be removed without touching the others. A test removes them one at a time and runs the whole cycle.

| Part | Add or remove it with | It has to provide |
|---|---|---|
| Agent | a file in `agents/` | `FAMILY`, `MODEL`, `run()`, `probe()` |
| Style | an entry in `styles.json` | `id`, and `file` or `url` with `sha256` (neither means no style) |
| Measure | a file in `measures/` | `HEADER`, `ORDER`, `column()`, and `needs_grade()` if the judge must read the case |
| Judge | a name in `judges` in `config.json` | any installed agent |
| Case | a file in `cases/` | see below |

## Settings

`config.json` holds them. `--config other.json` replaces any of its keys.

| Key | Default | What it is |
|---|---|---|
| `out` | `out` | where results go, ignored by git |
| `cases` | `base-*` | cases used without `--cases` |
| `held_out_cases` | `holdout-*` | never opened unless `--cases` names them |
| `workers` | 2 | calls at the same time |
| `max_failures_in_a_row` | 3 | then that agent is skipped, so a spent quota does not stop the rest |
| `timeout_seconds` | 300 | per call |
| `judges` | claude, codex, opencode | the first one from another model family judges |
| `agents` | `{}` | per agent: `{"grok": {"model": "...", "enabled": false}}` |
| `disabled_measures` | `[]` | measure file names to leave out |
| `page_round` | 12 | choices per round in the page |
| `rule_files` | the usual global rule files | what `check` looks for |

The texts sent to models are in `prompts/`.

## Isolation

Each call gets a new HOME, config folder and working folder outside any repository. Only the login is taken from the real setup.

| Agent | Tools off with | Style goes in | What `check` reads |
|---|---|---|---|
| Claude Code | `--safe-mode --tools ""` | appended system prompt | the request, through a local proxy |
| Codex | features disabled, read-only sandbox | `AGENTS.md` of the temporary home | the session file |
| OpenCode | all permissions denied | `AGENTS.md` of the temporary config | the instructions stored in its database |
| Grok | tool list left empty | `--rules` | the session folder |

The style does not go in at the same level in each agent, so compare styles inside one agent. OpenCode keeps its real data folder, where its login and database are, and its runs are archived there. Codex still lists a code tool, which fails when called because its host is disabled.

## Cases

One JSON file per case in `bench/cases/`. Every case is written for the bench. None is copied from a real conversation.

```json
{
  "id": "base-debug-01",
  "kind": "debug | explain | decide | plan | report | quick",
  "lang": "en | es",
  "history": [{ "role": "user", "content": "..." }, { "role": "assistant", "content": "..." }],
  "prompt": "what the person asks",
  "must": ["facts a correct answer has to contain"],
  "checks": ["one regular expression per item in must (optional)"],
  "answer": "regular expression of the line that answers (optional)",
  "notes": "why this case is here"
}
```

`base-*` cases are general.

Without `checks` or `answer`, the judge reads the answer to decide. The history is sent as text inside one prompt.

## Third-party styles

Downloaded from a fixed commit into `out/third_party/`, checked against a hash, and passed to a model as text only.

- [i-have-adhd](https://github.com/ayghri/i-have-adhd), MIT
- [caveman](https://github.com/JuliusBrussee/caveman), Apache-2.0

## Does learning help?

`learning.py` is a separate test, for a skill that learns. Invented people in `people/` correct Claude Code over some sessions, and then new requests are answered with what it learned. What it compares and the bar are in [6-learning.md](../docs/research/6-learning.md). Models, sessions and repeats are under `learning` in `config.json`.

```bash
python3 bench/learning.py train    # then test, judge and report
```

`saving.py` asks where a clear correction ends up: the person's file, the agent's own memory or nowhere. The cases `f*` in `corrections.json` are kept for the last count.

```bash
python3 bench/saving.py run --model claude-haiku-5-5   # then judge and report
```

`noticing.py` is a cheaper test that comes first: from invented past conversations in `histories/`, how much of what a person repeats ends up as a proposed rule. The bar and the rivals are in [7-does-it-learn.md](../docs/research/7-does-it-learn.md). Use `--people 'd*'` while adjusting the skill.

```bash
python3 bench/noticing.py propose   # then sheets, judge and report
```

`adjusting.py` measures the starting rules and looking back apart, on new requests. The bar is in [8-starting-rules-and-looking-back.md](../docs/research/8-starting-rules-and-looking-back.md).

```bash
python3 bench/adjusting.py requests --config bench/adjusting.json   # then adjust, answer, judge and report
```

Whoever writes the skill does not read `people/p*.json` before the result.
