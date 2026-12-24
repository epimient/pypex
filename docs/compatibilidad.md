# Compatibilidad verificada

Registro de sistemas, versiones y comprobaciones reales de cada versión; la más
reciente, 0.15.0, en [su sección](#0150-24122026).
Una casilla solo se marca cuando existe una ejecución reproducible; el resto
queda como pendiente explícito.

## 0.15.0 (24/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Pruebas automáticas | 783 pasan y 4 se omiten en Linux (Python 3.12.3, pygame-ce 2.5.8); la integración continua de `f6918ce` pasó en Linux y Windows con Python 3.10 a 3.14. |
| Repetición de teclas, puntero y cursor con imagen (D-084, D-085) | Probados con las funciones de pygame sustituidas: las pruebas comprueban qué se pide al sistema, no que el sistema lo haga. |
| Partículas (D-086) | Pruebas de tamaño, color, giro, freno y `rate`; captura sin pantalla de humo, fuego y chispas revisada a ojo; la prueba de rendimiento sigue por debajo de su límite. |
| Auditoría | Los cuatro hallazgos de [la segunda auditoría](auditorias/2026-12-24.md) (A-7 a A-10) están corregidos. |
| Guardianes | Partida completa sin pantalla entre dos máquinas, palanca en los menús y revancha con eventos simulados. El autor jugó la versión anterior con teclado el 23/12/2026. |
| Instalación limpia | Python 3.12.3, wheel 0.15.0 construido con `uv build` (`twine check` aprobado): `pypex version` da 0.15.0 con pygame-ce 2.5.9, que la suite no había usado; `pypex doctor` sin avisos en Guardianes, Invasores y Fortín, y Guardianes corre 120 fotogramas con `--headless`. |
| **Pendiente** | Windows a mano; repetición de teclas, `set_position` y cursor con imagen con una ventana real; Guardianes y Fortín con un mando real. |

## 0.14.0 (22/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Pruebas automáticas | 733 pasan y 4 se omiten en Linux (Python 3.12.3, pygame-ce 2.5.8); la integración continua de `8593298` pasó en Linux y Windows con Python 3.10 a 3.14. |
| Servidor MCP (D-082) | El cliente oficial de MCP para Python (SDK 2.4.0) conecta y usa las cuatro herramientas. Sin probar desde Claude Code, Codex, OpenCode, Cline ni Antigravity. |
| Teclas simuladas (D-083) | Noche de titanes llega a elegir titán con `--press`. |
| Auditoría | Los seis hallazgos de [la auditoría](auditorias/2026-12-21.md) están corregidos. Las capturas de 14 juegos y ejemplos salen idénticas píxel a píxel antes y después de los arreglos (`terreno` cambia en cada partida). |
| **Pendiente** | Windows a mano; los nombres reservados de Windows solo se han comprobado en la integración continua. |

## 0.13.0 (20/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Pruebas automáticas | 691 pasan y 4 se omiten en Linux (Python 3.12.3, pygame-ce 2.5.8); la integración continua de 0.13 pasó en Linux y Windows con Python 3.10 a 3.14. |
| PyPI | Wheel y sdist 0.13.0 publicados el 20/12/2026; sus SHA-256 coinciden con los paquetes construidos desde `v0.13.0` (ver bitácora). |
| Tono en tiempo real (D-077) | El autor oyó el motor de Polvareda el 20/12/2026. |
| Prototipo web (D-078, aplazado por D-081) | En Chrome sin ventana, Invasores se jugó y The Blood Hunt mostró su portada a 60 FPS. Un programa mínimo de pymunk se colgó con pygbag 0.9.1 a 0.9.3. Estas pruebas son históricas; la 0.13 no incluye `--web`. |
| **Pendiente** | Windows a mano; revisar si una futura versión de pygbag permite retomar la web. |

## 0.12.0 (20/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Instalación limpia con `[export,physics]` | Python 3.14.7, wheel construido desde el commit de la etiqueta `v0.12.0` (`twine check` aprobado): `pypex version` da 0.12.0; Polvareda pasa `pypex doctor` sin errores y corre 300 fotogramas con `--headless`, como el paso 4 de su tutorial; `pypex export` la exporta (58 MB) y el ejecutable sigue vivo a los 5 s con `env -i`. |
| Instalación limpia sin extras | Python 3.10.21: `pypex new` y `pypex run --headless` funcionan; `px.physics` dice cómo instalar pymunk. |
| Versión en GitHub | [`v0.12.0`](https://github.com/epimient/pypex/releases/tag/v0.12.0) con los ocho juegos exportados para Linux y Windows (16 zip), que adjuntó la integración continua. |
| Pruebas automáticas | 673 pasan y 4 se omiten en Linux (Python 3.12.3); la integración continua repite en Linux y Windows con Python 3.10 a 3.14. |
| Muelles y motores (D-075) | Pruebas con pymunk 7.4.0: un muelle oscila a su frecuencia con masas de 0,1 a 50 por píxel², cede lo calculado y no se pasa con `damping=1`; el motor alcanza su velocidad y respeta su fuerza máxima. |
| Polvareda | 32 pruebas; pilotos automáticos terminan los tres circuitos con fotogramas de 1/30, 1/60 y 1/144 s. Con cuatro motos, 0,53 ms de `update` y 2,05 ms de dibujo por fotograma. |
| Polvareda a mano | El autor la jugó el 20/12/2026, ya con el salto y el control en el aire, y no informó de ningún problema. |
| **Pendiente** | **Polvareda con un mando real**, y a mano en Windows (P10-08). |

## 0.11.0 (20/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Instalación limpia con `[export,physics]` | Python 3.14.7, wheel construido desde el commit de la etiqueta `v0.11.0` (`twine check` aprobado): `pypex version` da 0.11.0; Luciérnaga pasa `pypex doctor` sin errores, corre 300 fotogramas con `--headless` y `pypex export` la exporta (58 MB); el ejecutable sigue vivo a los 5 s con `env -i`. |
| Instalación limpia sin extras | Python 3.10.21: `pypex new` y `pypex run --headless` funcionan; `px.physics` dice cómo instalar pymunk. |
| Versión en GitHub | [`v0.11.0`](https://github.com/epimient/pypex/releases/tag/v0.11.0) con los siete juegos exportados para Linux y Windows, que adjuntó la integración continua. |
| Pruebas automáticas | 597 pasan y 4 se omiten en Linux (Python 3.12.3); la integración continua repite en Linux y Windows con Python 3.10 a 3.14. |
| `px.physics` (D-072) | 18 pruebas con pymunk 7.4.0: rebotes, pilas, choques, sensores, rayos, bisagras, cuerdas y errores. 300 cuerpos, 0,83 ms por fotograma (mediana, sin dibujo). |
| `pypex export` con `uuid`, `ctypes`, `sqlite3` y `decimal` | La integración continua exporta un juego que los importa en Linux y Windows, y arranca sin Python. |
| Luciérnaga | 18 pruebas; un jugador automático juega 150 partidas, con fotogramas de 7 a 50 ms, sin que la bola salga de la mesa. Con tres luciérnagas, 3,5 ms de dibujo por fotograma. |
| Luciérnaga a mano | El autor la jugó el 20/12/2026, sin mando: todo bien. |
| **Pendiente** | **Luciérnaga con un mando real**, y a mano en Windows (P10-08). |

## 0.10.0 (18/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Instalación limpia con `[export]` | Python 3.14.7, wheel construido desde la etiqueta `v0.10.0` (`twine check` aprobado): `pypex version` da 0.10.0; The Blood Hunt pasa `pypex doctor` (solo el aviso de no tener pantalla), sigue vivo a los 8 s con `pypex run --headless` y `pypex export` lo exporta (58 MB); el ejecutable sigue vivo a los 4 s con `env -i`. |
| Pruebas automáticas | 520 pasan y 3 se omiten en Linux (Python 3.12.3); la integración continua repite en Linux y Windows con Python 3.10 a 3.14. |
| `px.gamepad.vibrate` (D-064) | Pruebas automáticas con un mando simulado: los dos motores reciben la fuerza y la duración, `False` sin mando o sin motores, 0 la para. |
| **Pendiente** | **Vibración con un mando real.** Abrir `pypex run examples/mandos`, pulsar B y anotar el mando y si dice «vibra» o «no puede vibrar» (el Rock Candy de Switch puede no tener motores). Si vibra, jugar Noche de titanes con mando y comprobar que vibra al recibir un golpe fuerte o una explosión y, más fuerte, al perder una vida, y que el mando de la otra persona no vibra. Probar también, si hay, un mando de Xbox o PlayStation. |
| The Blood Hunt | 20 pruebas automáticas (reglas, Salón, cacería, pausa, muerte y guardado, mejoras, animaciones, pantalla completa y mando simulado); `pypex doctor` sin avisos; un jugador automático aguanta 120 s con 250 bajas a 0,18 ms de update y 5,2 ms de dibujo por fotograma; 150 criaturas a la vez, 7,1 ms de dibujo. Linux, Python 3.12.3, pygame-ce 2.5.8. El autor lo jugó en Linux con teclado y ratón. |
| **Pendiente** | **The Blood Hunt con mando real y en pantalla completa real:** recorrer los menús con la cruceta y con la palanca, jugar una cacería apuntando con la palanca derecha y sin tocarla, y alternar `F11` en un monitor. También en Windows. |

## 0.9.1 (17/12/2026)

Solo cambia Noche de titanes; el motor es el de 0.9.0.

| Comprobación | Resultado |
| --- | --- |
| Pruebas automáticas | Local: Ubuntu 24.04, Python 3.12.3, 456 pasan y 3 omitidas. Integración continua en Linux y Windows con Python 3.10 a 3.14. |
| Paquete | Wheel y sdist construidos desde `git archive` de la etiqueta `v0.9.1` con `pyproject-build`; `twine check` aprobado. SHA-256: wheel `5dd682dd…`, sdist `0b1eab34…`. |
| Instalación limpia con `[export]` | Python 3.14.7: `pypex version` da 0.9.1; Noche de titanes pasa `pypex doctor`, sigue vivo a los 8 s con `pypex run --headless` y `pypex export` lo exporta; el ejecutable sigue vivo a los 4 s con `env -i`. |
| Noche de titanes a mano | El autor lo jugó en Linux con las arenas, el marcador, los efectos de golpe y la presentación del poder. |
| **Pendiente** | Subida a PyPI (la hace el autor); Windows a mano (P10-08); recorrer los menús nuevos con mando. |

## 0.9.0 (16/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Pruebas automáticas | Local: Ubuntu 24.04, Python 3.12.3, 448 pasan y 3 omitidas. Integración continua en Linux y Windows con Python 3.10 a 3.14. |
| Paquete | Wheel y sdist construidos desde `git archive` de la etiqueta `v0.9.0` con `pyproject-build`; `twine check` aprobado. |
| Instalación limpia con `[export]` | Python 3.14.7: `pypex version` da 0.9.0; `pypex new` y `pypex run --headless` funcionan; Noche de titanes pasa `pypex doctor` (solo el aviso de no tener pantalla), corre con `--headless` y `pypex export` lo exporta; el ejecutable sigue vivo a los 4 s con `env -i`. |
| Noche de titanes a mano | El autor lo jugó en Linux con teclado y con un mando PDP Rock Candy de Switch: menús, pelea, objetos y los cuatro titanes con sus poderes funcionan. |
| Instalación desde PyPI | `pypex-engine[export]==0.9.0` en un entorno limpio de Linux (Python 3.14.7): `pypex version` da 0.9.0; `new`, `run --headless` y `export` de Noche de titanes funcionan (el ejecutable sigue vivo a los 4 s con `env -i`). El wheel y el sdist de PyPI son idénticos a los construidos (mismo SHA-256). |
| Versión en GitHub | `v0.9.0` con el wheel, el sdist y los cinco juegos exportados para Linux y Windows, que adjuntó la integración continua. |
| **Pendiente** | Windows a mano (P10-08), también los zip de Windows de los juegos; monitores HiDPI. |

## 0.8.0 (16/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Pruebas automáticas | Local: Ubuntu 24.04, Python 3.12.3, 393 pasan y 3 omitidas (con pymunk instalado). Integración continua en Linux y Windows con Python 3.10 a 3.14, con el extra `[physics]`. |
| Paquete | Wheel y sdist construidos desde `git archive` de la etiqueta `v0.8.0`; `twine check` aprobado; el wheel lleva los cuatro textos de licencia nuevos (pymunk, Chipmunk2D, cffi, libffi) y el extra `physics` (`pymunk<8,>=7.4`). |
| Instalación limpia sin extras | `pypex version` da 0.8.0; `pypex new` y `pypex run --headless` funcionan; pymunk no se instala. |
| Instalación limpia con `[physics,export]` | pymunk 7.4.0; Derribo corre con `--headless`; `pypex export` lo exporta con los avisos de pymunk y cffi, y el ejecutable sigue vivo a los 4 s con `env -i`. La integración continua exporta `examples/fisica` en Linux y Windows. |
| Instalación desde PyPI | `pip install "pypex-engine[physics,export]==0.8.0"` en un entorno limpio de Linux: `pypex version` da 0.8.0 y pymunk 7.4.0; `new`, `run --headless` y `export` de Derribo funcionan (el ejecutable sigue vivo a los 4 s con `env -i`). El wheel de PyPI es idéntico al construido (mismo SHA-256). |
| Ventana ampliada | Monitor de 1920×1080 (X11): Invasores, Brinco y Fortín se abren a 1280×960 con texto nítido y unos 60 FPS. El autor probó `F11` (pantalla completa con la ventana al doble) y se ve bien. |
| **Pendiente** | Derribo con mando real y el puntero de Fortín con mando, a mano; Windows a mano (P10-08); monitores HiDPI. |

## 0.7.0 (16/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Pruebas automáticas | Local: Ubuntu 24.04, Python 3.12.3, 355 pasan y 2 omitidas. Integración continua en Linux y Windows con Python 3.10 a 3.14 en cada push. |
| Paquete | Wheel y sdist construidos desde `git archive` del commit etiquetado `v0.7.0`; `twine check` aprobado. Instalado en un entorno limpio: `pypex version` da 0.7.0, `pypex new` y `pypex run --headless` funcionan. |
| `pypex export` | Con el wheel de 0.7.0 en un entorno limpio de Linux: el juego exportado arranca sin las variables del sistema (`env -i`) y sigue vivo a los 4 s, así que lleva el módulo de mandos de pygame. |
| Mando real | PDP Rock Candy Wired Controller for Nintendo Switch (USB, `0e6f:0187`) en Linux: botones, cruceta, palancas y gatillos correctos con `examples/mandos`. |
| **Pendiente** | Mando de Xbox o PlayStation; mandos y exportado en un Windows real (P10-08). |

## 0.6.0 (16/12/2026)

| Comprobación | Resultado |
| --- | --- |
| Pruebas automáticas | Linux (`ubuntu-latest`) y Windows (`windows-latest`) con Python 3.10 a 3.14: todas aprobadas en la integración continua de cada push a `main`. Local: Ubuntu 24.04, Python 3.12.3, 334 pasan y 2 omitidas. |
| `pypex export` | Integración continua en Linux y Windows: Invasores y el ejemplo de escenas se exportan, llevan sus licencias y el ejecutable sigue vivo a los 3 s sin las variables de Python. Local (Ubuntu 24.04): Invasores, Brinco, Fortín y escenas arrancan en un entorno limpio (`env -i`). |
| Instalación desde PyPI | `pip install "pypex-engine[export]==0.6.0"` en un entorno limpio de Linux: `pypex version`, `pypex new` y `pypex export` funcionan. |
| **Pendiente** | Jugar un juego exportado en un PC con Windows real, con pantalla y sonido (P10-08). macOS no está incluido en 1.0 (D-047). |

## Matriz (0.1 y 0.2)

| Componente | Valor |
| --- | --- |
| Sistema operativo | Linux · Ubuntu 24.04 · kernel `7.0.0-44-generic` · `x86_64` |
| Python | 3.12.3 |
| Pygame | `pygame-ce 2.5.8` (SDL 2.32.10), wheel `cp312 manylinux_x86_64` |
| Paquete | `pypex-engine 0.5.0` instalado en modo editable, wheel y sdist |
| Fecha de la evidencia | 12 de diciembre de 2026 |

Dependencia declarada: `pygame-ce>=2.5.8,<2.6` y `requires-python>=3.10`
(decisión D-010). `pygame-ce` es LGPL-2.1-or-later y se usa como dependencia,
sin incluirla en el paquete del motor (MPL-2.0, D-040).

## Comprobaciones automáticas

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

- **Windows (13/12/2026, integración continua):** `windows-latest` con Python 3.10–3.14 → todas aprobadas (3.10 con 2 omitidas) tras corregir las rutas en los mensajes; ejecución 49085631582, commit `7e39635`. Primera evidencia en Windows de PyPex; falta la prueba manual con ventana, teclado y sonido reales.
- **Actual (13/12/2026, tras D-042):** 286 pruebas superadas en Linux con Python 3.12.3 (entorno del proyecto). Con el wheel `pypex_engine-0.5.0` instalado en entornos de `uv`: 3.11.13, 3.13.15 y 3.14.7 → 286 aprobadas; 3.10.21 → 284 aprobadas y 2 omitidas (la nota «En tu juego» usa `add_note`, de Python 3.11). pygame-ce 2.5.8 en todas.
- *13/12/2026, tras 0.5:* 285 pruebas.
- *13/12/2026, tras 0.4:* 271 pruebas superadas en Linux, sin
  pantalla real (`SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`), en unos 50 s.
  Incluyen el comando `pypex` en otro proceso (`python -m pypex`) y `--watch`.
- *12/12/2026, tras P02-08:* 153 pruebas superadas en Linux, sin
  pantalla real.
- *Registro anterior a D-022 (API de clases, ya retirada):* 79 pruebas superadas en `pytest 8.4.2`, sin pantalla real
  (`SDL_VIDEODRIVER=dummy`).
- *Anterior a D-022:* la suite cubría la cancelación de una transición pendiente al volver a pedir
  la escena activa, la desvinculación tras fallos en `start`, `update` y `stop`,
  y la conservación del error original cuando también falla el cierre (D-019).
- *También anterior a D-022 (la opción `--frames` ya no existe):* cuatro pruebas de `tests/test_invaders.py` cubrían reglas de puntuación,
  transición de inicio a partida, victoria y reinicio, movimiento, disparo
  único e invulnerabilidad. La ejecución
  `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m games.invaders.main --frames 3`
  terminó con código 0 en Linux.
- *Anterior a D-022:* construcción e instalación del wheel `pypex-0.0.0-py3-none-any.whl` en un
  entorno virtual limpio; importación y ejecución de un `Game` con sprite y
  texto cargados desde el ejemplo, correctas.

## Comprobaciones manuales

| Comprobación | Linux | Windows |
| --- | --- | --- |
| Instalación del paquete en entorno limpio | Hecha | Pendiente |
| Ejemplo `examples/minimal/main.py` abre y cierra sin error | Hecha: pantalla real, 60 fotogramas con tecla simulada, `Escape` cierra con código 0; captura revisada por el agente (12/12/2026) | Pendiente |
| Juego `games/invaders/main.py` inicia y cierra | Hecha: el usuario lo jugó y cerró (12/12/2026); además `tests/test_invaders.py` | Pendiente |
| Juego: inicio, victoria, resultado y reinicio | Verificado por prueba automatizada; el usuario confirmó que el juego funciona en su equipo (12/12/2026) | Pendiente |
| Confirmación visual de la ventana, la nave con sprite y la puntuación | Hecha: confirmada por el usuario con `.venv` (12/12/2026) | Pendiente |
| Sprite, texto y transparencia | Verificado por píxeles en pruebas automáticas y visto por el usuario en Invasores (12/12/2026) | Pendiente |
| Movimiento con flechas o `A`/`D` y cierre con `Escape` (entrada física) | Hecha: el usuario jugó con teclado real (12/12/2026); además, teclas simuladas sobre la pantalla real | Pendiente |
| Cierre con el botón de la ventana | Pendiente (la ruta `QUIT` tiene prueba automática) | Pendiente |
| Audio (0.2): carga, reproducción y modo silencioso | Verificado por pruebas con `SDL_AUDIODRIVER=dummy`; escucha real pendiente | Pendiente |
| Ratón (0.3): clics, botones y posición | Verificado por pruebas y con eventos publicados en la cola real de la ventana (`DISPLAY=:1`); ratón físico pendiente | Pendiente |
| Brinco (0.2): tres niveles, pantallas y reglas | Verificado por pruebas, bot con `dt` 1/60–0,1 y capturas revisadas por el agente; juego con teclado real pendiente | Pendiente |
| Fortín (0.3): dos mapas, pantallas, ratón y reglas | Verificado por pruebas, bot con `dt` 1/60–0,1 y capturas revisadas por el agente; **jugado por el usuario en Linux** el 12 de diciembre de 2026, con ratón real y sonido comprobado, sin fallos | Pendiente |
| Tutoriales (Invasores, Brinco y Fortín): cada paso arranca | Verificado por pruebas y en carpeta limpia; desde 0.4, `pypex doctor` pasa cada paso sin avisos | Pendiente |
| Comando `pypex` en el `PATH` tras `pip install -e .` (0.4) | Hecho: `.venv/bin/pypex` creado por la reinstalación (13/12/2026) | Pendiente: es lo que más cambia entre sistemas |
| `pypex run` con ventana real (0.4) | Hecho por el agente: Fortín con `--frames 150 --stats --screenshot`, ventana x11, 62 FPS, captura revisada (13/12/2026) | Pendiente |
| `pypex run --watch` con ventana real y un editor (0.4) | Probado sin pantalla (reinicio, error de sintaxis y recuperación); con ventana y editor reales, pendiente del usuario | Pendiente |
| Recorrido de la [guía de inicio rápido](inicio-rapido.md) por una persona (0.4) | Pendiente del usuario; los siete pasos están en `tests/test_recorrido.py` | Pendiente |
| Fortín organizado en escenas y ejemplo `examples/escenas` (0.5) | Verificado por pruebas (el bot gana los dos mapas) y capturas del título, la pausa y «mapa superado» revisadas por el agente; **probados por el usuario en Linux** con ventana real el 13 de diciembre de 2026, sin fallos | Pendiente |

```bash
# Ejemplo mínimo con ventana real
python examples/minimal/main.py

# Juego de referencia con ventana real
python games/invaders/main.py

# Sin pantalla: ejemplo y juego con eventos simulados (D-022 retiró --frames)
python -m pytest tests/test_example.py tests/test_invaders.py
```

## Versiones de Python no probadas

Solo se verificó Python 3.12.3. `pygame-ce 2.5.8` declara soporte para
3.10–3.15; las demás versiones quedan sin evidencia hasta que una tarea las
ejecute.

## Windows

No hay evidencia de Windows. El hito 0.0 no se considera cerrado en esa
plataforma hasta repetir la instalación, las pruebas y el ejemplo manual.
