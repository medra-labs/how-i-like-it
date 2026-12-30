<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/lockup-dark.svg">
    <img src="assets/logo/lockup.svg" alt="How I Like It by Medra" width="420">
  </picture>
</h1>

**A skill that makes your AI answer the way you like.** · [Español](README.es.md)

It starts with a few rules that keep answers short, and then you make it yours:

- It goes over your past conversations and proposes rules.
- It shows you the same answer written in seven ways, and you pick.
- It learns from your corrections, only if you want.

## Install

```bash
npx skills add medra-labs/how-i-like-it -g
```

Then tell your agent: “set up how-i-like-it”.

You need Node 18 or later. Works in Claude Code, Codex, OpenCode and Grok.

## Use

| Say | What it does |
|---|---|
| “From now on, no bold text” | Saves a rule |
| “Go over my past conversations” | Proposes rules from them |
| “Let me choose between sample answers” | Shows seven versions |
| “Show me some good rules” | Gives you ideas |
| “Forget the one about bold text” | Removes a rule |

Your rules are in `~/.config/how-i-like-it/me.md`, and you can edit them.

## Remove

Tell your agent: “remove how-i-like-it from all my agents”. Then:

```bash
npx skills remove how-i-like-it -g
```

Your file stays, in case you come back.

It has only been tested with invented people, and it is not proven yet that it gives real people better answers. [How it is tested](docs/tests.md) · [How it works](docs/design.md)

## License

[MIT](LICENSE).
