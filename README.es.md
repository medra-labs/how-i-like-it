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

## Cómo se ve

**1.** Le preguntas a Claude Code qué necesitas para montar un acuario. Te contesta con una lista larga:

> **Equipo**
> - **Acuario con tapa y mueble o base firme.** Un litro de agua pesa un kilo, así que la base tiene que aguantar todo ese peso.
> - **Filtro.** Mueve el agua y alberga las bacterias que eliminan los residuos de los peces. …

**2.** Le dices: *no me pongas listas, a partir de ahora escribemelo en frases*

**3.** Se guarda una línea en tu archivo: **`No me pongas listas: escríbeme en frases.`**

**4.** Más tarde le preguntas a Codex, otro agente, qué documentos necesitas para vender tu coche:

| Codex, si no hubieras dicho nada | Codex, después de lo que le dijiste a Claude Code |
|---|---|
| Depende del país. **Si estás en España**, para vender tu coche normalmente necesitas:<br>• **DNI, NIE o pasaporte** del vendedor y del comprador.<br>• **Permiso de circulación** y **tarjeta ITV**…<br>• **Contrato de compraventa** firmado por ambos…<br>*y dos más* | Si estás en España, prepara el **permiso de circulación**, la **tarjeta ITV** y un **contrato de compraventa** firmado por ti y el comprador en todas sus páginas. En el contrato poned los datos de ambos, los del coche, el precio y la fecha y hora de entrega… |

Respuestas reales del 27 de diciembre de 2026, cortadas donde pone «…»: [las conversaciones enteras y la prueba de la que salen](docs/examples/README.md).

## La idea

Los agentes contestan igual a todo el mundo. Hay quien quiere el archivo primero y un solo paso siguiente, y hay quien quiere saber por qué. Esta skill guarda cómo te gusta que te traten en un solo archivo que puedes leer y editar. Cuando dices cómo lo quieres a partir de ahora, guarda una línea y te lo dice. Cuando solo reaccionas, espera a que vuelva a pasar y te propone una línea. Puedes cambiar o borrar cualquiera. El mismo archivo sirve en todos tus proyectos y agentes.

## Pruébala

Necesita git y Node 18 o posterior.

```bash
git clone https://github.com/medra-labs/how-i-like-it.git
cd how-i-like-it
node install.mjs                  # la pone en todos los agentes que tengas
```

Para quitarla:

```bash
node install.mjs uninstall        # la quita y conserva tu archivo
node install.mjs uninstall --all  # la quita y borra también tu archivo
```

## Qué se sabe y qué falta

Es una primera versión. Todavía no está demostrado que dé mejores respuestas, así que no cuentes con ella aún. Todo esto se ha medido con personas y preguntas inventadas, y [aquí está cómo](docs/tests.md).

- **Guarda lo que le dices.** Claude Sonnet y Claude Haiku guardaron 20 de 20 correcciones claras cada uno.
- **Los agentes no siempre lo cumplen.** En conversaciones nuevas, Codex cumplió la regla en 27 de 28 respuestas, Sonnet en 23 de 28 y Haiku en 46 de 56. Haiku no hace caso a «sin negritas».
- **Dónde funciona:** hemos visto funcionar una regla guardada en Claude Code, Codex, OpenCode y Grok. Gemini CLI y Copilot CLI están escritos según su documentación y no se han probado.
- **Falta:** gente. Nadie ha comparado aún las respuestas, solo programas y modelos.

## Sigue leyendo

- [Cómo se prueba](docs/tests.md): qué se ha comparado, qué salió mal y cómo repetirlo.
- [El producto](docs/product.md): el problema, lo que ya existe y la duda principal.
- [Diseño](docs/design.md): las piezas y qué funciona en cada agente.
- [Decisiones](docs/DECISIONS.md): qué está decidido y qué sigue abierto.
- [Roadmap](ROADMAP.md): qué viene después.

## Licencia

[MIT](LICENSE).
