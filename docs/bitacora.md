# Bitácora de PyPex

Registro cronológico del trabajo de los agentes: tareas, comandos, evidencia,
incidentes y decisiones. Es **append-only**: una entrada cerrada no se
reescribe; si algo cambia, se añade una entrada nueva que la sustituye.

Cada tarea cerrada deja aquí su entrada para que **otro agente pueda revisarla**
sin reconstruir el trabajo desde el código. La revisión también se registra.

## Plantilla de entrada

```text
## AAAA-MM-DD · Título (tarea o hito)
- Objetivo:
- Archivos:
- Comandos ejecutados:
- Resultado y evidencia:
- Incidentes y correcciones:
- Pendientes:
- Commit(s):
```

## Cómo se revisa una entrada

1. El revisor lee la entrada y comprueba que la tarea y el alcance declarados
   coinciden con `docs/plan-0.0-0.1.md`.
2. Repite al menos los comandos de prueba citados y contrasta el resultado.
3. Comprueba que los documentos afectados (contrato, decisiones, referencia)
   coinciden con la implementación.
4. Añade una entrada nueva con el veredicto: `aceptada`,
   `aceptada con observaciones` o `rechazada`, indicando qué evidencia revisó
   y qué falta. No edita la entrada original.

---

## 2026-12-12 · Estado inicial del repositorio

- **Objetivo:** leer la documentación disponible antes de tocar nada.
- **Archivos:** lectura de `pypex.md`, `PLAN_MAESTRO_PYPEX.md`, `README.md`,
  `CONTRIBUTING.md`, `AGENTS.md` y `docs/arquitectura.md`.
- **Incidente:** faltaban `docs/decisiones/README.md`,
  `docs/contratos-api-0.1.md` y `docs/plan-0.0-0.1.md`, enlazados desde README
  y AGENTS. Aparecieron a las 17:19, escritos por otro agente según indicación
  del usuario. No se duplicó su trabajo.
- **Evidencia del entorno:** Python 3.12.3, `venv` disponible, pygame sin
  instalar, Linux Ubuntu 24.04, kernel `7.0.0-44-generic`, `x86_64`.
- **Evidencia de dependencia:** `pygame-ce 2.5.8` con wheel
  `cp312 manylinux2014_x86_64`, `requires-python >=3.10`, licencia LGPL-2.1
  compatible con GPL-3.0-only.
- **Pendientes:** verificación en Windows.

## 2026-12-12 · Decisiones de API antes de codificar

- **Objetivo:** cerrar los huecos del contrato provisional sin inventar API.
- **Decisiones registradas (D-010 a D-014):** `pygame-ce` como dependencia;
  dibujo estilo LÖVE con `game.graphics` y `draw()` sin argumentos; posición
  `Vec2` propia; 60 FPS con `dt` limitado a 0.1 s; teclas por nombre o código
  entero sin `pygame.init()`.
- **Archivos:** `docs/decisiones/README.md`, `docs/contratos-api-0.1.md`.

## 2026-12-12 · P00-01 y P00-02: entorno reproducible y paquete

- **Objetivo:** paquete instalable con comandos reales.
- **Archivos:** `pyproject.toml`, `.gitignore`, `src/pypex/__init__.py`,
  `src/pypex/_pygame.py`.
- **Comandos y resultado:**
  - `python3 -m venv .venv` → entorno creado.
  - `.venv/bin/python -m pip install -e ".[dev]"` → `pygame-ce 2.5.8`,
    `pytest 8.4.2`, `pypex 0.0.0`.
  - `.venv/bin/python -m pip wheel --no-deps -w dist .` → wheel
    `pypex-0.0.0-py3-none-any.whl`.
  - Instalación del wheel en `/tmp/opencode/pypex-clean` e importación de
    `pypex` correcta.
- **Pendientes:** Windows.

## 2026-12-12 · P00-03 y P00-04: ciclo, escenas y entidades

- **Objetivo:** `Game`, `Scene`, `Entity`, `Input` y `Graphics` con el orden de
  callbacks del contrato.
- **Archivos:** `src/pypex/{core,scene,entity,input,graphics,vector}.py`,
  `tests/{conftest,test_lifecycle,test_entities,test_scenes,test_input,test_vector,test_graphics}.py`,
  `examples/minimal/main.py`.
- **Orden implementado:** eventos → input → `dt` → `Scene.update` →
  `Entity.update` → altas/bajas → transición de escena → limpiar → `Scene.draw`
  → `Entity.draw` → presentar → `stop` y cierre garantizado en `finally`.
