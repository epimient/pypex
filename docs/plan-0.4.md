# Plan de trabajo para PyPex 0.4 — Herramientas de desarrollo

**Estado:** aprobado por el usuario el 13 de diciembre de 2026 («impleméntala»)
junto con el [diseño de las herramientas](diseno-herramientas.md) y las
propuestas de A-011 a A-014 (D-036, D-037). Todas las tareas están cerradas en
Linux; Windows sigue pendiente (P01-05).

**Antes de empezar a programar** conviene cerrar la verificación en Windows
de 0.1 a 0.3 (P01-05). En 0.4 es todavía más importante: un comando de
terminal (`pypex` en el `PATH`, rutas, procesos que se reinician con
`--watch`) es justo lo que más cambia entre Linux y Windows. La licencia
(P00-07) sigue bloqueando cualquier publicación.

## Objetivo

Según el [plan maestro](../PLAN_MAESTRO_PYPEX.md), 0.4 añade «CLI, plantilla
de proyecto, diagnóstico, perfilado y recarga de recursos donde sea viable».
Criterio de salida: **crear, ejecutar y diagnosticar un proyecto sigue una
guía y comandos estables**.

Se adapta el método de 0.2 y 0.3: en lugar de un juego, el caso de referencia
es **una persona haciendo su primer juego** (sección 3 del diseño). Lo que ese
recorrido no necesite no entra en 0.4. La evidencia de partida (sección 2 del
diseño) son cuatro errores de principiante que hoy no se explican bien y los
programas sueltos que hubo que escribir en 0.2 y 0.3 para sacar capturas sin
pantalla y medir tiempos.

## Lo que se espera añadir

| Pieza | Por qué | Forma prevista |
| --- | --- | --- |
| Comando `pypex` | Un punto de entrada estable para crear, ejecutar y revisar | `pypex new`, `pypex run`, `pypex doctor`, `pypex version`; también `python -m pypex` |
| Plantilla | Empezar con un juego que ya funciona | `pypex new carpeta`: `main.py`, una imagen y un `README.md` |
| Mensajes de error | Los cuatro errores de la sección 2 del diseño | Avisos y errores en español en `px.run()`, apuntando al archivo y la línea del juego |
| Diagnóstico | Saber qué falla antes de pedir ayuda | `pypex doctor`: entorno y proyecto, con código de salida |
| Ejecución sin pantalla | Capturas, pruebas e integración continua sin programas sueltos | `pypex run --headless --frames N --screenshot archivo --seed N` |
| Perfilado | «¿Por qué va lento?» | `--stats` (FPS y milisegundos en pantalla) y `--profile` (funciones del juego más lentas) |
| Recarga | Ver cada cambio sin cerrar y abrir a mano | `--watch`: reinicia el juego al guardar |

La API de juego no cambia: no hay módulos nuevos en `px.*` (tampoco
`px.timer`, ver la sección 7 del diseño).

## Tareas

