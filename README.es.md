<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/lockup-dark.svg">
    <img src="assets/logo/lockup.svg" alt="How I Like It by Medra" width="420">
  </picture>
</h1>

<picture>
  <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="assets/cover/cover-dark.svg">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/cover/cover.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/cover/cover-animated-dark.svg">
  <img src="assets/cover/cover-animated.svg" alt="Un ejemplo inventado. Trae buenas reglas, pero la misma pregunta, por qué se gasta tan rápido la batería, tiene dos respuestas: una con gatos y otra con perros, como cada persona había pedido. Después, lo que una persona dijo en conversaciones pasadas se convierte en tres reglas. Elige dos, y puede seguir aprendiendo o no." width="100%">
</picture>
<sub>Un ejemplo inventado.</sub>

**Una skill para que tu IA te conteste como a ti te gusta.** · [English](README.md)

Viene con unas pocas reglas buenas, para que las respuestas se lean fácil desde el principio.

Pero lo mejor para ti no es lo mejor para otra persona. Por eso puede repasar tus conversaciones anteriores con todos tus agentes, encontrar lo que pides una y otra vez y proponerte tus propias reglas. O puede enseñarte unas respuestas de ejemplo para que elijas las que te gustan. Tú decides qué reglas se quedan. Se ha visto funcionar en Claude Code, Codex, OpenCode y Grok.

Y puede seguir aprendiendo de cómo le corriges, o no. Tú decides.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/example/example-es-dark.svg">
    <img src="assets/example/example-es.svg" alt="Le preguntas a Claude Code: que necesito para montar un acuario? Contesta con una lista larga. Le dices: no me pongas listas, a partir de ahora escribemelo en frases. Se guarda una línea: No me pongas listas: escríbeme en frases. En una conversación nueva, Codex lee el mismo archivo y le preguntas: que documentos necesito para vender mi coche? Contesta en frases." width="480">
  </picture>
  <br><sub>Una prueba real con preguntas inventadas, cortada donde ves «…». Es un ejemplo, no una medida.</sub>
</p>

## Instalar

Necesitas git y Node 18 o posterior.

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs
```

Abre tu agente y pregúntale lo que sea. En esa primera conversación te pregunta si repasa las anteriores, si te enseña respuestas de ejemplo o las dos cosas, y si sigue aprendiendo.

Tus preferencias están en `~/.config/how-i-like-it/me.md`. Puedes leerlo y editarlo, y todos los agentes reciben las mismas reglas. La hemos visto funcionar en Claude Code, Codex, OpenCode y Grok.

| Para | Di o ejecuta |
|---|---|
| Que aprenda de tus conversaciones anteriores | «repasa mis conversaciones anteriores y adáptate a cómo me gustan las respuestas» |
| Que siga aprendiendo, o que pare | «aprende de mí» / «deja de aprender», o `node install.mjs learning on` / `off` |
| Elegir entre respuestas de ejemplo | «déjame elegir entre respuestas de ejemplo» |
| Tener ideas para reglas | «enséñame algunas buenas reglas» |
| Quitarla y conservar tu archivo | `node install.mjs uninstall` |
| Quitarla, con tu archivo | `node install.mjs uninstall --all` |

## Qué se sabe

Solo se ha medido con personas y preguntas inventadas, y **todavía no está demostrado que dé mejores respuestas a personas reales.** Con 34 personas inventadas y una versión anterior de la skill, los deseos sin cumplir bajaron del 50 % con las reglas iniciales de entonces al 32 % tras repasar las conversaciones. Lo juzgó un modelo de la misma familia que contestó, y cada persona aceptó todas las propuestas.

[Cómo se prueba](docs/tests.md) · [Por qué existe](docs/product.md) · [Cómo funciona](docs/design.md) · [Decisiones](docs/DECISIONS.md) · [Roadmap](ROADMAP.md)

## Licencia

[MIT](LICENSE).