- **Incidentes y correcciones:**
  1. El bucle no llamaba a `Entity.update`; lo detectó la prueba de orden y se
     corrigió. Las entidades retiradas durante `update` ya no se actualizan en
     ese frame.
  2. `pygame.key.key_code` avisaba por usarse sin `pygame.init()`; se sustituyó
     por un mapa propio de nombres de tecla (D-014).
  3. Una expectativa de prueba era incorrecta: `entity.start` sí ocurre al
     activar la escena. Se corrigió la prueba, no el motor.
  4. Al reactivar una escena sus entidades existentes no se reenganchaban; se
     corrigió y se registró D-015 con prueba.
- **Comandos y evidencia:**
  - `.venv/bin/python -m pytest` → **39 passed**.
  - `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy .venv/bin/python
    examples/minimal/main.py --frames 3` → código de salida 0.
  - Ejecución con ventana real durante 5 frames → sin error; **confirmación
    visual humana pendiente**.
- **Documentación:** contrato, decisiones (D-010 a D-015), plan (P00-01 a
  P00-04), `docs/compatibilidad.md`, README y CONTRIBUTING.
- **Commit(s):** `c4279ab`, `b27904e`.

## 2026-12-12 · Planificación de P00-05, P00-06 y P00-08

- **Objetivo:** cerrar 0.0 con semántica de LÖVE.
- **Decisiones previstas (aún no implementadas):**
  - D-016: raíz de recursos = directorio del script de entrada, con respaldo al
    directorio actual y `Game(..., root=...)` como escotilla explícita.
  - D-017: `graphics.new_sprite(path)` → `Sprite`;
    `graphics.new_font(path=None, size=16)` → `Font`; `set_font`, `print`.
    `Sprite(path)` deja de ser público.
  - D-018: acceso avanzado con `game.surface` (solo en `run`) y `game.pygame`,
    sin consumir eventos, presentar, cambiar ventana ni cerrar Pygame.
- **API prevista:** `new_sprite`, `draw`, `new_font`, `set_font`, `print`,
  `font.measure`.
- **Pruebas previstas:** PNG con alfa; recurso ausente con ruta y raíz; ruta
  absoluta; fuente por defecto y TTF; `measure`; `print`; error al cargar fuera
  de `run`; dibujo avanzado sobre `game.surface`.
- **Orden:** P00-06 → P00-05 → P00-08, un commit por tarea.

## 2026-12-12 · Bitácora obligatoria y regla de revisión

- **Objetivo:** que toda tarea deje evidencia revisable por otro agente.
- **Archivos:** `docs/bitacora.md` (nuevo), `AGENTS.md`, `CONTRIBUTING.md`.
- **Cambios:** nueva sección "Bitácora de trabajo" en AGENTS con formato,
  reglas append-only y flujo de revisión con veredicto; obligación de registrar
  la entrada en "Entrega de cada tarea"; enlace desde CONTRIBUTING.
- **Incidente:** el primer intento de guardar la bitácora en la ruta de planes
  del agente (`~/.opencode/plan`) falló porque esa ruta es un archivo de otro
  proyecto. Se decidió que la bitácora vive en el repositorio, junto a los
  demás documentos del proyecto.
- **Comandos y evidencia:** `python -m pytest` → **43 passed** (39 propias más
  4 aportadas en paralelo por otro agente; ver entrada siguiente).
- **Pendientes:** P00-05, P00-06, P00-08, P00-07, Windows y prueba manual de
  ventana y teclado.

## 2026-12-12 · Revisión de cambios concurrentes en el ciclo

- **Contexto:** mientras esta sesión estaba en modo plan, otro agente modificó
  `src/pypex/core.py`, `src/pypex/scene.py` y las pruebas del ciclo. El primer
  commit de la bitácora los incluyó por error mediante `git add -A`.
- **Cambios encontrados y conservados:**
  - Pedir de nuevo la escena activa cancela una transición pendiente.
  - Si un callback falla, el motor intenta cerrar la escena; si `stop` también
    falla, se conserva el error original y el de cierre queda como causa.
  - Un error en `stop` ya no impide desvincular la escena y sus entidades.
  - `_deactivate` cancela altas pendientes y limpia las colas.
- **Pruebas añadidas por ese trabajo:** cierre tras excepción, error en `stop`,
  error original preservado, fallo en `start` que cancela altas y cambio
  pendiente cancelado (4 pruebas nuevas y una ampliada).
- **Corrección de proceso:** se separó el commit de documentación del commit de
  código; ninguno oculta el trabajo del otro.
- **Evidencia:** `.venv/bin/python -m pytest` → **43 passed**.
- **Pendientes:** P00-05, P00-06, P00-08, P00-07, Windows.

## 2026-12-12 · Cierre del registro de bitácora

