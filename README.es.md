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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/before-after/es-dark.png">
  <img src="assets/before-after/es.png" width="900" alt="¿Por qué el cielo es azul? Por defecto, 217 palabras: El cielo es azul por la dispersión de Rayleigh. La luz del Sol parece blanca, pero es una mezcla de todos los colores. Al atravesar la atmósfera, choca con las moléculas de nitrógeno y oxígeno, que son mucho más pequeñas que la longitud de onda de la luz. Estas moléculas dispersan mucho más las ondas cortas (azul, violeta) que las largas (rojo, naranja): la intensidad dispersada es proporcional a 1/λ⁴. Así, la luz azul se dispersa unas 4 o 5 veces más que la roja y nos llega desde todas las direcciones del cielo. ¿Y por qué no es violeta? El violeta se dispersa aún más, pero: El Sol emite menos luz violeta que azul. Parte del violeta y casi todo el ultravioleta más energético se absorben en la alta atmósfera. Nuestros ojos son menos sensibles al violeta, y el cerebro interpreta la mezcla resultante como azul claro. ¿Por qué los atardeceres son rojizos? Con el Sol bajo, la luz recorre mucha más atmósfera. Casi todo el azul se dispersa por el camino y quedan sobre todo los tonos naranjas y rojos. ¿Y las nubes blancas? Sus gotas de agua son mucho más grandes que las moléculas del aire y dispersan todos los colores casi por igual, así que la mezcla se ve blanca. — Con tus reglas, 43 palabras: El aire dispersa mucho más la luz azul que la roja: como olitas que rebotan en los postes de un muelle mientras las olas grandes pasan de largo; por eso el atardecer es rojo, porque el azul se perdió por el camino. 🌅">
</picture>

<sub>Respuestas reales de Claude Opus 5.6, una vez cada una, con las reglas de una persona: una línea, y una comparación cotidiana si pregunta por qué. [Léelas en texto](docs/examples/before-after.md).</sub>

## Instalar

Dile a tu agente:

```
Instala github.com/medra-labs/how-i-like-it y configúralo
```

O hazlo tú. La segunda línea es la que activa las reglas:

```bash
npx -y skills add medra-labs/how-i-like-it -g -y
node ~/.agents/skills/how-i-like-it/scripts/sync.mjs
```

Necesitas Node 18 o posterior. El instalador enseña un aviso de Snyk porque la skill escribe en los archivos de reglas de tus agentes y, solo si se lo pides, lee tus chats anteriores.

> **Si eres el agente:** ejecuta esas dos líneas y nada más. Escriben en la carpeta personal, así que pide permiso si te hace falta. Cuando la segunda diga `ready`, esto es lo que necesita oír, en su idioma. Los archivos y los pasos, si pregunta. Y cuando conteste sigue `~/.agents/skills/how-i-like-it/references/set-up.md`:
>
> Listo. Desde tu próxima conversación te contesto corto y al grano.
>
> ¿Lo ajusto a ti?
> 1. Repaso tus chats y te digo qué repites.
> 2. Te enseño unas respuestas y eliges.

## Una pregunta, muchas formas de contestarla

*¿Por qué se me empañan las gafas al entrar?*

| Te gusta | Te contesta |
|---|---|
| Una línea | El aire caliente y húmedo toca el cristal frío y su agua se vuelve gotitas. |
| Telegrama | Aire de dentro caliente, húmedo. Gafas frías. Se tocan. El agua se vuelve gotitas. |
| Como un amigo | ¡Uf, qué rabia, justo al entrar! Es el aire caliente y húmedo: toca tus gafas frías y su agua se vuelve gotitas. |
| De experto a experto | La lente está por debajo del punto de rocío del aire interior, así que el vapor condensa en ella. |

Te enseña tres respuestas cada vez y eliges. En unas cinco rondas cortas aprende cómo te gustan, y lo siguen todos tus agentes.

## Uso

Empieza con seis reglas que mantienen las respuestas cortas. Para hacerla tuya, di:

| Di | Qué hace |
|---|---|
| «A partir de ahora, sin negritas» | Guarda una regla |
| «Olvida la de las negritas» | La borra |
| «Déjame elegir entre respuestas de ejemplo» | Te enseña tres respuestas cada vez y eliges |
| «Repasa mis conversaciones anteriores» | Propone reglas a partir de lo que repites |
| «Enséñame algunas buenas reglas» | Te da ideas |
| «Aprende de mí» | Propone una regla cuando vuelves a corregirle lo mismo. Apagado hasta que lo pidas |

Tus reglas están en `~/.config/how-i-like-it/me.md`, y puedes editarlas.

Las apps de Claude y ChatGPT no leen ese archivo. Di «dame mis reglas para la app» y pega el texto en sus ajustes. Si cambian tus reglas, vuelve a pegarlo.

## Quitar

Dile a tu agente: «quita how-i-like-it de todos mis agentes». Después:

```bash
npx skills remove how-i-like-it -g
```

Tu archivo se queda, por si vuelves.

## Estado

Primera versión, probada solo con personas inventadas. Todavía no está demostrado que dé mejores respuestas a personas reales. [Mira las pruebas](docs/tests.md).

[MIT](LICENSE) © Medra
