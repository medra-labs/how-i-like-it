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

How I Like It es una skill en su primera versión. Todavía no está demostrado que dé mejores respuestas, así que no cuentes con ella aún.

## La idea

Los agentes contestan igual a todo el mundo. Hay quien quiere el archivo primero y un solo paso siguiente, y hay quien quiere saber por qué. Esta skill guarda cómo te gusta que te traten en un solo archivo que puedes leer y editar. Cuando dices cómo lo quieres a partir de ahora, guarda una línea y te lo dice. Cuando solo reaccionas, espera a que vuelva a pasar y te propone una línea. Puedes cambiar o borrar cualquiera. El mismo archivo sirve en todos tus proyectos y agentes.

Hemos visto funcionar una regla guardada en Claude Code, Codex, OpenCode y Grok. Gemini CLI y Copilot CLI están escritos según su documentación y no se han probado.

## Cómo se ve

Una persona corrige a Claude Code, y Codex contesta distinto en una conversación nueva:

> **Tú, a Claude Code:** no me pongas listas, a partir de ahora escribemelo en frases
>
> **Línea guardada en tu archivo:** No me pongas listas: escríbeme en frases.
>
> **Tú, a Codex:** que documentos necesito para vender mi coche?

| Codex, sin la corrección | Codex, después de corregir a Claude Code |
|---|---|
| Depende del país. **Si estás en España**, para vender tu coche normalmente necesitas:<br>• **DNI, NIE o pasaporte** del vendedor y del comprador.<br>• **Permiso de circulación** y **tarjeta ITV**…<br>• **Contrato de compraventa** firmado por ambos…<br>*y dos más* | Si estás en España, prepara el **permiso de circulación**, la **tarjeta ITV** y un **contrato de compraventa** firmado por ti y el comprador en todas sus páginas. En el contrato poned los datos de ambos, los del coche, el precio y la fecha y hora de entrega… |

Son respuestas reales, cortadas donde pone «…». Aquí están las [conversaciones enteras](docs/examples/README.md). Los agentes no cumplen siempre todas las reglas: Claude Haiku, por ejemplo, no hace caso a «sin negritas». [Qué se ha medido](docs/tests.md).

## Pruébala

Necesita Node 18 o posterior. Desde una copia de este repositorio:

```bash
node install.mjs                  # la pone en todos los agentes que tengas
node install.mjs uninstall        # la quita y conserva tu archivo
node install.mjs uninstall --all  # la quita y borra también tu archivo
```

## Sigue leyendo

- [Cómo se prueba](docs/tests.md): qué se ha comparado, qué salió mal y cómo repetirlo.
- [El producto](docs/product.md): el problema, lo que ya existe y la duda principal.
- [Diseño](docs/design.md): las piezas y qué funciona en cada agente.
- [Decisiones](docs/DECISIONS.md): qué está decidido y qué sigue abierto.
- [Roadmap](ROADMAP.md): qué viene después.

## Licencia

[MIT](LICENSE).