- **Objetivo:** fijar la evidencia final del registro y su historia.
- **Commits:** `1ab9d5c` (documentación y regla de bitácora) y `7a662ed`
  (endurecimiento del ciclo, trabajo concurrente separado).
- **Archivos:** `docs/bitacora.md`, `docs/compatibilidad.md`.
- **Evidencia final:** `.venv/bin/python -m pytest` → **43 passed**.
- **Estado:** árbol de trabajo limpio tras los commits.

## 2026-12-12 · P00-06: sprites, recursos, fuentes y texto

- **Objetivo:** cargar imágenes y fuentes desde la raíz del proyecto y dibujar
  sprites y texto, con semántica de LÖVE.
- **Archivos:** `src/pypex/graphics.py` (reescrito: `Sprite`, `Font`,
  `new_sprite`, `draw`, `new_font`, `set_font`, `print`, `_resolve`),
  `src/pypex/core.py` (raíz por defecto y `root=` explícito; `game.graphics`
  pasa de atributo anulable a propiedad que falla fuera de `run`),
  `src/pypex/__init__.py` exporta `Sprite` y `Font`, `tests/test_assets.py`
  (nuevo, 15 pruebas), `examples/minimal/main.py` (usa la propiedad
  `graphics`), `docs/decisiones/README.md`, `docs/contratos-api-0.1.md`,
  `docs/plan-0.0-0.1.md`, `docs/compatibilidad.md`, `README.md`.
- **Decisiones:** D-016 (raíz de recursos) y D-017 (cargadores estilo LÖVE).
  A-004 pasa a resueltas.
- **Contrato aplicado:** `Game(title, width, height, *, root=None)`;
  `graphics.new_sprite(path)` → `Sprite` con `.path`, `.width`, `.height`;
  `graphics.draw(sprite, x, y)`; `graphics.new_font(path=None, size=16)` →
  `Font`; `graphics.set_font`; `graphics.print`; `font.measure`. Error de
  recurso ausente con ruta pedida y raíz; ruta absoluta respetada; carga fuera
  de `run` con `RuntimeError`.
- **Incidentes y correcciones:** la fuente por defecto necesita el módulo de
  fuentes inicializado si alguien usa `Graphics` fuera de `Game`; `new_font`
  llama ahora a `pygame.font.init()`, que es idempotente. No se cambió ninguna
  expectativa de prueba.
- **Comandos y evidencia:**
  - `.venv/bin/python -m pytest` → **58 passed**.
  - `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy .venv/bin/python
    examples/minimal/main.py --frames 3` → código de salida 0.
  - Las pruebas de píxeles confirman sprite opaco, transparencia, ancla
    superior izquierda, texto con color activo y cambio de tamaño de fuente.
- **Pendientes:** revisión visual humana de sprite y texto; P00-05 (acceso
  avanzado), P00-08 (integración), P00-07 (licencia) y Windows.

## 2026-12-12 · Cierre de P00-06

- **Commit:** `1af0505` (sprites, fuentes, texto, raíz y documentación).
- **Evidencia final:** `.venv/bin/python -m pytest` → **58 passed**;
  ejemplo headless con `--frames 3` → código 0.
- **Observación de árbol:** `PLAN_MAESTRO_PYPEX.md` y `docs/arquitectura.md`
  tenían cambios de otro agente sin confirmar. No se incluyeron en este commit
  ni se revirtieron.
- **Pendientes:** revisión visual humana, P00-05, P00-08, P00-07 y Windows.

## 2026-12-12 · P00-05: acceso avanzado a Pygame

- **Objetivo:** cerrar A-003 con una vía de escape explícita que no ceda el
  bucle ni la ventana.
- **Archivos:** `src/pypex/core.py` (`game.surface` y `game.pygame`),
  `tests/test_advanced_access.py` (nuevo, 4 pruebas),
  `docs/decisiones/README.md`, `docs/contratos-api-0.1.md`,
  `docs/plan-0.0-0.1.md`, `docs/compatibilidad.md`, `README.md`.
- **Decisión:** D-018. A-003 pasa a resueltas.
- **Contrato aplicado:** `game.surface` solo durante `run`, con `RuntimeError`
  fuera; `game.pygame` siempre disponible. Prohibido consumir eventos,
  presentar, sustituir la ventana o cerrar Pygame.
- **Comandos y evidencia:**
  - `.venv/bin/python -m pytest` → **62 passed**.
  - Una entidad dibuja un círculo con `pygame.draw.circle(game.surface, ...)`;
    la prueba comprueba el píxel rojo sobre el lienzo limpio y que el bucle
    presenta el frame.
  - `game.surface` falla antes y después de `run`; durante `start` coincide con
    `pygame.display.get_surface()`.
