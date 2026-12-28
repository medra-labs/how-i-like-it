<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/lockup-dark.svg">
    <img src="assets/logo/lockup.svg" alt="How I Like It by Medra" width="420">
  </picture>
</h1>

**Una skill para que tu IA te conteste como a ti te gusta.** · [English](README.md)

Empieza con unas pocas reglas que mantienen las respuestas cortas, y luego la haces tuya:

- Repasa tus conversaciones anteriores y te propone reglas.
- Te enseña la misma respuesta escrita de siete maneras, y eliges.
- Aprende de tus correcciones, solo si quieres.

## Instalar

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs
```

Necesitas git y Node 18 o posterior. Abre tu agente y pregúntale lo que sea; te ofrece el resto. Funciona en Claude Code, Codex, OpenCode y Grok.

## Uso

| Di | Qué hace |
|---|---|
| «A partir de ahora, sin negritas» | Guarda una regla |
| «Repasa mis conversaciones anteriores» | Propone reglas a partir de ellas |
| «Déjame elegir entre respuestas de ejemplo» | Te enseña siete versiones |
| «Enséñame algunas buenas reglas» | Te da ideas |
| «Olvida la de las negritas» | Borra una regla |

Tus reglas están en `~/.config/how-i-like-it/me.md`, y puedes editarlas.

## Quitar

`node install.mjs uninstall` conserva tu archivo. Añade `--all` para borrarlo también.

Solo se ha probado con personas inventadas, y todavía no está demostrado que dé mejores respuestas a personas reales. [Cómo se prueba](docs/tests.md) · [Cómo funciona](docs/design.md)

## Licencia

[MIT](LICENSE).
