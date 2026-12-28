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
  <img src="assets/cover/cover-animated.svg" alt="Un ejemplo inventado. La misma respuesta, primero en un párrafo macizo y luego con lo importante delante y tres pasos. Después, frases dichas en distintas conversaciones se convierten en una propuesta, y lo que se acepta queda en una hoja." width="100%">
</picture>
<sub>Un ejemplo inventado.</sub>

**Una skill para que tu IA te conteste como a ti te gusta.** · [English](README.md)

Le corriges a la IA lo mismo una y otra vez, y se le olvida. How I Like It viene con unas pocas reglas para que las respuestas se lean fácil, y guarda lo que le pidas. Pero lo mejor para uno no lo es para otro: puede repasar tus conversaciones anteriores y proponerte tus propias reglas, y tú eliges cuáles se quedan. También puede seguir aprendiendo de cómo le corriges, o no. La primera vez pregunta las dos cosas: tus conversaciones anteriores y si sigue aprendiendo. Hasta que digas que sí a eso, no aprende por su cuenta. Las mismas reglas sirven en Claude Code, Codex, OpenCode y Grok.

El repaso de conversaciones, por ahora, solo funciona en Claude Code y Codex.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/example/example-es-dark.svg">
    <img src="assets/example/example-es.svg" alt="Le preguntas a Claude Code: que necesito para montar un acuario? Contesta con una lista larga. Le dices: no me pongas listas, a partir de ahora escribemelo en frases. Se guarda una línea: No me pongas listas: escríbeme en frases. En una conversación nueva, Codex lee el mismo archivo y le preguntas: que documentos necesito para vender mi coche? Contesta en frases." width="480">
  </picture>
  <br><sub>Una prueba real con preguntas inventadas, cortada donde ves «…». Es un ejemplo, no una medida.</sub>
</p>

Tus preferencias están en un solo archivo, `~/.config/how-i-like-it/me.md`. Puedes leerlo y editarlo, y la skill lo copia a cada agente. [Lee las conversaciones enteras](docs/examples/README.md).

## Instalar

Necesitas git y Node 18 o posterior. Esto la pone en los agentes que encuentre en tu equipo, y todos siguen el mismo archivo:

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs
```

Después abre tu agente y pregúntale lo que sea. En esa primera conversación pregunta si repasa las anteriores y si sigue aprendiendo. Puedes cambiar de idea cuando quieras.

| Para | Haz esto |
|---|---|
| Que aprenda de tus correcciones | Dile «aprende de mí», o ejecuta `node install.mjs learning on` |
| Que deje de hacerlo | Dile «deja de aprender», o ejecuta `node install.mjs learning off` |
| Que se adapte a tus conversaciones anteriores | Dile «repasa mis conversaciones anteriores y adáptate a cómo me gustan las respuestas» |
| Quitarla y conservar tu archivo | `node install.mjs uninstall` |
| Quitarla, con tu archivo | `node install.mjs uninstall --all` |

## Qué se sabe

Es una primera versión, medida solo con personas y preguntas inventadas. **Todavía no está demostrado que dé mejores respuestas a personas reales.**

- **Guarda lo que le dices:** 20 de 20 correcciones claras con Claude Sonnet y 20 de 20 con Claude Haiku.
- **Los agentes lo cumplen la mayoría de las veces, no siempre:** Codex en 27 de 28 respuestas, Sonnet en 23 de 28 y Haiku en 46 de 56.
- **Corriges a un agente y otro te hace caso:** tras una corrección a Claude Code, Codex incumplió la regla en 1 de 6 respuestas. Sin la corrección, en 4 de 6.
- **El repaso se ha medido una vez:** en conversaciones inventadas encontró 46 de 48 cosas que se repetían, y 4 de sus 47 reglas salieron en otro idioma. Con un solo juez, así que es provisional.
- **Y lo que guarda encaja mejor en respuestas nuevas:** con 34 personas inventadas, los deseos sin cumplir bajaron del 50 % con las reglas iniciales de entonces (tres, ya sustituidas) al 32 % tras el repaso. Lo juzgó un modelo de [la misma familia que contestó](docs/research/8-starting-rules-and-looking-back.md#result-with-the-new-people-27-december-2026), y cada persona aceptó todas las propuestas.
- **La hemos visto funcionar** en Claude Code, Codex, OpenCode y Grok. Gemini CLI y Copilot CLI no se han probado.

## Más

[Cómo se prueba](docs/tests.md) · [Por qué existe](docs/product.md) · [Cómo funciona](docs/design.md) · [Decisiones](docs/DECISIONS.md) · [Roadmap](ROADMAP.md)

## Licencia

[MIT](LICENSE).