- **Incidentes:** ninguno.
- **Pendientes:** P00-08 (integración y cierre), P00-07 (licencia), revisión
  visual humana y Windows.

## 2026-12-12 · Cierre de P00-05

- **Commit:** `b7ede92` (acceso avanzado, pruebas y documentación).
- **Evidencia final:** `.venv/bin/python -m pytest` → **62 passed**;
  ejemplo headless con `--frames 3` → código 0.
- **Pendientes:** P00-08, P00-07, revisión visual humana y Windows.

## 2026-12-12 · P00-08: ejemplo integrado y cierre del contrato 0.0

- **Objetivo:** cerrar 0.0 con un ejemplo real que use sprite y texto, un
  recurso propio documentado y el contrato sin secciones pendientes.
- **Archivos:** `examples/minimal/main.py` (nave con `Sprite`, puntuación con
  `Font` y `print`, raíz explícita), `examples/minimal/assets/player.png`
  (nuevo), `examples/minimal/assets/generate_player.py` (nuevo),
  `examples/minimal/assets/README.md` (nuevo), `tests/test_example.py`
  (nuevo), `docs/contratos-api-0.1.md`, `docs/decisiones/README.md`,
  `docs/plan-0.0-0.1.md`, `docs/compatibilidad.md`, `README.md`,
  `CONTRIBUTING.md`, `AGENTS.md`.
- **Recurso:** nave de 32×32 RGBA generada solo con primitivas de Pygame;
  origen y regeneración documentados en `assets/README.md`. Sin material de
  terceros. La licencia del recurso queda pendiente con la del repositorio
  (P00-07).
- **Contrato:** título sin “provisional”, miembros sin “propuesto”, estado
  validado en Linux y pendiente en Windows. Se actualizaron D-002, D-005,
  D-006, D-009 y D-011 para reflejar lo validado.
- **Comandos y evidencia:**
  - `.venv/bin/python -m pytest` → **63 passed** (incluye ejecutar el ejemplo
    en subproceso con `--frames 2`).
  - `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy .venv/bin/python
    examples/minimal/main.py --frames 3` → código 0.
  - `generate_player.py` escribe un PNG RGBA de 32×32; el píxel `(0, 0)` es
    transparente y el archivo se carga en el ejemplo.
- **Incidentes:** ninguno en el código. `PLAN_MAESTRO_PYPEX.md` y
  `docs/arquitectura.md` siguen teniendo cambios de otro agente que no se
  incluyen en este commit.
- **Pendientes:** revisión visual humana del ejemplo, entrada física y cierre
  con el botón de la ventana; P00-07 (licencia y permiso adicional); toda la
  verificación de Windows. El prototipo 0.0 no se declara publicado.

## 2026-12-12 · Cierre de P00-08 y del prototipo 0.0

- **Commit:** `538f5d5` (ejemplo integrado, recurso, contrato y pruebas).
- **Evidencia final:** `.venv/bin/python -m pytest` → **63 passed**;
  ejemplo headless con `--frames 3` → código 0.
- **Estado:** P00-01 a P00-06 y P00-08 cerradas en Linux. P00-07 (licencia)
  sigue abierta y bloquea publicación. Windows, revisión visual humana,
  entrada física y cierre con el botón de la ventana quedan pendientes.
- **Siguiente hito:** P01-01, diseño del juego de referencia.
- **Observación de árbol:** `PLAN_MAESTRO_PYPEX.md` y `docs/arquitectura.md`
  conservan cambios de otro agente, ajenos a esta tarea y no revertidos.

## 2026-12-12 · Verificación final del wheel 0.0

- **Objetivo:** comprobar que el paquete publicado desde `src/` incluye la API
  cerrada y funciona fuera del entorno de desarrollo.
- **Comandos:**
  - `.venv/bin/python -m pip wheel --no-deps -w dist .` → wheel
    `pypex-0.0.0-py3-none-any.whl` (14 307 bytes).
  - `python3 -m venv /tmp/opencode/pypex-clean2` e instalación del wheel.
  - Ejecución headless de un `Game` que carga `player.png`, crea una fuente y
    dibuja sprite y texto.
- **Evidencia:** el proceso terminó con código 0 e imprimió
  `wheel limpio: ejecuta sprite y texto`.
- **Pendientes:** Windows, P00-07 y revisión visual humana.

## 2026-12-12 · P00-07: borrador de licencia y permiso adicional

- **Objetivo:** redactar los textos de GPL-3.0-only y el permiso para juegos,
  plugins y herramientas, y documentar su alcance antes de publicar.
