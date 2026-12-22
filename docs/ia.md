# PyPex y la IA

PyPex está pensado para que un agente de IA (Claude Code, Codex, OpenCode,
Cline, Antigravity…) te ayude a hacer un juego **sin adivinar**: puede consultar
las funciones que de verdad existen, revisar el proyecto y ver una captura del
resultado. Es opcional. PyPex no incluye ningún modelo, no pide claves y no
envía nada a ningún sitio.

> El servidor MCP y el `AGENTS.md` de los juegos nuevos llegan con la versión
> 0.14, que todavía no está en PyPI. Para probarlos ya, instala PyPex desde el
> repositorio: `pip install "git+https://github.com/epimient/pypex"`. Las skills,
> `llms.txt`, `doctor` y `run --headless` funcionan con la 0.13.

## Qué tiene cada pieza

| Pieza | Qué le da al agente | Desde |
| --- | --- | --- |
| [Servidor MCP](#el-servidor-mcp) `pypex mcp` | Consultar la API instalada, crear, revisar y ejecutar un juego y ver una captura | 0.14 |
| [Skills](#las-skills) | Cómo se trabaja con PyPex y cómo se diseña la interfaz de un juego | — |
| [`AGENTS.md`](#agentsmd-en-tu-juego) | Las reglas del proyecto, dentro de cada juego creado con `pypex new` | 0.14 |
| [`llms.txt`](#la-documentación-para-modelos) | La documentación en texto, sin menús ni diseño | — |
| [`doctor` y `run --headless`](#comprobar-sin-ventana) | Comprobar su trabajo sin ventana y siempre igual | 0.4 |
| [Errores que señalan tu línea](referencia-api.md#errores-frecuentes) | Dónde está el fallo y el nombre correcto | 0.4 |

## Cómo trabaja un agente con PyPex

Tú pides algo, por ejemplo: «haz que el personaje deje un rastro de chispas al
correr». El agente:

1. **Consulta** `api` con «partículas» y encuentra
   `px.graphics.new_particle_system` y sus métodos, tal como son en tu versión.
2. **Escribe** el cambio en `main.py`.
3. **Revisa** con `doctor`. Si se equivocó en un nombre o falta una imagen, el
   mensaje le dice la línea y cómo arreglarlo.
4. **Juega y mira**: `run` pulsa las teclas que le pida (por ejemplo, derecha
   dos segundos y salto) y devuelve la captura del final.
5. **Te avisa** de lo que no puede comprobar: cómo se siente al jugar, el sonido
   y el mando. Eso lo pruebas tú.

## El servidor MCP

[MCP](https://modelcontextprotocol.io) es el protocolo con el que un agente usa
herramientas de otros programas. `pypex mcp` es un servidor local: lo abre tu
agente, habla con él por la terminal y se cierra con él. No abre puertos ni
necesita instalar nada más.

| Herramienta | Qué hace |
| --- | --- |
| `api` | Busca funciones por nombre o por palabras y devuelve su firma y su explicación, leídas del motor instalado. |
| `new` | Crea un juego mínimo, como `pypex new`. No toca una carpeta con archivos. |
| `doctor` | Revisa el proyecto y prueba que arranca, como `pypex doctor`. |
| `run` | Ejecuta el juego sin ventana durante unos fotogramas y devuelve lo que imprimió y una captura. Con `keys` pulsa teclas en fotogramas concretos, como `["right@1+120", "space@30"]`. |

### Conectarlo

Abre la terminal en la carpeta donde haces tus juegos, con el entorno virtual de
PyPex activado, y usa la línea de tu agente:

```bash
claude mcp add pypex -- pypex mcp            # Claude Code
codex mcp add pypex -- pypex mcp             # Codex
opencode mcp add pypex -- pypex mcp          # OpenCode
cline mcp add pypex --yes -- pypex mcp       # Cline
```

En otros clientes, añade esto a su archivo de configuración de MCP (en
Antigravity, `~/.gemini/config/mcp_config.json`):

```json
{
  "mcpServers": {
    "pypex": {
      "command": "/ruta/a/tu/entorno/bin/python",
      "args": ["-m", "pypex", "mcp", "/ruta/a/tus/juegos"]
    }
  }
}
```

Esta forma, con las rutas completas, es también la solución si el agente dice
que no encuentra `pypex`: suele abrirlo sin tu entorno virtual. En Windows el
Python del entorno está en `Scripts\python.exe`.

### Qué puede tocar

- Las herramientas solo aceptan juegos que estén **dentro de la carpeta** del
  servidor: la que indiques en `pypex mcp carpeta` o, si no, aquella en la que se
  abre.
- `doctor` y `run` **ejecutan el código del juego** con tus permisos, igual que
  si lo abrieras tú: el código sí puede salir de esa carpeta. No los uses con un
  juego descargado en el que no confíes.
- Las partidas y récords de esas ejecuciones van a una carpeta temporal: no
  cambian los tuyos.
- Cada ejecución se corta a los 90 segundos.

## Las skills

Una skill es una carpeta con instrucciones que el agente lee cuando le hacen
falta. PyPex publica dos:

| Skill | Para qué | Descarga |
| --- | --- | --- |
| [`pypex`](../skills/pypex/SKILL.md) | Crear, cambiar, depurar y comprobar un juego: el contrato, qué módulo usar y los fallos habituales. | [pypex.zip](https://epimient.github.io/pypex/skills/pypex.zip) |
| [`pypex-ux-ui`](../skills/pypex-ux-ui/SKILL.md) | Diseñar y revisar marcadores, menús, pausa, controles y accesibilidad. Con ella se rehicieron las pantallas de los ocho juegos de ejemplo. | [pypex-ux-ui.zip](https://epimient.github.io/pypex/skills/pypex-ux-ui.zip) |

Descomprime la carpeta donde tu agente busca sus skills:

| Agente | En tu usuario | Solo en un proyecto |
| --- | --- | --- |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Codex, OpenCode, Cline y Freebuff | `~/.agents/skills/` | `.agents/skills/` |
| Antigravity | `~/.gemini/config/skills/` | `.agents/skills/` |

Después pídelo con tus palabras («revisa el menú de mi juego») o nombra la skill.
Son texto que puedes leer entero antes de instalarlas; `pypex-ux-ui` incluye
además un comprobador en Python que solo se ejecuta si se lo pides.

## `AGENTS.md` en tu juego

Desde 0.14, `pypex new` añade un `AGENTS.md` al juego: la forma de un juego de
PyPex, qué no hay que hacer y cómo comprobar cada cambio. Muchos agentes lo leen
solos al abrir la carpeta. Es tuyo: añade las reglas de tu juego o bórralo.

¿Tu juego es anterior? Copia
[el de la plantilla](../src/pypex/plantilla/AGENTS.md).

Para trabajar en el propio motor, las reglas están en el
[`AGENTS.md` del repositorio](../AGENTS.md).

## La documentación para modelos

- [`llms.txt`](https://epimient.github.io/pypex/llms.txt): el índice, con una
  línea por página y enlaces a cada una en Markdown.
- [`llms-full.txt`](https://epimient.github.io/pypex/llms-full.txt): inicio
  rápido, escenas, física y la referencia completa en un solo archivo, para
  pegarlo en un chat que no tenga herramientas.

Se crean a la vez que esta web a partir de los mismos documentos, así que dicen lo
mismo.

## Comprobar sin ventana

Sin MCP, un agente con acceso a la terminal tiene lo mismo con dos órdenes:

```bash
pypex doctor mi_juego
pypex run mi_juego --headless --frames 60 --seed 1 --screenshot captura.png
```

`--headless` usa siempre el mismo `dt` y `--seed` fija el azar: la misma orden da
la misma imagen, y así se puede comparar el antes y el después.
Para jugar sin ventana, `--press tecla@N+M` pulsa una tecla en el fotograma `N`
durante `M` fotogramas (desde 0.14):

```bash
pypex run mi_juego --headless --frames 150 --press right@1+120 --press space@30 --screenshot fin.png
```

[Todas las opciones](referencia-api.md#pypex-run).

## Lo que todavía no hace

- **Juega a ciegas.** Con `keys` (o `--press`) pulsa teclas en fotogramas fijados
  de antemano, pero no reacciona a lo que pasa: no esquiva lo que no esperaba.
  No simula ratón, mando ni texto escrito.
- **No oye ni siente.** Sin ventana no hay sonido, mando ni ritmo real.
- **No dibuja ni compone.** El motor no genera imágenes ni música. Si usas otra
  herramienta para eso, comprueba su licencia y anota de dónde sale cada recurso.
- **No decide por ti.** Un agente se equivoca con seguridad: lee el cambio y
  juega antes de darlo por bueno.
