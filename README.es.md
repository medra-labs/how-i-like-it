<h1>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/lockup-dark.svg">
    <img src="assets/logo/lockup.svg" alt="How I Like It by Medra" width="420">
  </picture>
</h1>

Una skill para agentes de código que aprende cómo te gusta que te respondan.

[English](README.md)

Hay una primera versión escrita, pero todavía no se ha comparado con otros estilos. No cuentes con ella aún.

## La idea

Los agentes contestan igual a todo el mundo. Hay quien quiere el archivo primero y un solo paso siguiente, y hay quien quiere saber por qué. Esta skill guarda cómo te gusta que te traten en un solo archivo que puedes leer y editar. Cuando corriges una respuesta, te propone una regla en una línea y tú la aceptas, la cambias o la borras. El mismo archivo sirve en todos tus proyectos y agentes.

Hemos visto funcionar una regla guardada en Claude Code, Codex, OpenCode y Grok. Gemini CLI y Copilot CLI están escritos según su documentación y no se han probado.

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