- **Archivos:** `LICENSE` (texto oficial de GPLv3, descargado de
  `https://www.gnu.org/licenses/gpl-3.0.txt`, 674 líneas, SHA-256
  `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986`),
  `LICENSE.exception` (nuevo), `docs/licencia.md` (nuevo), `README.md`,
  `CONTRIBUTING.md`, `docs/decisiones/README.md`, `docs/plan-0.0-0.1.md`,
  `pyproject.toml`, `examples/minimal/assets/README.md`.
- **Contenido del permiso:** excepción de la sección 7 de GPLv3 para combinar
  PyPex con un juego, plugin o herramienta bajo los términos que elija su
  autor; exige liberar el código de PyPex y sus modificaciones, conservar
  avisos, no relicenciar el motor y respetar las licencias de terceros.
  También cubre la incorporación de código y recursos de ejemplo a un trabajo
  propio, sin relicenciar los ejemplos tal como se distribuyen.
- **Estado:** **P00-07 no se cierra.** El texto es un borrador y no es
  asesoramiento jurídico. Falta revisión y adopción humana, incluir los textos
  en el wheel/sdist, declarar la licencia en los metadatos y añadir avisos a
  los archivos del motor.
- **Comandos y evidencia:** `curl` del texto oficial y `sha256sum`; `pytest`
  sin cambios de comportamiento. El wheel incluye `LICENSE` y
  `LICENSE.exception` en `dist-info/licenses/`; falta comprobar el sdist. La
  documentación enlaza el alcance y una lista de comprobación de publicación.
- **Incidentes:** ninguno. No se declara vigente el permiso ni se publica el
  paquete.
- **Pendientes:** revisión legal humana, metadatos y avisos, P00-07 cerrada,
  Windows y verificación visual.

## 2026-12-12 · Registro del borrador de licencia

- **Commit:** `eaf81a5` (GPLv3, permiso adicional, alcance y documentación).
- **Evidencia:** `pytest` → **63 passed**; wheel con `LICENSE` y
  `LICENSE.exception` en `dist-info/licenses/`.
- **Estado:** P00-07 sigue **abierta**; el texto no está adoptado. La revisión
  legal humana y los metadatos del paquete son el siguiente paso.
- **Árbol:** limpio tras el commit.

## 2026-12-12 · P01-01: diseño de Invasores de PyPex

- **Objetivo:** cerrar en una página las pantallas, controles, reglas,
  puntuación y recursos del juego de referencia 0.1.
- **Archivos:** `docs/diseno-space-invaders.md` (nuevo), `README.md`,
  `docs/decisiones/README.md`, `docs/plan-0.0-0.1.md`.
- **Decisión:** D-020 fija el alcance: 640×480, 3 vidas, 4×8 enemigos, una bala
  propia activa, sin audio, sin barreras y sin persistencia; recursos
  generados con Pygame.
- **Reglas destacadas:** formación que desciende 16 px y acelera un 5 % por
  enemigo; máximo 4 balas enemigas; 1 s de invulnerabilidad tras impacto;
  puntuación 40/30/20/10 por fila; derrota por vidas o línea de defensa;
  victoria al destruir los 32 enemigos.
- **Estructura prevista:** `games/invaders/` con `main.py`, `config.py`,
  `entities.py`, `scenes.py` y recursos propios; ejecución con
  `python -m games.invaders.main`.
- **Evidencia:** revisión de coherencia con el contrato y el plan; `pytest`
  sigue en **63 passed**. No se añadió código ni se crearon módulos vacíos.
- **Pendientes:** P01-02 (colisión rectangular), P01-03 (implementación),
  P01-04 (tutorial), P01-05 (plataformas), P00-07 y Windows.

## 2026-12-12 · P01-02: colisión rectangular

- **Objetivo:** exponer la colisión AABB que necesita el juego de referencia sin
  filtrar tipos de Pygame.
- **Archivos:** `src/pypex/rect.py` (nuevo), `src/pypex/__init__.py`,
  `tests/test_rect.py` (nuevo, 12 pruebas), `docs/contratos-api-0.1.md`,
  `docs/decisiones/README.md`, `docs/plan-0.0-0.1.md`,
  `docs/compatibilidad.md`, `README.md`, `CONTRIBUTING.md`.
- **Decisión:** D-021. API: `Rect(x, y, width, height)`, bordes
  `left/top/right/bottom`, `overlaps(other)`, `copy()` y `as_tuple()`.
  Coordenadas flotantes; `width` y `height` no negativos; bordes que se tocan o
  área cero no colisionan; otro tipo en `overlaps` produce `TypeError`.