| ID | Tarea y entrega | Depende de | Criterio de aceptación |
| --- | --- | --- | --- |
| P04-01 | Plan de 0.4. | P03-09 | Este documento, enlazado desde el README y el plan maestro, aprobado por el usuario. |
| P04-02 | Diseño del flujo de trabajo y de los comandos. | P04-01 | [`diseno-herramientas.md`](diseno-herramientas.md) aprobado; A-011 a A-014 resueltas y registradas como decisiones. |
| P04-03 | Comando `pypex` con `run` y `version`, y `python -m pypex`. | P04-02 | Instalar el paquete en un entorno limpio deja el comando disponible; `pypex run carpeta` y `python main.py` ejecutan igual los tres juegos; si `main.py` no llama a `px.run()`, se dice qué añadir. |
| P04-04 | Mensajes de error accionables en `px.run()` y en los recursos. | P04-02 | Los cuatro casos de la sección 2 del diseño dan el mensaje previsto, con archivo y línea del juego; ninguna excepción del juego se silencia; contrato actualizado. |
| P04-05 | Ejecución sin pantalla: `--headless`, `--frames`, `--screenshot`, `--seed`. | P04-03 | Los tres juegos arrancan y guardan una captura sin pantalla; dos ejecuciones con la misma semilla dan la misma imagen; al menos una prueba o un script de 0.2/0.3 se reescribe con esto para demostrarlo. |
| P04-06 | `pypex new` y la plantilla. | P04-03 | Crea un proyecto que funciona con `pypex run` y con `python main.py`; no sobrescribe una carpeta con archivos; imagen original generada por script. |
| P04-07 | `pypex doctor`. | P04-04, P04-05 | Revisa entorno y proyecto (sección 4 del diseño); detecta los errores de la sección 2 y los recursos que faltan, con sugerencias; código de salida 0 o 1; los tres juegos y la plantilla pasan sin avisos. |
| P04-08 | Perfilado: `--stats` y `--profile`. | P04-03 | La caja de `--stats` no se mueve con la cámara ni cambia lo que dibuja el juego; `--profile` lista solo funciones del juego; medido en Fortín. |
| P04-09 | Recarga: `--watch`. | P04-03 | Al guardar un `.py`, una imagen, un sonido o un mapa, el juego se reinicia una vez; un error al reiniciar se muestra y `--watch` sigue esperando el siguiente cambio en lugar de cerrarse. (P04-09b, recarga de imágenes sin reiniciar, solo si se aprueba en A-012.) |
| P04-10 | Guía de inicio rápido, referencia de los comandos y recorrido de referencia. | P04-03 a P04-09 | `docs/inicio-rapido.md` y una sección de comandos en la referencia; prueba automática que recorre los siete pasos de la sección 3 del diseño; recorrido manual con ventana real en Linux (Windows en P01-05). |

Orden previsto: P04-03 → P04-04 y P04-05 → P04-06 → P04-07 → P04-08 y P04-09 →
P04-10. P04-04 y P04-05 son independientes entre sí.

## Fuera de alcance en 0.4

Empaquetar juegos como ejecutables (1.0), Studio y editor visual (0.5),
depurador paso a paso, editor de mapas, publicar en PyPI (P00-07), recarga de
código en caliente, entrada simulada por línea de órdenes y `px.timer`, salvo
que el recorrido de referencia demuestre que hacen falta.

## Estado a 13 de diciembre de 2026

| ID | Estado | Evidencia |
| --- | --- | --- |
| P04-01 | Cerrada | Este documento, aprobado el 13/12/2026. |
| P04-02 | Cerrada | [`diseno-herramientas.md`](diseno-herramientas.md) aprobado; A-011 a A-014 resueltas en D-036 y D-037. |
| P04-03 | Cerrada en Linux | `src/pypex/cli.py`, `__main__.py` y `[project.scripts]`; `.venv/bin/pypex` tras reinstalar; los tres juegos con `pypex run` (`tests/test_cli.py`); aviso si falta `px.run()`. |
| P04-04 | Cerrada | `src/pypex/_hints.py` y cambios en `core`, `graphics` y `audio`; los cuatro casos en `tests/test_hints.py` y `tests/test_recorrido.py`; contrato, sección «Mensajes de error». |
| P04-05 | Cerrada | `--headless`, `--frames`, `--screenshot`, `--seed`; captura de los tres juegos y semilla repetible en `tests/test_cli.py`; `tests/test_tutorial.py::test_step1_opens_and_closes` reescrita con el comando. |
| P04-06 | Cerrada | `pypex new` y `src/pypex/plantilla/`; la imagen se dibuja al crear; funciona con `pypex run` y con `python main.py`; no sobrescribe. |
| P04-07 | Cerrada | `src/pypex/_doctor.py`; los tres juegos, el ejemplo mínimo, la plantilla y los 20 pasos de tutorial pasan sin avisos de proyecto; errores con lugar y arreglo. |
| P04-08 | Cerrada | `--stats` (`src/pypex/_stats.py`) y `--profile`; caja fija ante la cámara y sin cambiar el juego (prueba por píxeles); medido en Fortín con ventana real: 62 FPS, `draw` 4,5 ms. |
| P04-09 | Cerrada en Linux | `--watch`: reinicia una vez por guardado, muestra el error y sigue esperando (`tests/test_cli.py`). P04-09b no se hace (A-012). Con editor y ventana reales, pendiente del usuario. |
| P04-10 | Cerrada en Linux | [`inicio-rapido.md`](inicio-rapido.md), sección de comandos de la [referencia](referencia-api.md#el-comando-pypex) y `tests/test_recorrido.py`. Recorrido manual por una persona y Windows, pendientes. |
