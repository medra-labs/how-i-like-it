<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/lockup-dark.svg">
    <img src="assets/logo/lockup.svg" alt="How I Like It by Medra" width="440">
  </picture>
</p>

<p align="center">
  <strong>Una skill para que tu IA te conteste como a ti te gusta.</strong><br>
  Claude Code · Codex · OpenCode · Grok
</p>

<p align="center">
  <a href="#instalar">Instalar</a> ·
  <a href="#uso">Uso</a> ·
  <a href="docs/design.md">Cómo funciona</a> ·
  <a href="README.md">English</a>
</p>

## Instalar

```bash
npx skills add medra-labs/how-i-like-it -g
```

Después, dile a tu agente: «configura how-i-like-it». Necesitas Node 18 o posterior.

## Una pregunta, muchas formas de contestarla

*¿Por qué se me gasta tan rápido la batería del móvil?*

| Te gusta | Te contesta |
|---|---|
| Una línea | La pantalla: baja el brillo. |
| Telegrama | Pantalla gasta más. Luego apps en segundo plano, luego mala cobertura. Brillo abajo. ¿Batería vieja? Cámbiala. |
| Como un amigo | ¡Uf, qué rabia, y siempre se muere en el peor momento! Tranqui, casi siempre tiene fácil arreglo. […] |
| De experto a experto | Mira primero el tiempo de pantalla y los wakelocks en segundo plano, luego el consumo del módem con RSRP bajo. […] |

Son cuatro de los siete ejemplos entre los que puedes elegir. El que elijas se guarda como regla en todos tus agentes.

## Uso

Empieza con seis reglas que mantienen las respuestas cortas. Para hacerla tuya, di:

| Di | Qué hace |
|---|---|
| «A partir de ahora, sin negritas» | Guarda una regla |
| «Olvida la de las negritas» | La borra |
| «Déjame elegir entre respuestas de ejemplo» | Te enseña los siete ejemplos |
| «Repasa mis conversaciones anteriores» | Propone reglas a partir de lo que repites |
| «Enséñame algunas buenas reglas» | Te da ideas |
| «Aprende de mí» | Propone una regla cuando vuelves a corregirle lo mismo. Apagado hasta que lo pidas |

Tus reglas están en `~/.config/how-i-like-it/me.md`, y puedes editarlas.

## Quitar

Dile a tu agente: «quita how-i-like-it de todos mis agentes». Después:

```bash
npx skills remove how-i-like-it -g
```

Tu archivo se queda, por si vuelves.

## Estado

Primera versión, probada solo con personas inventadas. Todavía no está demostrado que dé mejores respuestas a personas reales. [Mira las pruebas](docs/tests.md).

[MIT](LICENSE) © Medra