- **Incidente y corrección:** la primera versión usaba solo desigualdades
  estrictas. La prueba de área cero falló porque un rectángulo de 0×0 situado
  dentro de otro cumplía las cuatro desigualdades. Se añadió la comprobación
  explícita de ancho o alto cero antes de comparar. La prueba se mantuvo.
- **Comandos y evidencia:** `.venv/bin/python -m pytest` → **75 passed**.
- **Pendientes:** P01-03 (implementación del juego), P01-04 (tutorial), P01-05
  (plataformas), P00-07 y Windows.

## 2026-12-12 · Registro de P01-01 y P01-02

- **Commit:** `6d87148` (diseño del juego y colisión rectangular).
- **Evidencia:** `.venv/bin/python -m pytest` → **75 passed**; ejemplo headless
  con `--frames 2` → código 0.
- **Estado:** P01-01 y P01-02 cerradas. P01-03 (implementación del juego),
  P01-04 (tutorial) y P01-05 (plataformas) quedan pendientes.
- **Observación:** D-020 excluye audio y barreras de 0.1; si se quieren, deben
  reabrir el alcance antes de implementar.

---

## Lecciones

1. Una prueba que contradice el contrato puede tener razón: revisar el bucle
   antes que la expectativa.
2. Toda corrección observable se registra con decisión, contrato y prueba en el
   mismo cambio.
3. No afirmar verificación visual, de teclado o de Windows sin evidencia.
4. La bitácora se escribe al cerrar cada tarea, no al final del proyecto.

## 2026-12-12 · Revisión documental del cierre de P00-03 (D-019)

- **Objetivo:** dejar verificables las correcciones del ciclo de vida y de las
  transiciones que se integraron en `7a662ed`, y contrastar todos los documentos
  Markdown con la implementación actual.
- **Código revisado:** `src/pypex/core.py`, `src/pypex/scene.py`,
  `tests/test_lifecycle.py` y `tests/test_scenes.py`. El código de estas
  correcciones ya estaba comprometido; esta entrada documenta su contrato.
- **Documentos actualizados en esta revisión:** `PLAN_MAESTRO_PYPEX.md`,
  `docs/arquitectura.md`, `docs/contratos-api-0.1.md`,
  `docs/decisiones/README.md`, `docs/plan-0.0-0.1.md` y
  `docs/compatibilidad.md`.
- **Contrato y decisión:** D-019. Pedir la escena activa cancela una transición
  pendiente. Un fallo en `start`, `update` o `stop` desvincula escena y
  entidades; las altas pendientes se cancelan. Si `stop` falla durante la
  recuperación de otro error, el error original se propaga y el de cierre
  queda encadenado como causa.
- **Revisión documental:** `README.md`, `AGENTS.md` y `CONTRIBUTING.md` ya
  enlazaban la bitácora y exigían evidencia por tarea; `pypex.md` se conservó
  como borrador histórico. Se actualizaron el diagrama y el texto de
  arquitectura para reflejar que `Input` y `Graphics` usan Pygame directamente,
  mientras `_pygame.Media` posee ventana, reloj, eventos y presentación.
- **Comandos y evidencia:** `.venv/bin/python -m pytest` → **58 passed** en
  Python 3.12.3/Linux; este resultado incluye pruebas nuevas de P00-06 que
  otro agente tenía en curso. Comprobación de enlaces relativos → 14 archivos
  Markdown, 0 enlaces rotos. `git diff --check` → sin errores.
- **Colaboración:** durante la revisión aparecieron cambios sin comprometer de
  P00-06 en `src/pypex/`, `examples/minimal/` y `tests/test_assets.py`; no se
  editaron esos archivos. La cifra de 58 describe la suite observada en ese
  momento y no cierra P00-06.
- **Pendientes:** prueba visual y de teclado en Linux, verificación en Windows,
  P00-05, P00-06, P00-07 y P00-08. Cambios documentales de esta entrada aún
  sin commit separado.
- **Veredicto de revisión de P00-03:** aceptada con observaciones; se
  verificó la lógica automatizada, pero la prueba física de ventana y entrada
  continúa pendiente.

## 2026-12-12 · Actualización tras el cierre concurrente de P00-06

- **Contexto:** P00-06 se cerró mientras se revisaba la documentación de
  P00-03. La referencia a P00-06 «en curso» en la entrada anterior describe
  el momento de aquella ejecución, no el estado final.
- **Commits observados:** `1af0505` integró P00-06 y los ajustes de contrato,
  decisiones, plan y compatibilidad hechos durante esta revisión; `01d08cb`
  registró su cierre y la entrada anterior de revisión. Los cambios de
  `PLAN_MAESTRO_PYPEX.md` y `docs/arquitectura.md` se mantienen separados.
