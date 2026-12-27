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
  <img src="assets/cover/cover-animated.svg" alt="Una persona dice: «Keep it short». El primer agente contesta: «Got it». Los otros dos tienen debajo unas comillas, que significan lo mismo." width="100%">
</picture>

**Di una vez cómo te gusta que te respondan y lo sabrán todos tus agentes de código.**

[English](README.md)

## Antes y después

Le dijiste a Claude Code, una vez: *no me pongas listas, a partir de ahora escribemelo en frases*

Guardó una línea en tu archivo: **`No me pongas listas: escríbeme en frases.`**

Más tarde le preguntas a Codex, otro agente, qué documentos necesitas para vender tu coche:

| Sin esa línea | Con ella |
|---|---|
| Depende del país. **Si estás en España**, para vender tu coche normalmente necesitas:<br>• **DNI, NIE o pasaporte** del vendedor y del comprador.<br>• **Permiso de circulación** y **tarjeta ITV**…<br>*y tres más* | Si estás en España, prepara el **permiso de circulación**, la **tarjeta ITV** y un **contrato de compraventa** firmado por ti y el comprador en todas sus páginas… |

Respuestas reales del 27 de diciembre de 2026, cortadas donde pone «…». [Las conversaciones enteras](docs/examples/README.md).

## Instalar

Necesitas git y Node 18 o posterior. Esto la pone en todos los agentes que tengas:

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs
```

Para quitarla y conservar tu archivo: `node install.mjs uninstall`. Tu archivo es `~/.config/how-i-like-it/me.md`, y puedes cambiar o borrar cualquier línea.

## Qué se sabe

Es una primera versión, medida solo con personas y preguntas inventadas. **Todavía no está demostrado que dé mejores respuestas.**

- **Guarda lo que le dices:** 20 de 20 correcciones claras con Claude Sonnet y 20 de 20 con Claude Haiku.
- **Los agentes lo cumplen la mayoría de las veces, no siempre:** Codex en 27 de 28 respuestas, Sonnet en 23 de 28 y Haiku en 46 de 56.
- **La hemos visto funcionar** en Claude Code, Codex, OpenCode y Grok. Gemini CLI y Copilot CLI no se han probado.

## Más

[Cómo se prueba](docs/tests.md) · [Por qué existe](docs/product.md) · [Cómo funciona](docs/design.md) · [Decisiones](docs/DECISIONS.md) · [Roadmap](ROADMAP.md)

## Licencia

[MIT](LICENSE).