- **Estado verificado:** P00-06 cerrada para el prototipo en Linux; 58 pruebas
  aprobadas. P00-05, P00-07, P00-08, prueba visual y Windows continúan
  pendientes.

## 2026-12-12 · Actualización del acceso avanzado durante la revisión documental

- **Contexto:** P00-05 se integró después de la evidencia de 58 pruebas de la
  revisión anterior. Por eso «P00-05 pendiente» en aquella entrada es un
  estado histórico.
- **Commit observado:** `b7ede92` implementó D-018: `game.surface` durante
  `run` y `game.pygame` como módulo real, con pruebas en
  `tests/test_advanced_access.py`.
- **Documento actualizado:** `docs/arquitectura.md` describe ahora esa vía de
  acceso y deja abierta solo su política de compatibilidad para 0.1.

## 2026-12-12 · Verificación final de la revisión documental

- **Commit de esta revisión:** `8e95dd2` actualizó el documento maestro, la
  arquitectura y la bitácora, separado del código del otro agente.
- **Cambio concurrente observado:** P00-08 se integró en `538f5d5` y se
  registró en `d92024c`; por eso las cifras y pendientes de las entradas
  anteriores son instantáneas históricas.
- **Comando y evidencia actual:** `.venv/bin/python -m pytest` → **63 passed**
  en Python 3.12.3/Linux, tras P00-08. La verificación visual y Windows siguen
  pendientes.
- **Estado del árbol ajeno:** `LICENSE` y `LICENSE.exception` estaban sin
  seguimiento y pertenecen al trabajo concurrente de P00-07; esta revisión
  no los modificó ni los incluyó en un commit.

## 2026-12-12 · DOC-ES-01 · Documentación en español

- **Objetivo:** unificar el idioma de la documentación y fijar la regla para
  futuras contribuciones, sin modificar código, pruebas ni ejemplos ejecutables.
- **Archivos modificados:** `README.md`, `PLAN_MAESTRO_PYPEX.md`, `pypex.md`,
  `AGENTS.md`, `CONTRIBUTING.md`, `docs/arquitectura.md`,
  `docs/compatibilidad.md`, `docs/contratos-api-0.1.md`,
  `docs/decisiones/README.md`, `docs/diseno-space-invaders.md`,
  `docs/licencia.md` y `docs/plan-0.0-0.1.md`. Esta entrada se añadió a
  `docs/bitacora.md`; no se crearon ni eliminaron archivos para esta tarea.
- **Contrato y decisión:** se conservan las firmas, identificadores, rutas y
  comandos de la API 0.1. No hubo cambio de API ni decisión de alcance. La
  regla de idioma quedó en `AGENTS.md` y `CONTRIBUTING.md`.
- **Comandos y resultados:** `git diff --check` → sin errores; comprobación de
  enlaces locales con `python3 -c` sobre 17 archivos Markdown → 0 enlaces
  rotos; búsqueda con `rg` de términos editoriales en inglés → solo hallazgos
  en entradas anteriores de esta bitácora, que no se reescriben. No se ejecutó
  la suite de código porque el cambio es exclusivamente documental.
- **Incidentes:** otro agente amplió simultáneamente el diseño del juego y
  trabajaba en el audio; la traducción de ese documento se aplicó a su versión
  actual y los archivos de código ajenos no se tocaron.
- **Sistemas y pendientes:** revisión de documentación en Linux; la validación
  de ejecución en Windows y las comprobaciones visuales siguen las tareas de
  compatibilidad existentes. No hay commit asociado a esta entrada.

## 2026-12-12 · Revisión de P01-01 y P01-02 y confirmación de D-020

- **Objetivo:** revisar las tareas cerradas por otro agente, resolver el
  conflicto de alcance del juego 0.1 y verificar el árbol de trabajo.
- **Archivos modificados:** `docs/diseno-space-invaders.md`,
  `docs/plan-0.0-0.1.md`, `docs/decisiones/README.md` y
  `PLAN_MAESTRO_PYPEX.md`; esta entrada se añadió a `docs/bitacora.md`.
  El prototipo de audio de `src/pypex/__init__.py`, `src/pypex/core.py`,
  `src/pypex/audio.py` y `tests/test_audio.py` se guardó en un stash, sin
  integrarlo en 0.1. El borrador ampliado del juego se guardó en otro stash.
- **Contrato y decisión:** D-020 fue confirmada por el usuario: 4×8 enemigos,
  sin audio, barreras ni récord persistente en 0.1. Se conservó D-021 y la
  firma de `Rect`; no hubo cambio de API pública activa. A-007 registra esta
  resolución en `docs/decisiones/README.md`.
- **Comandos y resultados:** la suite con el prototipo de audio sin terminar
  mostró un fallo en `test_game_audio_exists_only_during_run`: consultaba el
  mezclador después de cerrar `Game.run()`. La prueba se corrigió para capturar
  su estado durante `run` y la suite pasó antes de guardar el prototipo.
  `.venv/bin/python -m pytest tests/test_rect.py -q -p no:cacheprovider` →
  12 aprobadas. Tras separar el audio,
  `.venv/bin/python -m pytest -q -p no:cacheprovider` → 75 aprobadas en Linux.
  `git diff --check` → sin errores; comprobación de 17 archivos Markdown →
  0 enlaces locales rotos.
- **Incidentes y corrección:** el borrador ampliado proponía 5×9 enemigos,
  audio, barreras y récord mientras D-020 excluía esas capacidades. Se restauró
  el diseño sencillo. Los dos stashes se identifican como «Borrador ampliado
  de Invasores para futuro» y «Prototipo de audio para PyPex 0.2».
- **Veredicto:** P01-01 **aceptada con observaciones** tras restaurar el
  diseño conforme a D-020. P01-02 **aceptada con observaciones**: `Rect` y sus
  pruebas cumplen D-021; falta verificar Windows, como indica la matriz de
  compatibilidad. La revisión visual de Linux también sigue pendiente.
- **Commits asociados:** se revisaron `6d87148` y `12d3a91`; los ajustes de
  esta entrada aún no tienen commit.

## 2026-12-12 · P01-03 · Juego Invasores de PyPex

- **Objetivo:** implementar la portada, la partida, el resultado y el reinicio
  del juego sencillo aprobado en D-020, usando la API pública de PyPex.
- **Archivos creados:** `games/__init__.py`, `games/invaders/__init__.py`,
  `games/invaders/config.py`, `games/invaders/entities.py`,
  `games/invaders/scenes.py`, `games/invaders/main.py`,
  `games/invaders/README.md`, `games/invaders/assets/__init__.py`,
  `games/invaders/assets/generate_assets.py`,
  `games/invaders/assets/README.md`, seis PNG originales en esa carpeta y
  `tests/test_invaders.py`.
- **Archivos modificados:** `README.md`, `CONTRIBUTING.md`,
  `docs/plan-0.0-0.1.md` y `docs/compatibilidad.md`; esta entrada se añadió a
  `docs/bitacora.md`. No se eliminó ningún archivo ni se cambió el motor.
- **Contrato y decisión:** D-020 fija 4×8 enemigos, 3 vidas, una bala propia,
  sin audio, barreras ni récord. El juego usa `Game`, `Scene`, `Entity`,
  `Input`, `Graphics` y `Rect` según `docs/contratos-api-0.1.md`. No hubo
  cambio de API pública. P01-03 cumple las transiciones y el reinicio de la
  fase 0.1.
- **Comandos y resultados:** `.venv/bin/python -m
  games.invaders.assets.generate_assets` → seis PNG generados;
  `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy .venv/bin/python -m
  games.invaders.main --frames 3` → código 0;
  `.venv/bin/python -m pytest tests/test_invaders.py -q -p no:cacheprovider` →
  cuatro pruebas aprobadas; `.venv/bin/python -m pytest -q -p no:cacheprovider`
  → 79 pruebas aprobadas en Linux.
- **Incidentes:** la primera creación de archivos falló porque no existía
  `games/invaders/assets/`; se creó la carpeta y se repitió la operación.
  El prototipo de audio quedó separado en un stash para 0.2, conforme a D-020.
- **Verificaciones y pendientes:** se comprobaron reglas, colisión,
  transición inicio → partida → resultado → reinicio, movimiento, disparo
  único e invulnerabilidad sin pantalla real. La revisión visual y de entrada
  física en Linux, y toda la verificación de Windows, siguen pendientes. El
  tutorial progresivo y la referencia de API corresponden a P01-04.
- **Commits asociados:** ninguno para esta entrada.

## 2026-12-12 · Registro de integración documental y P01-03

- **Objetivo:** enlazar el cierre de DOC-ES-01, la revisión de P01-01/P01-02
  y la implementación de P01-03 con el commit integrado.
- **Archivo modificado:** `docs/bitacora.md`; no cambian API, decisiones ni
  pruebas en esta entrada.
- **Commit asociado:** `a58ff1a` incorporó la documentación en español, el
  juego de referencia, los seis PNG y cuatro pruebas de integración.
- **Evidencia y pendientes:** la suite pasó con 79 pruebas en Linux antes del
  commit; la revisión visual y de entrada física en Linux, Windows, P01-04 y
  P01-05 siguen pendientes. Los dos stashes de audio y diseño ampliado
  permanecen separados del alcance aprobado de 0.1.
