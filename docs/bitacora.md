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

## 2026-12-12 · P01-06 · API al estilo de LÖVE (D-022)

- **Objetivo:** simplificar el motor. Con clases, mover una nave exigía
  entender `Game`, `Scene`, `Entity`, herencia, cambios de escena y
  `self.game.graphics`, y el juego de referencia necesitaba `Session`,
  `GameScene` y tres escenas solo para cumplir la estructura del motor. El
  usuario pidió seguir la filosofía de LÖVE y eligió: módulos globales
  (`px.graphics`, `px.keyboard`), eliminar las clases de escena y teclas
  directas en lugar de acciones.
- **Archivos eliminados:** `src/pypex/scene.py`, `src/pypex/entity.py`,
  `src/pypex/vector.py`, `games/invaders/scenes.py`,
  `games/invaders/entities.py`, `games/invaders/config.py`,
  `tests/test_entities.py`, `tests/test_scenes.py`, `tests/test_vector.py`,
  `tests/test_input.py`, `tests/test_lifecycle.py`, `tests/test_assets.py`,
  `tests/test_advanced_access.py`.
- **Archivos creados:** `src/pypex/keyboard.py` (sustituye a `input.py`),
  `tests/test_run.py`, `tests/test_keyboard.py`, `tests/__init__.py`.
- **Archivos modificados:** `src/pypex/__init__.py`, `core.py`
  (`run`/`quit`), `graphics.py` (módulo con estado; añade
  `set_background_color`, `get_width`, `get_height`, `get_surface`),
  `rect.py` (sin dependencia de `vector`), `_pygame.py` (docstring);
  `examples/minimal/main.py` y `games/invaders/main.py` reescritos con
  funciones; `tests/conftest.py`, `test_graphics.py`, `test_example.py`,
  `test_invaders.py`; `README.md`, `PLAN_MAESTRO_PYPEX.md`,
  `CONTRIBUTING.md`, `docs/contratos-api-0.1.md`, `docs/arquitectura.md`,
  `docs/decisiones/README.md`, `docs/plan-0.0-0.1.md`,
  `docs/compatibilidad.md`, `docs/diseno-space-invaders.md`,
  `games/invaders/README.md`.
- **Cambio de API pública:** se eliminan `Game`, `Scene`, `Entity`, `Input`,
  `Graphics` (clase) y `Vec2`. La API es `px.run(title, width, height, *,
  game=None, root=None)`, `px.quit()`, el módulo `px.graphics`,
  `px.keyboard.is_down(*keys)` y `px.Rect`. El juego define `load`,
  `update(dt)`, `draw`, `keypressed(key)` y `keyreleased(key)`, todas
  opcionales. Se retira la opción `--frames` de ejemplo y juego; las pruebas
  simulan los fotogramas. Decisión D-022; D-002, D-006, D-009, D-011, D-012,
  D-015, D-018 y D-019 quedan sustituidas, y D-005, D-014, D-016 y D-017
  ajustadas.
- **Comandos y resultados:** línea base `.venv/bin/python -m pytest` → 79
  aprobadas antes del cambio; después → 48 aprobadas en Linux (pygame-ce
  2.5.8, Python 3.12.3). `timeout 2 .venv/bin/python games/invaders/main.py` y
  `timeout 2 .venv/bin/python examples/minimal/main.py` con
  `SDL_VIDEODRIVER=dummy`, lanzados desde `/tmp` → siguen ejecutándose hasta
  el corte (código 124), lo que confirma que los recursos se resuelven desde
  la carpeta del archivo del juego.
- **Incidentes:** `rect.py` importaba `Number` de `vector.py`; se sustituyó
  por un alias local.
- **Verificaciones y pendientes:** orden del fotograma, funciones opcionales,
  búsqueda en el archivo que llama, cierre por ventana, `quit` en `load`,
  propagación de errores, teclado, dibujo, recursos e Invasores (inicio,
  victoria, reinicio, bala única, invulnerabilidad y derrota por línea de
  defensa) se cubren sin pantalla. Pendientes: revisión visual y entrada
  física en Linux, toda la verificación de Windows y el tutorial de P01-04,
  que ahora debe enseñar el estilo de funciones.
- **Commits asociados:** ninguno (el directorio no es un repositorio git en
  esta sesión).

## 2026-12-12 · P01-06 (revisión) · Errores de Invasores y del motor

- **Objetivo:** revisar el proyecto completo tras D-022 y corregir errores del
  juego de referencia y del motor.
- **Errores encontrados y corregidos** (los dos primeros se reprodujeron con
  un script antes de corregirlos):
  1. *Cierre con `ValueError`*: si una bala enemiga golpeaba la nave en el
     mismo fotograma en que otra salía por abajo, `enemy_bullets.clear()`
     dejaba la segunda fuera de la lista y `remove` fallaba. Ahora la lista se
     filtra creando una nueva y el impacto se aplica en `hit_player()`.
  2. *Bala que atraviesa enemigos*: con `dt = 0.1` la bala propia avanza 33 px,
     más que los 30 px de altura combinada. `bullet_box(..., travel)` cubre todo
     el recorrido del fotograma.
  3. *Resultado saltado*: quien seguía pulsando Espacio al acabar reiniciaba sin
     ver el resultado. Ahora se ignora durante 1,0 s (`RESULT_DELAY`) y el aviso
     de reinicio aparece después.
  4. *Diferencias con el diseño*: columnas cada 52 px en lugar de 48 (ahora 48,
     formación centrada en `x = 140`); estrellas de 1 px en lugar de 1–2 px;
     derrota al tocar la línea de defensa en lugar de al cruzarla (`>`).
  5. *Motor, teclas pegadas*: al perder el foco no llegan los `KEYUP`; ahora
     `WINDOWFOCUSLOST` suelta todas las teclas y avisa con `keyreleased`.
  6. *Motor, `px.run(game=instancia)`*: usaba `vars()` y no encontraba los
     métodos de una instancia; ahora se leen con `getattr`.
- **Archivos modificados:** `games/invaders/main.py`, `games/invaders/README.md`,
  `src/pypex/core.py`, `src/pypex/keyboard.py`, `tests/test_invaders.py`,
  `tests/test_keyboard.py`, `tests/test_run.py`, `CONTRIBUTING.md`,
  `docs/contratos-api-0.1.md`, `docs/diseno-space-invaders.md` (reglas nuevas
  de 1,0 s y recorrido de balas; estructura de un solo `main.py`),
  `docs/decisiones/README.md` (evidencia de A-003 a A-006 apuntando a las
  pruebas vigentes), `docs/compatibilidad.md`.
- **Cambio de API pública:** ninguno en firmas; `keyreleased` se llama también
  al perder el foco, y `game=` acepta instancias con métodos.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 54 aprobadas en
  Linux. Prueba aleatoria con un jugador automático (semilla 7, 200 000
  fotogramas, `dt` entre 0,016 y 0,5 s) → 216 partidas sin excepciones, con
  ≤ 4 balas enemigas, nave dentro de pantalla y puntos entre 0 y 800 en todo
  momento.
- **Pendientes:** revisión visual y entrada física con pantalla real en Linux,
  Windows y tutorial P01-04.
- **Commits asociados:** ninguno (no es un repositorio git).

## 2026-12-12 · P01-06 (cierre documental) · Documentos y paquete al día con D-022

- **Objetivo:** eliminar las descripciones restantes de la API de clases y
  regenerar el paquete compilado.
- **Archivos modificados:** `AGENTS.md` (la regla de acciones configurables
  pasa a la filosofía de LÖVE de D-022), `PLAN_MAESTRO_PYPEX.md` (modelo de
  programación, entrada, escenas, experiencia objetivo, diagrama, reglas de
  diseño, alcance de 0.1 y próximo paso), `docs/plan-0.0-0.1.md` (P00-03 a
  P00-06 marcadas como sustituidas por D-022; alcance mínimo del juego),
  `pypex.md` (nota inicial: borrador histórico, sustituido por D-022),
  `dist/pypex-0.0.0-py3-none-any.whl` (regenerado).
- **Comandos y resultados:** `pip wheel . --no-deps` → wheel generado;
  instalado en un entorno virtual limpio, `pypex.__all__` es
  `['Rect', 'graphics', 'keyboard', 'quit', 'run']` y un juego de prueba con
  `px.run` ejecutó 3 fotogramas sin pantalla. `.venv/bin/python -m pytest` →
  54 aprobadas.
- **Sin cambios de API.** El paquete no se publicó (P00-07 sigue abierta).
- **Pendientes:** revisión visual y teclado real en Linux, Windows, P01-04 y
  P01-05.
- **Commits asociados:** ninguno (no es un repositorio git).

## 2026-12-12 · Incidencia · `main.py` sale con error al ejecutarlo

- **Informe del usuario:** «main.py sale con errores».
- **Reproducción:** `python3 games/invaders/main.py` → `ModuleNotFoundError:
  No module named 'pypex'`; el Python del sistema (3.12.3) tampoco tiene
  `pygame`. Con `.venv/bin/python` el juego arranca desde la raíz, desde
  `games/invaders/` y con `-m`. Con la pantalla real (`DISPLAY=:1`) y teclas
  simuladas (Espacio, derecha, Escape), abre, juega y cierra con código 0.
- **Causa:** `README.md` y `games/invaders/README.md` indicaban ejecutar
  `python games/invaders/main.py` sin explicar que hay que activar `.venv`.
- **Corrección:** sección «Probarlo» en `README.md` e instrucciones de
  instalación y activación en `games/invaders/README.md`, con el síntoma
  `ModuleNotFoundError` explicado. Sin cambios de código ni de API.
- **Pendiente:** confirmar con el usuario que este era su error; si el
  traceback es otro, registrarlo en una entrada nueva.

## 2026-12-12 · Revisión manual en Linux · Invasores de PyPex

- **Evidencia:** tras activar `.venv`, el usuario ejecutó
  `python games/invaders/main.py` y confirmó que el juego funciona («si
  sirve»). Cierra la incidencia anterior de `ModuleNotFoundError`.
- **Archivo modificado:** `docs/compatibilidad.md` (confirmación visual y
  entrada física en Linux marcadas como hechas).
- **Pendientes:** cierre con el botón de la ventana confirmado a mano,
  toda la columna de Windows, P01-04, P01-05 y P00-07.

## 2026-12-12 · P01-04 · Tutorial progresivo y referencia de la API

- **Objetivo:** que una persona pueda reconstruir Invasores de PyPex desde un
  entorno limpio siguiendo solo la documentación.
- **Archivos creados:** `docs/tutorial/README.md` (8 pasos), `docs/referencia-api.md`,
  `examples/tutorial/paso1_hola.py` … `paso7_pantallas.py`,
  `examples/tutorial/assets/` (copia de los seis PNG de
  `games/invaders/assets/`, con `README.md` de origen) y `tests/test_tutorial.py`.
- **Archivos modificados:** `README.md` (tutorial y referencia al principio de
  «Empieza aquí»), `docs/plan-0.0-0.1.md` (estado de P01-04),
  `docs/contratos-api-0.1.md` (punto 7 de pruebas).
- **Diseño del tutorial:** cada paso es un programa completo que añade una
  idea (ventana, movimiento con `dt`, disparo, imágenes, formación, choques con
  `Rect`, pantallas con `state`, disparos enemigos y vidas). Usa los mismos
  nombres que el juego final; el paso 8 muestra completas todas las partes que
  faltan para llegar a `games/invaders/main.py`. Los bloques de código se
  copiaron de los archivos reales con un script, no a mano.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 63 aprobadas.
  `tests/test_tutorial.py` ejecuta cada paso con eventos simulados y comprueba
  que **cada línea de código del tutorial existe** en un paso o en el juego
  final, para detectar desfases. Entorno limpio fuera del repositorio
  (`python3 -m venv`, `pip install <repo>`, `assets/` copiada como indica el
  tutorial): los 7 pasos y el juego final arrancan sin errores (corte por
  `timeout`, código 124, sin salida de error). Los mensajes de error que cita
  la referencia se comprobaron contra los reales.
- **Sin cambios de API.**
- **Pendientes:** lectura del tutorial por una persona que no conozca el
  proyecto, verificación en Windows (P01-05) y revisión de licencia (P00-07).
- **Commits asociados:** ninguno (no es un repositorio git).

## 2026-12-12 · Corrección · Estado de git en las entradas de P01-06 y P01-04

- **Error:** las entradas de P01-06, su revisión, su cierre documental y
  P01-04 dicen «ninguno (no es un repositorio git)». Es falso: el proyecto es
  un repositorio git en la rama `main` (último commit `deb82c4`). El agente se
  fió del entorno sin comprobarlo.
- **Estado real:** todos esos cambios siguen **sin commit** (46 rutas
  modificadas, eliminadas o nuevas según `git status --short`). Existen dos
  stashes: `stash@{1}` «Prototipo de audio para PyPex 0.2» y `stash@{0}`
  «Borrador ampliado de Invasores para futuro», ambos escritos contra la API
  de clases anterior a D-022.
- **Pendiente:** hacer commit de D-022, P01-06 y P01-04 cuando el usuario lo
  apruebe; adaptar los stashes a D-022 antes de usarlos en 0.2.

## 2026-12-12 · Commit de D-022, P01-06 y P01-04

- **Commit:** `7416a3d` en la rama nueva `api-estilo-love` (creada desde
  `main` en `deb82c4`), con aprobación del usuario. Incluye la API al estilo de
  LÖVE, las correcciones de Invasores, el tutorial y la referencia. `main` no
  se ha modificado; falta fusionar la rama cuando el usuario lo decida.

## 2026-12-12 · P02-01 · Audio al estilo de `love.audio` (D-023)

- **Objetivo:** primera pieza de 0.2: sonido con la misma forma que el resto
  de la API.
- **Archivos creados:** `src/pypex/audio.py`, `tests/test_audio.py`,
  `games/invaders/sounds/generate_sounds.py`, `games/invaders/sounds/README.md`,
  `games/invaders/sounds/{shoot,explosion,hit}.wav`, `docs/plan-0.2.md`.
- **Archivos modificados:** `src/pypex/__init__.py` y `core.py` (abrir y cerrar
  el audio en `run`), `tests/conftest.py`, `tests/test_invaders.py`,
  `tests/test_tutorial.py` (los bloques marcados «# Ejemplo aparte» no se
  comparan), `games/invaders/main.py` (carga y tres `play()`),
  `games/invaders/README.md`, `docs/tutorial/README.md` (paso 9),
  `docs/referencia-api.md`, `docs/contratos-api-0.1.md`, `docs/arquitectura.md`,
  `docs/decisiones/README.md` (D-023 y pregunta abierta A-008),
  `docs/diseno-space-invaders.md`, `docs/compatibilidad.md`, `README.md`,
  `PLAN_MAESTRO_PYPEX.md`.
- **API pública nueva:** `px.audio.new_source`, `set_volume`, `get_volume`,
  `stop`, `is_available` y `Source` (`play`, `stop`, `pause`, `is_playing`,
  `set_looping`, `is_looping`, `set_volume`, `get_volume`, `get_duration`,
  `path`). Sin cambios en la API existente.
- **Origen:** se partió del prototipo de `stash@{1}` (carga, errores con ruta
  y modo silencioso), reescrito para D-022. El stash se conserva; puede
  borrarse cuando el usuario lo apruebe.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 71 aprobadas
  (`SDL_AUDIODRIVER=dummy`). Con el audio real del equipo: mezclador
  disponible, los tres sonidos cargan (0,12 s, 0,35 s, 0,45 s), `shoot` se
  reproduce y el juego cierra sin errores. La prueba antidesfase del tutorial
  detectó un ejemplo de música que no existe en ningún programa; se marcó
  como ejemplo aparte.
- **Pendientes:** escucha real por una persona, Windows, y aprobación del
  segundo juego (A-008) para seguir con P02-02.

## 2026-12-12 · Fusión en `main` y P02-02 · Diseño de Brinco

- **Git:** a petición del usuario, `api-estilo-love` se fusionó en `main` por
  avance rápido (`main` pasa de `deb82c4` a `8011164`) y la rama se eliminó con
  `git branch -d` (ya fusionada, sin pérdida). Los stashes `stash@{0}` y
  `stash@{1}` se conservan: borrarlos no se puede deshacer y se pidió
  confirmación aparte.
- **Objetivo de P02-02:** diseñar el segundo juego de referencia de 0.2.
- **Archivos creados:** `docs/diseno-plataformas.md`.
- **Archivos modificados:** `docs/decisiones/README.md` (D-024; A-008 pasa a
  resueltas), `docs/plan-0.2.md`, `README.md`.
- **Decisión:** D-024, Brinco: juego de plataformas de 3 niveles en texto, con
  las piezas de 0.2 y sin física general.
- **Comprobaciones:** física calculada antes de fijar cifras: con gravedad
  1500 px/s² y salto de 520 px/s la altura máxima es 90 px (2,8 mosaicos) y el
  alcance 111 px (3,5 mosaicos); a +2 mosaicos, 2,7. De ahí las reglas de
  niveles (huecos ≤ 3, escalones ≤ 2). Con caída máxima de 600 px/s y `dt` de
  0,1, se caen 60 px por fotograma, más que un mosaico: requisito explícito
  para P02-06. El ejemplo de nivel del diseño tenía una plataforma a 3
  mosaicos (inalcanzable); se corrigió a 2 y se volvió a comprobar con un
  script.
- **Sin cambios de código ni de API.**
- **Pendientes:** revisión de detalles del diseño por el usuario; P02-03
  (mosaicos) es la siguiente tarea.

## 2026-12-12 · Limpieza de stashes

- **Acción:** a petición del usuario se borraron los dos stashes con
  `git stash clear`:
  - `faa05525aee472a74468af8aba97c7c6aa42f562` «Borrador ampliado de Invasores
    para futuro» (diseño ampliado con barreras y más contenido, escrito para
    la API de clases).
  - `a5b86d5d62b4cdcd75bef850d133755310de260a` «Prototipo de audio para PyPex
    0.2» (sustituido por `px.audio`, D-023).
- **Recuperación:** mientras git no limpie los objetos sueltos, se pueden
  recuperar con `git stash apply <hash>` usando los hashes anteriores.
- **Sin cambios de código ni de API.**

## 2026-12-12 · P02-02 aprobada y P02-03 · Mapas de mosaicos (D-025)

- **P02-02:** el usuario aprobó el diseño de Brinco («aprobado»). Estado del
  diseño y del plan actualizados.
- **Objetivo de P02-03:** cargar y dibujar un nivel escrito como texto y
  consultar qué hay en cada casilla.
- **Archivos creados:** `src/pypex/tilemap.py`, `tests/test_tilemap.py`,
  `games/platformer/{__init__.py,main.py,README.md}`,
  `games/platformer/levels/1.txt`,
  `games/platformer/assets/{generate_assets.py,README.md,grass.png,dirt.png,brick.png,spikes.png}`.
- **Archivos modificados:** `src/pypex/__init__.py` (exporta `tilemap`),
  `src/pypex/graphics.py` (`_visible_area()` interno, para dibujar solo lo
  visible y preparar la cámara de P02-04), `docs/decisiones/README.md` (D-025),
  `docs/contratos-api-0.1.md`, `docs/referencia-api.md`, `docs/arquitectura.md`,
  `docs/plan-0.2.md`, `docs/diseno-plataformas.md`, `README.md`.
- **API pública nueva:** `px.tilemap.load`, `px.tilemap.from_text` y `TileMap`
  (`width`, `height`, `pixel_width`, `pixel_height`, `tile_size`, `path`,
  `get`, `set`, `find`, `inside`, `cell_at`, `cell_rect`, `cells_in`, `draw`).
- **Nivel 1:** 60×15, generado y comprobado con un script: huecos de 2, 3 y 2
  mosaicos y plataforma de ladrillo a 2 de altura. Una prueba valida todos los
  niveles de `games/platformer/levels/` contra la sección 7 del diseño.
- **Incidentes:** (1) la primera captura de pantalla mostró hierba bajo el
  escalón: `main.py` cambiaba casillas mientras las recorría y la fila 14 veía
  una `d` encima en lugar de `#`. Se corrigió decidiendo primero y cambiando
  después, con prueba de regresión y un aviso en la referencia. (2) Una prueba
  detectó que `draw` recorría una columna y una fila de más, fuera de la
  pantalla; corregido.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 83 aprobadas;
  `games/platformer/main.py` arranca sin pantalla; captura revisada a ojo.
- **Pendientes:** Windows; siguiente tarea P02-04 (cámara).

## 2026-12-12 · P02-04 · Cámara con translate, push y pop (D-026)

- **Objetivo:** recorrer un nivel más ancho que la ventana con el marcador fijo.
- **Archivos creados:** `tests/test_camera.py` (9 pruebas).
- **Archivos modificados:** `src/pypex/graphics.py` (`translate`, `push`,
  `pop`, `origin`; el desplazamiento se aplica en `rectangle`, `draw` y
  `print`, se anula en cada fotograma y al cerrar, y `_visible_area()` lo usa
  para que `TileMap.draw` dibuje solo lo visible), `games/platformer/main.py`
  (cámara que sigue un punto provisional movido con las flechas, sin salirse
  del nivel), `games/platformer/README.md`, `docs/decisiones/README.md`
  (D-026), `docs/contratos-api-0.1.md`, `docs/referencia-api.md`,
  `docs/arquitectura.md`, `docs/plan-0.2.md`.
- **API pública nueva:** `px.graphics.translate`, `push`, `pop`, `origin`.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 92 aprobadas.
  Captura tras 2 s simulados a la derecha: el punto seguido queda centrado,
  la vista se desplazó 344 px y el marcador no se movió.
- **Pendientes:** Windows; que la cámara siga al personaje cuando exista
  (P02-06); siguiente tarea P02-05 (animaciones).

## 2026-12-12 · P02-05 · Animaciones con recortes y volteo (D-027)

- **Objetivo:** personajes animados a partir de hojas de imágenes.
- **Archivos creados:** `tests/test_animation.py` (15 pruebas),
  `games/platformer/assets/{hero,enemy,coin,flag,stone}.png`.
- **Archivos eliminados:** `games/platformer/assets/brick.png` (sustituido por
  `stone.png`).
- **Archivos modificados:** `src/pypex/graphics.py` (`Quad`, `new_quad`,
  `draw(..., quad=, flip_x=)` y caché de recortes por imagen),
  `games/platformer/assets/generate_assets.py` y su `README.md`,
  `games/platformer/main.py` (personaje con animación de correr y giro,
  monedas, enemigo y meta animados; la cámara sigue al personaje),
  `games/platformer/README.md`, `tests/test_camera.py`,
  `docs/decisiones/README.md` (D-027), `docs/contratos-api-0.1.md`,
  `docs/referencia-api.md`, `docs/diseno-plataformas.md`, `docs/plan-0.2.md`.
- **API pública nueva:** `px.graphics.new_quad`, `Quad`, y los argumentos
  `quad` y `flip_x` de `px.graphics.draw`.
- **Incidentes:** (1) al revisar la primera versión del arte, el personaje
  (gorra roja con visera, camisa roja, pantalón azul), los ladrillos rojos y
  la bandera con bola dorada recordaban demasiado a un juego de plataformas
  conocido. Se rediseñaron: gorro turquesa con pompón, camiseta naranja,
  pantalón verde, bloques de piedra y banderín en poste de madera. El aspecto
  queda fijado en la sección 8 del diseño. (2) La prueba de cámara de Brinco
  falló porque el personaje anda a 160 px/s (diseño) y no a 300 como el punto
  provisional; se le dieron más fotogramas.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 107 aprobadas.
  Hoja de contacto ampliada ×4 y captura del juego revisadas a ojo: el
  personaje mira a la izquierda volteado, las monedas giran desfasadas y la
  cámara lo centra.
- **Pendientes:** Windows; siguiente tarea P02-06 (física y choques).

## 2026-12-12 · P02-06 · Choques con el escenario y física de Brinco (D-028)

- **Objetivo:** que el personaje se apoye en el suelo y choque con paredes y
  techos sin atravesarlos con cualquier `dt` permitido.
- **Archivos creados:** `tests/test_tile_collision.py` (17 pruebas).
- **Archivos modificados:** `src/pypex/tilemap.py` (`TileMap.move`, `Hit`),
  `games/platformer/main.py` (caja de choque de 16×30, gravedad, caída
  máxima, salto de altura variable, margen al borde, salto anticipado,
  reaparición al caer), `games/platformer/README.md`, `tests/test_camera.py`,
  `docs/decisiones/README.md` (D-028), `docs/contratos-api-0.1.md`,
  `docs/referencia-api.md`, `docs/plan-0.2.md`, `docs/diseno-plataformas.md`.
- **API pública nueva:** `TileMap.move(rect, dx, dy, solid="#")` y
  `px.tilemap.Hit`.
- **Incidentes:** (1) la prueba de cámara de Brinco hacía andar al personaje
  hasta el final del nivel; con física cae en el primer hueco. Ahora coloca la
  caja y comprueba la cámara. (2) Con `dt = 0,1` el salto subía 66 px en lugar
  de 90 (apenas un escalón de 2 mosaicos), porque se aplicaba toda la gravedad
  del fotograma antes de mover. Se cambió a la velocidad media del fotograma,
  exacta con aceleración constante: 86–91 px con 1/60 y con 0,1. Anotado en
  la sección 4 del diseño.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 124 aprobadas.
  Bot en el área temporal (corre a la derecha y salta ante huecos y
  escalones) con `dt` 1/60, 0,05 y 0,1: llega a la bandera del nivel 1 sin
  reaparecer, 10,9 s en los tres casos. Captura en pleno salto sobre el hueco
  de 3 mosaicos revisada a ojo.
- **Pendientes:** Windows; prueba manual con teclado real; siguiente tarea
  P02-07 (reglas, enemigos, monedas, vidas, niveles 2 y 3, pantallas y
  sonido).

## 2026-12-12 · P02-07 · Brinco completo

- **Objetivo:** que Brinco se pueda empezar, jugar, ganar, perder y reiniciar
  usando solo la API pública (criterios de la sección 14 del diseño).
- **Archivos creados:** `games/platformer/levels/{2,3}.txt`,
  `games/platformer/sounds/{generate_sounds.py,README.md,jump.wav,coin.wav,stomp.wav,hit.wav,flag.wav}`,
  `tests/test_brinco.py` (16 pruebas).
- **Archivos modificados:** `games/platformer/main.py` (juego completo:
  estados `title`, `play`, `level_done` y `result`; monedas, escarabajos que
  patrullan y se pisan, pinchos, caídas, 3 vidas con 1 s de invulnerabilidad
  y parpadeo, bandera con bonificación, marcador fijo, cinco sonidos),
  `games/platformer/README.md`, `src/pypex/graphics.py`, `src/pypex/audio.py`,
  `tests/{conftest.py,test_tilemap.py,test_animation.py,test_tile_collision.py,test_camera.py,test_graphics.py,test_audio.py}`,
  `docs/contratos-api-0.1.md`, `docs/referencia-api.md`,
  `docs/diseno-plataformas.md`, `docs/plan-0.2.md`, `README.md`.
- **Niveles:** 2 (80 columnas) y 3 (100), generados por tramos de suelo con
  un script en el área temporal y validados por la prueba de niveles.
- **API pública:** sin funciones nuevas. Dos correcciones del motor:
  (1) `rectangle` ignoraba el canal `a` de `set_color`, aunque el contrato
  dice que se aplica a formas; ahora mezcla con lo de debajo (prueba en
  `test_graphics.py`). (2) Un `Source` usado después de terminar `run`
  lanzaba `pygame.error: mixer not initialized`; ahora pasa a modo silencioso
  (contrato actualizado, prueba en `test_audio.py`).
- **Incidentes:** (1) **fallo de P02-06** encontrado por el bot: el juego
  cambia `#` por `d` para dibujar tierra, pero `SOLID` era `"#B"` y las
  paredes de tierra se atravesaban; en el nivel 2 el personaje entraba en el
  bloque de las columnas 51–56 y caía. `SOLID = "#dB"`, prueba de regresión
  y aviso en la referencia. (2) La regla «no subir tras un hueco de 3» que
  añadí al validador era más estricta que el diseño; con la física se calculó
  que subir 1 tras un hueco de 3 tiene margen (≈ 100 px de alcance para ≈ 80
  necesarios) y subir 2 no (≈ 85). La regla quedó en «subir 1 como mucho» y
  se anotó en el diseño. (3) La zona de impacto del personaje pasa a 18×30,
  como dice la sección 8 (era 16×30). (4) Capturas: el texto del título caía
  sobre una moneda y el marcador de «nivel superado» quedaba bajo el velo; se
  movieron.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 143 aprobadas.
  Bot sin enemigos (pinchos y caídas activos) con `dt` 1/60, 0,05 y 0,1:
  completa los tres niveles sin perder vidas en ≈ 49 s y llega a la
  victoria. Prueba aleatoria de 60 000 fotogramas con `dt` entre 1/60 y 0,2:
  sin excepciones y el personaje nunca dentro de un sólido. Capturas de
  inicio, juego, nivel superado y victoria revisadas a ojo.
- **Pendientes:** Windows; prueba manual con teclado real y escucha de los
  sonidos; siguiente tarea P02-08 (tutorial y referencia de 0.2).

## 2026-12-12 · P02-08 · Tutorial y referencia de 0.2

- **Objetivo:** que una persona pueda reconstruir Brinco siguiendo solo la
  documentación.
- **Archivos creados:** `docs/tutorial/brinco.md` (8 pasos),
  `examples/tutorial_brinco/{README.md,paso1_nivel.py,paso2_saltar.py,paso3_camara.py,paso4_animar.py,paso5_monedas.py,paso6_enemigos.py}`,
  copias de recursos en `examples/tutorial_brinco/{assets,sounds,levels}/`,
  `tests/test_tutorial_brinco.py` (10 pruebas).
- **Archivos modificados:** `docs/referencia-api.md` (novedades de 0.2, fila
  de `draw`), `docs/tutorial/README.md` (enlace al segundo tutorial),
  `README.md`, `PLAN_MAESTRO_PYPEX.md`, `docs/plan-0.2.md`.
- **Método:** los pasos 1–6 son programas completos; el texto del tutorial se
  generó con un script en el área temporal que copia funciones y fragmentos de
  los pasos y de `games/platformer/main.py`, y una prueba comprueba que cada
  línea de código del tutorial existe en esos programas (como en el primer
  tutorial) y que sus enlaces apuntan a archivos reales.
- **Incidentes:** las pruebas de los pasos 6 y de pantallas no pueden llamar a
  `load()` después de `run` (los recursos exigen el juego en marcha); se
  reutilizó el enemigo ya creado. Sin cambios en el motor.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 153 aprobadas.
  Paso 6 copiado con `assets/`, `sounds/` y `levels/` a una carpeta limpia y
  ejecutado desde otro directorio: arranca con 3 vidas, 1 enemigo y 11
  monedas.
- **Pendientes:** que una persona siga el tutorial de principio a fin;
  Windows. Con esta tarea, todas las de 0.2 están cerradas en Linux.

## 2026-12-12 · Mantenimiento · Estados del plan 0.1 y contrato único (D-029)

- **Objetivo:** poner al día los estados de `docs/plan-0.0-0.1.md` que seguían
  diciendo «revisión visual pendiente» y decidir qué hacer con el contrato,
  que ya incluía 0.2 aunque se llamaba `contratos-api-0.1.md`.
- **Estados, según la evidencia de esta bitácora:**
  - P01-03 y P01-06 → «Cerrada en Linux; Windows pendiente». Evidencia: la
    entrada «Revisión manual en Linux · Invasores de PyPex» (el usuario jugó
    con teclado real y confirmó que funciona). Se quitó la mención a
    `--frames 3`, opción que ya no existe desde D-022.
  - P00-08 → «Cerrada en Linux; Windows pendiente». No había evidencia de una
    revisión visual del ejemplo mínimo, así que se hizo ahora: ejecutado con
    `DISPLAY=:1` (pantalla real), tecla derecha simulada durante 60
    fotogramas, captura revisada por el agente (marco, «Puntos: 0» y nave con
    transparencia en x = 333) y `Escape` cierra con código 0. Queda escrito
    que no hubo confirmación humana de ese ejemplo concreto.
  - P00-03 → «Sustituida por D-022», como ya decía su evidencia.
- **Contrato (D-029):** se renombró a `docs/contrato-api.md`, un solo
  documento vivo para todas las versiones; lo posterior a 0.1 lleva «desde
  0.2» y su decisión (se añadió la marca que faltaba a `push`, `pop` y
  `origin`, y «desde P02-06» pasó a «desde 0.2»). Se descartó dividirlo
  porque el orden del fotograma, los errores y las rutas son comunes.
  `docs/contratos-api-0.1.md` queda como página de traslado para que sigan
  funcionando los enlaces de entradas cerradas de esta bitácora.
- **Archivos:** `docs/contrato-api.md` (renombrado con `git mv`),
  `docs/contratos-api-0.1.md` (página de traslado), `docs/decisiones/README.md`
  (D-029), `docs/plan-0.0-0.1.md`, `docs/compatibilidad.md` (recuento actual
  de 153 pruebas, filas de Brinco y tutoriales, registros de antes de D-022
  marcados como históricos), `docs/referencia-api.md`, `README.md`,
  `AGENTS.md`, `PLAN_MAESTRO_PYPEX.md`, `pypex.md` (solo el enlace).
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 153 aprobadas;
  búsqueda de `contratos-api-0.1` fuera de la bitácora: solo quedan las
  menciones al nombre antiguo, a propósito.
- **Pendientes:** sin cambios: Windows (P01-05), licencia (P00-07), cierre con
  el botón de la ventana y Brinco con teclado real.

## 2026-12-12 · P03-01 y P03-02 · Plan de 0.3 y diseño de Fortín

- **Objetivo:** proponer cómo abordar 0.3 (sistemas avanzados) con el método
  de 0.1 y 0.2: un tercer juego decide qué API hace falta.
- **Archivos creados:** `docs/plan-0.3.md` (P03-01 a P03-09),
  `docs/diseno-defensa.md` (Fortín, defensa de torres: pantallas, controles,
  mapas, enemigos, torres, oleadas, interfaz, partículas, necesidades del
  motor, recursos, pruebas y criterios de aceptación).
- **Archivos modificados:** `docs/decisiones/README.md` (preguntas abiertas
  A-009, aprobación del juego, y A-010, física en 0.3), `README.md`,
  `PLAN_MAESTRO_PYPEX.md`.
- **Contenido clave:** el juego pide ratón (`px.mouse`, `mousepressed`),
  formas (`circle`, `line`), `TileMap.find_path`, partículas y, como mucho,
  texto alineado (`printf`); los botones se programan en el juego. No pide
  física, cámara, rotación ni componentes. Se propone no incluir física en
  0.3, con un caso de uso alternativo (torre «Rebotador») si el usuario la
  quiere.
- **Comprobación:** el mapa de ejemplo del diseño se validó con un script:
  20×13, filas iguales, camino de `S` a `C` de 27 casillas (864 px; un caracol
  tarda ≈ 22 s en cruzarlo).
- **Comandos:** sin cambios de código; no se ejecutaron pruebas nuevas.
- **Pendientes:** aprobación del usuario (A-009, A-010); se recomienda
  cerrar Windows (P01-05) antes de P03-03.

## 2026-12-12 · Aprobación de 0.3 y P03-03 · Ratón y formas (D-030 a D-032)

- **Aprobación:** el usuario respondió «procedamos» a la pregunta de aprobar
  Fortín y dejar la física fuera de 0.3. Registrado como D-030 (Fortín) y
  D-031 (sin física; cierra P03-07); A-009 y A-010 resueltas. P03-01 y P03-02
  cerradas.
- **Objetivo de P03-03:** saber dónde está el puntero, reaccionar a clics y
  dibujar círculos y líneas, como pide la sección 10 del diseño.
- **Archivos creados:** `src/pypex/mouse.py`, `tests/test_mouse.py` (10
  pruebas).
- **Archivos modificados:** `src/pypex/core.py` (funciones `mousepressed` y
  `mousereleased`; los eventos se recorren una sola vez y los avisos de
  teclado y ratón salen en su orden), `src/pypex/keyboard.py` (`_process`
  pasa a `_handle`, por evento; mismo comportamiento), `src/pypex/graphics.py`
  (`circle`, `line` y una función común para la transparencia de las formas),
  `src/pypex/__init__.py`, `docs/decisiones/README.md`,
  `docs/contrato-api.md`, `docs/referencia-api.md`, `docs/arquitectura.md`,
  `docs/plan-0.3.md`, `docs/diseno-defensa.md`, `docs/compatibilidad.md`,
  `PLAN_MAESTRO_PYPEX.md`, `README.md`.
- **API pública nueva:** `px.mouse.get_position`, `get_x`, `get_y`,
  `is_down`; funciones del juego `mousepressed(x, y, button)` y
  `mousereleased(x, y, button)`; `px.graphics.circle` y `px.graphics.line`.
  Botones con la numeración de LÖVE (Pygame usa 2 para el central y 3 para el
  derecho; se traducen).
- **Incidentes:** dos pruebas mías estaban mal: esperaban la lista de
  posiciones un fotograma tarde, y buscaban el borde del círculo en
  `x + radio` cuando Pygame lo pinta en `x + radio − 1` (comprobado con una
  superficie aparte).
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 163 aprobadas.
  Con ventana real (`DISPLAY=:1`), eventos de ratón publicados en la cola de
  Pygame: `mousepressed(100, 120, 2)` para el botón derecho, `is_down(2)`
  verdadero mientras se mantiene, `mousereleased` al soltar; captura con un
  círculo semitransparente y una línea que siguen al puntero, revisada a ojo.
- **Pendientes:** probar con un ratón físico; Windows; siguiente tarea P03-04
  (búsqueda de caminos).

## 2026-12-12 · P03-04 · Búsqueda de caminos (D-033)

- **Objetivo:** que los enemigos de Fortín encuentren el camino más corto
  hasta el castillo y lo recalculen cuando cambia el mapa.
- **Archivos creados:** `tests/test_pathfinding.py` (7 pruebas).
- **Archivos modificados:** `src/pypex/tilemap.py` (`find_path` y
  comprobación de casillas), `docs/decisiones/README.md` (D-033),
  `docs/contrato-api.md`, `docs/referencia-api.md`, `docs/plan-0.3.md`.
- **API pública nueva:** `TileMap.find_path(start, goal, solid="#")`.
- **Incidentes:** dos pruebas mías tenían datos mal: el camino de la sala de
  prueba mide 15 pasos, no 13 (hay que subir a la fila 0 para rodear la
  segunda pared), y la meta del laberinto caía sobre una pared. Se comprobó
  con el propio motor y se corrigieron los datos, no el código.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 170 aprobadas.
  Peor caso: laberinto de 30×20 con camino de 281 casillas, ≈ 0,4 ms por
  búsqueda (100 repeticiones). Mapa de ejemplo del diseño de Fortín: camino
  de 27 pasos (igual que el script del diseño); una torre en mitad del camino
  se rodea con otro camino de 27 pasos; una torre delante del castillo cierra
  el paso (`None`), que es lo que el juego deberá rechazar.
- **Pendientes:** Windows; en P03-08, medir el tiempo cuando muchos enemigos
  recalculan a la vez; siguiente tarea P03-05 (partículas).

## 2026-12-12 · P03-05 · Partículas (D-034)

- **Objetivo:** explosiones, polvo y chispas para Fortín (sección 9 del
  diseño), sin bajar de 60 FPS con muchas partículas.
- **Archivos creados:** `src/pypex/particles.py` (`ParticleSystem`),
  `tests/test_particles.py` (16 pruebas).
- **Archivos modificados:** `src/pypex/graphics.py`
  (`new_particle_system`; `draw` acepta un sistema de partículas y `x`, `y`
  valen 0 por defecto), `docs/decisiones/README.md` (D-034),
  `docs/contrato-api.md`, `docs/referencia-api.md`, `docs/arquitectura.md`,
  `docs/plan-0.3.md`.
- **API pública nueva:** `px.graphics.new_particle_system`, con `emit`,
  `update`, `count` y `clear`; `px.graphics.draw(system, x=0, y=0)`. El
  cambio de `draw` es compatible: solo añade valores por defecto.
- **Rendimiento:** dibujar cada partícula semitransparente en una capa nueva
  sería lento; cada sistema guarda los cuadrados ya preparados por tamaño,
  color y uno de 16 niveles de transparencia, y los reutiliza.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 186 aprobadas.
  2000 partículas en una ventana de 640×480 sin pantalla: ≈ 3,2 ms por
  fotograma (`update` + `draw`, media de 60). La prueba exige menos de 8 ms.
  Captura de una explosión y de una nube de polvo revisada a ojo.
- **Pendientes:** Windows; medir en el juego real con pantalla; siguiente
  tarea P03-06 (ayudas de interfaz).

## 2026-12-12 · P03-06 · Ayudas de interfaz y borrador de Fortín (D-035)

- **Objetivo:** añadir al motor solo lo que la interfaz de Fortín demuestre
  necesario (plan 0.3).
- **Evidencia previa:** Invasores y Brinco definen cada uno una función
  `centered` que mide el texto para centrarlo (la de Brinco cambia de fuente
  y la restaura); comprobar si el puntero está sobre un botón exigía
  `overlaps(Rect(x, y, 1, 1))`.
- **Archivos creados:** `tests/test_interface.py` (6 pruebas),
  `tests/test_defense.py` (9 pruebas), `games/defense/{__init__.py,main.py,README.md}`,
  `games/defense/maps/{1,2}.txt`.
- **Archivos modificados:** `src/pypex/graphics.py` (`printf`),
  `src/pypex/rect.py` (`Rect.contains`), `docs/decisiones/README.md` (D-035),
  `docs/contrato-api.md`, `docs/referencia-api.md` (sección de `printf` y
  receta de un botón), `docs/plan-0.3.md`, `README.md`.
- **API pública nueva:** `px.graphics.printf(text, x, y, width,
  align="left")` y `Rect.contains(x, y)`.
- **Borrador de Fortín:** menú de inicio, mapa con colores provisionales,
  panel con botones de torre (apagados sin oro), «Empezar oleada» y «×2» aún
  sin efecto, vista previa verde o roja con alcance y motivo, colocar y
  vender torres (sin cerrar el camino: se prueba con `set` y `find_path`) y
  menú de pausa. Los botones ocupan ≈ 35 líneas del juego.
- **Mapas:** 1 (camino de 27 pasos) y 2 (dos salidas: 26 y 25 pasos hasta el
  castillo), validados por prueba.
- **Incidentes:** el borrador no vaciaba las torres al reiniciar el mapa; se
  corrigió antes de probar.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 200 aprobadas.
  Sesión simulada con eventos de ratón: Jugar, dos ballestas (oro 60 → 20),
  intento de cerrar el paso rechazado («Bloquearía el camino.»), venta (+10),
  sin oro para una tercera, pausa y «Continuar». Capturas de inicio, vista
  previa roja y pausa revisadas a ojo.
- **Pendientes:** Windows; ratón físico; siguiente tarea P03-08 (juego
  completo).

## 2026-12-12 · P03-08 · Fortín completo

- **Objetivo:** el tercer juego de referencia jugable de principio a fin con
  la API pública (criterios de la sección 15 del diseño).
- **Archivos creados:** `games/defense/assets/{generate_assets.py,README.md}`
  y 14 imágenes; `games/defense/sounds/{generate_sounds.py,README.md}` y 7
  sonidos.
- **Archivos modificados:** `games/defense/main.py` (reescrito: oleadas,
  enemigos, torres, disparos, partículas, sonido, mapa superado, victoria y
  derrota), `games/defense/README.md`, `tests/test_defense.py` (23 pruebas),
  `docs/diseno-defensa.md` (nueva sección 16 con los ajustes),
  `docs/plan-0.3.md`, `docs/compatibilidad.md`, `README.md`,
  `PLAN_MAESTRO_PYPEX.md`.
- **API pública:** sin cambios.
- **Incidentes:**
  - El primer `draw` de la vista previa intentaba una torre semitransparente
    con `set_color`, que no afecta a los sprites: se dibuja opaca con un velo
    encima (anotado en el diseño).
  - «Bombarda 40» no cabía en su botón y se partía mal: el botón pone nombre y
    coste en dos líneas.
  - Comprobar una casilla costaba 1,4 ms con 7 enemigos; con el atajo «si no
    está en el camino de nadie, no puede cerrar nada» y una búsqueda por
    casilla de salida distinta, 0,26 ms de media.
  - Una torre podía encerrar a un enemigo con las salidas abiertas: ahora
    también se comprueba cada enemigo; prueba
    `test_an_enemy_is_never_left_without_a_path`.
  - Una prueba mía avanzaba después de la derrota y por eso el botón ya estaba
    activo; se corrigió la prueba (`advance(..., until="result")`).
- **Comandos y resultados:**
  - `.venv/bin/python -m pytest` → 215 aprobadas.
  - Bot (estrategia fija: dos ballestas por bombarda donde cubran más
    camino): gana con `dt` 0,1 (8 vidas al final del mapa 2), 1/30 y 1/60
    (10 vidas, 126 enemigos derrotados, 6949 fotogramas con dibujo, 29,6 s
    sin pantalla). Sin torres: derrota en la primera oleada.
  - Coste de los caminos en el mapa 2 con 16 enemigos: `why_not` 0,26 ms de
    media en las 260 casillas y 2,7 ms en la peor casilla; `map_changed`
    2,8 ms.
  - Capturas revisadas a ojo: inicio, mapa 1 y mapa 2 en la oleada 5 (con
    explosiones, barras de vida, virotes y balas), victoria y el panel.
- **Pendientes:** Windows; jugar con ratón real y escuchar los sonidos;
  siguiente tarea P03-09 (tutorial).

## 2026-12-12 · P03-09 · Tutorial de Fortín y referencia de 0.3

- **Objetivo:** que una persona pueda reconstruir Fortín siguiendo solo la
  documentación, con prueba de que el código del tutorial existe en los
  programas reales.
- **Archivos creados:** `docs/tutorial/fortin.md` (7 pasos),
  `examples/tutorial_fortin/{paso1_mapa,paso2_torres,paso3_enemigos,paso4_disparos,paso5_efectos,paso6_panel}.py`,
  `examples/tutorial_fortin/README.md`, copias de `assets/`, `sounds/` y
  `maps/1.txt`, `tests/test_tutorial_fortin.py` (10 pruebas).
- **Archivos modificados:** `docs/referencia-api.md` (cubre 0.1–0.3; sin
  «en desarrollo»), `docs/tutorial/README.md` y `docs/tutorial/brinco.md`
  (enlace al siguiente tutorial), `README.md`, `docs/compatibilidad.md`,
  `docs/plan-0.3.md` (P03-09 y 0.3 cerradas en Linux),
  `PLAN_MAESTRO_PYPEX.md`.
- **Cómo se hizo:** los pasos 3 a 6 copian funciones tal cual de
  `games/defense/main.py` cuando ya son las definitivas y usan versiones más
  sencillas cuando no (sin sonido, sin puntos, un grupo fijo de enemigos en
  lugar de oleadas). El texto del tutorial toma cada bloque de código de los
  pasos o del juego final; la prueba de deriva lo comprueba línea a línea.
- **Incidentes:** al extraer `ENEMIES` para el paso 3, el corte se quedaba en
  la primera `}` de la primera fila; se corrigió el extractor. Una prueba mía
  suponía que una sola ballesta derrota a los seis caracoles de la oleada 1 (derrota
  a tres); se corrigió la prueba.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 225 aprobadas.
  Pasos 1 y 6 ejecutados desde una carpeta fuera del repositorio con solo
  `assets/`, `sounds/` y `maps/`: arrancan y siguen en marcha. Captura del
  paso 6 en la oleada 2 revisada a ojo.
- **Pendientes:** que una persona siga el tutorial de principio a fin;
  Windows; licencia (P00-07). Con esta entrada, todas las tareas de 0.3 quedan
  cerradas en Linux.

## 2026-12-12 · P03-08 · Prueba manual de Fortín en Linux

- **Objetivo:** registrar la prueba manual pendiente de la entrada de P03-08.
- **Evidencia:** el usuario informa: «juego probado en linux». No comunicó
  fallos. Jugarlo exige el ratón real; el usuario no dijo nada concreto del
  sonido, así que no se da por comprobado por separado.
- **Archivos modificados:** `docs/compatibilidad.md` (fila de Fortín),
  `docs/plan-0.3.md` (P03-08 y pendientes de 0.3).
- **Pendientes:** Windows (P01-05); que una persona siga el tutorial de
  Fortín; licencia (P00-07).

## 2026-12-12 · P03-08 · Sonido de Fortín comprobado en Linux

- **Objetivo:** completar la entrada anterior, que dejaba el sonido sin
  confirmar.
- **Evidencia:** el usuario informa: «comprobado el sonido suena bien».
- **Archivos modificados:** `docs/compatibilidad.md` (fila de Fortín).
- **Pendientes:** Windows (P01-05); que una persona siga el tutorial de
  Fortín; licencia (P00-07).

## 2026-12-12 · P03-09 · Seguir el tutorial de Fortín solo con el texto

- **Objetivo:** el usuario pidió hacer el tutorial. Se siguió como lo haría
  un lector, escribiendo cada paso solo con lo que muestra el texto. Lo hizo
  el agente; sigue pendiente que lo haga una persona.
- **Hallazgo:** el texto solo mostraba entero el paso 1. Del 2 en adelante
  faltaban piezas que cambian entre pasos: paso 2, 6 (`PANEL_Y`,
  `START_GOLD`, `TOWERS`, `load`, `say`, `draw`); paso 3, 9 (entre ellas
  `import math`, sin la que el programa falla); paso 4, 2; paso 5, 6;
  paso 6, 8; paso 7, 19. Un lector solo con el texto obtenía `NameError`.
- **Corrección:** cada paso termina con «Para completar el paso»: una frase
  que explica qué más cambia y el código de cada pieza que faltaba. El
  paso 7 ya no remite a `main.py` para «el resto». El tutorial pasa de 876 a
  1551 líneas.
- **Pruebas nuevas** en `tests/test_tutorial_fortin.py`:
  - `test_the_text_alone_rebuilds_every_step`: reconstruye cada paso con los
    bloques de código del texto (el paso 1 entero y, en cada paso, sustituye
    o añade las funciones, constantes e `import` que muestra) y comprueba que
    contiene cada pieza del paso real y, en el 7, de `games/defense/main.py`.
  - `test_the_rebuilt_steps_run`: escribe los pasos 1 a 6 reconstruidos en
    una carpeta limpia con `assets/`, `sounds/` y `maps/` y los ejecuta con
    clics simulados.
- **Archivos modificados:** `docs/tutorial/fortin.md`,
  `tests/test_tutorial_fortin.py`.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 227 aprobadas.
- **Pendientes:** que una persona siga el tutorial; Windows.

## 2026-12-12 · P04-01 y P04-02 · Plan y diseño de 0.4 (propuestos)

- **Objetivo:** planificar 0.4, «Herramientas de desarrollo», a petición del
  usuario.
- **Evidencia reunida:** cuatro errores de principiante reproducidos con
  PyPex 0.3 en Linux (programas en la carpeta temporal de la sesión):
  `def updte(dt)` no avisa y el juego no se mueve; `def update():` sin `dt` da
  un `TypeError` en inglés que señala `core.py`; una ruta mal escrita da un
  buen mensaje pero sin sugerencia; olvidar `px.run()` termina en silencio.
  Además, el desarrollo de 0.2 y 0.3 necesitó unos diez programas sueltos para
  sacar capturas sin pantalla, hacer jugar a bots y medir tiempos.
- **Archivos creados:** `docs/plan-0.4.md` (P04-01 a P04-10),
  `docs/diseno-herramientas.md` (recorrido de referencia, comandos
  `new`/`run`/`doctor`/`version`, mensajes de error, recarga, rendimiento,
  pruebas).
- **Archivos modificados:** `docs/decisiones/README.md` (A-011 a A-014
  abiertas), `README.md`, `PLAN_MAESTRO_PYPEX.md`.
- **API pública:** ningún cambio todavía. El diseño propone no tocar la API
  de juego (sin `px.timer`) y mejorar solo los mensajes de `px.run()`.
- **Pendientes:** aprobación del usuario del plan, del diseño y de A-011 a
  A-014; Windows (P01-05) antes de programar el comando.

## 2026-12-13 · P04-01 y P04-02 · Aprobación del plan y del diseño de 0.4

- **Objetivo:** registrar la aprobación. El usuario respondió «impleméntala»
  a la pregunta de si aprobaba el plan, el diseño y las propuestas de A-011 a
  A-014. Se toma como aprobación de las cuatro propuestas tal como estaban.
- **Decisiones:** D-036 (comando `pypex`; resuelve A-011 a A-014) y D-037
  (mensajes de error y opciones de ejecución).
- **Archivos modificados:** `docs/decisiones/README.md` (A-011 a A-014 pasan
  a resueltas), `docs/plan-0.4.md`, `docs/diseno-herramientas.md`
  (estado y nueva sección 12, «Cambios al implementarlo»).
- **Aviso:** el plan recomendaba cerrar Windows (P01-05) antes de programar
  el comando. No se ha podido; todo lo de 0.4 está probado solo en Linux.

## 2026-12-13 · P04-03 · Comando `pypex` con `run` y `version`, y `python -m pypex`

- **Archivos creados:** `src/pypex/cli.py`, `src/pypex/__main__.py`.
- **Archivos modificados:** `pyproject.toml` (`[project.scripts] pypex =
  "pypex.cli:main"`), `src/pypex/__init__.py` (oculta el saludo de pygame-ce
  con `PYGAME_HIDE_SUPPORT_PROMPT`), `src/pypex/core.py` (`_runs`, para saber
  si el juego llamó a `px.run()`).
- **Cómo ejecuta:** `runpy.run_path` con `run_name="__main__"`, la carpeta
  del juego al principio de `sys.path` y `sys.argv` con el archivo, como
  `python main.py`. Si termina sin llamar a `px.run()`, lo dice con el código
  que falta y sale con 1. Si el juego falla, imprime la traza sin las líneas
  del lanzador (`cli.py` y `runpy`) y sale con 1. Ayuda y errores de uso de
  `argparse` traducidos al español mientras se usa (sin tocar el `argparse`
  de los juegos).
- **Comandos y resultados:** `.venv/bin/pip install -e . --no-deps` → crea
  `.venv/bin/pypex`; `pypex version` → `PyPex 0.0.0 · pygame-ce 2.5.8 · SDL
  2.32.10 · Python 3.12.3 · linux`; `python -m pypex --help` en español.
- **Incidente:** al añadir el `noqa` del `import` de `__init__.py`, el
  comentario se tragó `keyboard, mouse, tilemap`. Se vio al instante porque
  `pypex run games/defense` falló con `module 'pypex' has no attribute
  'tilemap'`. Corregido antes de seguir.

## 2026-12-13 · P04-04 · Mensajes de error accionables

- **Archivos creados:** `src/pypex/_hints.py`, `tests/test_hints.py`
  (20 pruebas).
- **Archivos modificados:** `src/pypex/core.py` (comprobación de parámetros
  y aviso de nombres parecidos antes de abrir la ventana; nota con la línea
  del juego al propagar un error), `src/pypex/graphics.py` y
  `src/pypex/audio.py` («¿Quisiste decir…?»; `px.tilemap.load` lo hereda de
  `graphics._require_file`), `docs/contrato-api.md` (sección «Mensajes de
  error (desde 0.4, D-037)»).
- **Los cuatro casos del diseño,** comprobados con `pypex run` sobre copias
  de la plantilla: `updte` → aviso con archivo y línea, y el juego sigue;
  `update()` → `TypeError` en español con archivo y línea antes de abrir la
  ventana; `assets/playr.png` → «¿Quisiste decir 'assets/player.png'?» más
  «En tu juego: …, línea 17, en load()»; sin `px.run()` → qué añadir.
- **Sin falsos avisos:** los tres juegos no dan ninguno (`update_towers`,
  `loader` o `drawing` no se confunden: umbral 0.85 y solo si falta la
  función de PyPex).
- **API pública:** las firmas no cambian. Cambia el texto de los errores, y
  una función del juego con parámetros incompatibles falla ahora antes de
  abrir la ventana, en vez de en el primer fotograma.

## 2026-12-13 · P04-05 · Ejecución sin pantalla

- **Archivos modificados:** `src/pypex/core.py` (`_Options` con `frames`,
  `fixed_step`, `screenshot` y `stats`, privada), `src/pypex/_pygame.py`
  (`fixed_dt`), `src/pypex/cli.py`, `tests/test_tutorial.py`
  (`test_step1_opens_and_closes` usa ahora `pypex run --headless --frames 2`
  en lugar de sustituir funciones internas).
- **Cambio respecto al diseño:** `--headless` también fija `dt` en 1/60 s sin
  esperar; sin eso la semilla no daba capturas iguales.
- **Pruebas:** los tres juegos arrancan 120 fotogramas sin pantalla y guardan
  una captura de 640×480. Con un juego que dibuja rectángulos al azar, la
  semilla 7 dos veces da los mismos bytes y la 8, otros. `--frames 25` da 25
  `update` con `dt` 1/60.
- **Captura revisada:** `pypex run games/defense --headless --frames 400
  --stats --screenshot fortin.png` muestra el título de Fortín con la caja de
  rendimiento.

## 2026-12-13 · P04-06 · `pypex new` y la plantilla

- **Archivos creados:** `src/pypex/plantilla/main.py` (50 líneas: personaje
  con flechas o WASD, Escape sale) y `src/pypex/plantilla/README.md`. No hay
  `__init__.py`: no es código importable. `assets/player.png` (32×32) lo
  dibuja `cli._draw_player` con formas de Pygame al crear el proyecto: es
  original y no hay binarios en el paquete.
- **Pruebas:** el proyecto creado funciona con `pypex run` y con
  `runpy`/`python main.py` (se mueve a la derecha y Escape cierra). Una
  carpeta con archivos queda intacta y sale con 1; una carpeta vacía sirve.
  Una ruta con espacios se muestra entre comillas en el mensaje.

## 2026-12-13 · P04-07 · `pypex doctor`

- **Archivo creado:** `src/pypex/_doctor.py`.
- **Entorno:** Python, PyPex y su carpeta, pygame-ce (versión y que no sea
  pygame), entorno virtual, comando `pypex` en el `PATH`, vídeo y sonido.
- **Proyecto, sin ejecutar:** sintaxis, llamada a `px.run()` (también
  `import pypex as otro` y `from pypex import run`), parámetros y nombres de
  las funciones (mismos textos que `px.run()`), recursos de `new_sprite`,
  `new_font`, `new_source` y `tilemap.load` con texto fijo o f-string, y filas
  de los mapas. **Ejecutando:** si no hubo errores, `pypex run --headless
  --frames 60` en otro proceso; sus avisos se añaden sin repetir los ya dados.
- **Resultados:** invasores, plataformas, defensa, el ejemplo mínimo, la
  plantilla y los 20 `paso*.py` de los tres tutoriales: sin avisos ni errores
  de proyecto. Los cuatro errores del diseño y un mapa irregular se detectan
  con archivo, línea y arreglo. Sale con 1 si hay errores y con 0 si solo hay
  avisos (cambio respecto al diseño, sección 12).

## 2026-12-13 · P04-08 · `--stats` y `--profile`

- **Archivo creado:** `src/pypex/_stats.py`.
- **`--stats`:** el bucle mide `update` y `draw` con `time.perf_counter`
  (también sin la opción: son dos lecturas de reloj) y dibuja la caja
  directamente en la superficie tras `draw()`, sin pasar por el estado de
  `graphics`. Una prueba por píxeles, con `translate(-300, -300)` en el
  juego, comprueba que la caja está en (4, 4) y que el resto de la imagen es
  idéntico.
- **`--profile`:** `cProfile` alrededor de todo el juego; se listan las 15
  funciones de archivos de la carpeta del juego con más tiempo total, sin
  `<module>` ni el motor.
- **Medido en Fortín** con ventana real x11: `pypex run games/defense
  --frames 150 --stats --screenshot ventana.png` → `62 FPS · update 0.0 ms ·
  draw 4.5 ms · peor 5.0 ms`; captura revisada. Con `--profile` sin pantalla,
  `draw_map` es lo que más pesa del título (400 fotogramas).

## 2026-12-13 · P04-09 · `--watch`

- **Implementación:** el proceso que vigila lanza `python -m pypex run …` sin
  `--watch`, revisa cada 0,5 s la fecha de modificación de `.py`, imágenes,
  sonidos, `.txt`, fuentes y `.json` de la carpeta (sin carpetas ocultas ni
  `__pycache__`), espera 0,2 s más para agrupar un guardado de varios
  archivos y reinicia el juego una vez. Si el juego termina o falla, lo dice y
  sigue esperando. Ignora la captura de `--screenshot`.
- **Prueba** (`tests/test_cli.py::test_watch_restarts_once_per_save_and_survives_errors`):
  arranca, se toca `main.py` → un solo reinicio; se escribe un error de
  sintaxis → se muestra y sigue; se arregla → vuelve a arrancar. También
  probado a mano en la carpeta temporal de la sesión.
- **No hecho:** P04-09b (A-012). La ventana no conserva su posición (diseño,
  sección 12).
- **Pendiente:** con ventana real y un editor de verdad, en Linux y Windows.

## 2026-12-13 · P04-10 · Guía de inicio rápido, referencia y recorrido

- **Archivos creados:** `docs/inicio-rapido.md`, `tests/test_cli.py`
  (23 pruebas), `tests/test_recorrido.py` (los siete pasos del diseño en una
  carpeta temporal).
- **Archivos modificados:** `docs/referencia-api.md` (sección «El comando
  `pypex`», novedades de 0.4 y errores frecuentes), `docs/contrato-api.md`
  (sección del comando), `docs/arquitectura.md`, `docs/compatibilidad.md`,
  `docs/tutorial/README.md`, `README.md`, `CONTRIBUTING.md`,
  `PLAN_MAESTRO_PYPEX.md`.
- **Comandos y resultados:** `.venv/bin/python -m pytest` → 271 aprobadas
  (antes, 227) en unos 50 s.
- **Pendientes:** que una persona haga el recorrido de la guía con ventana
  real; `--watch` con editor real; todo 0.4 en Windows (el comando en el
  `PATH` es lo más delicado); la licencia (P00-07) sigue bloqueando publicar.

## 2026-12-13 · P04-03 · Instalación limpia (evidencia añadida)

- **Comandos y resultados:** `pip wheel . --no-deps` → el wheel contiene
  `pypex/__main__.py`, `pypex/plantilla/main.py`, `pypex/plantilla/README.md`
  y `entry_points.txt`. En un entorno virtual nuevo, `pip install` del wheel
  crea `bin/pypex`; `pypex new` y `pypex run … --headless --frames 20` → código
  0; `python -m pypex version` → versiones. Solo Linux.

## 2026-12-13 · P05-01 y P05-02 · Plan y diseño de 0.5: estructura en lugar de Studio

- **Objetivo:** decidir qué es 0.5. En conversación, el usuario pidió
  respetar *code first* y entender «escenas e inspector» como organización
  del código, para que un juego no sea solo un `main.py`. Aprobó las tres
  formas de escena (módulo, diccionario, objeto), `push`/`pop` y los datos
  compartidos en un módulo propio («va las 3. si hagamosla compartir, ok me
  aprece, procedamos»). El caso de referencia (reorganizar Fortín) era la
  propuesta del agente y se tomó como aprobado con «procedamos».
- **Evidencia medida:** Invasores, 314 líneas y 7 preguntas por `state`;
  Brinco, 388 y 11; Fortín, 673 y 19, con `paused_from` para la pausa.
- **Decisiones:** D-038 (0.5 pasa a ser estructura; Studio, sin fecha) y
  D-039 (API de `px.scene`). D-006 anotada.
- **Archivos creados:** `docs/plan-0.5.md`, `docs/diseno-escenas.md`.
- **Archivos modificados:** `docs/decisiones/README.md`,
  `PLAN_MAESTRO_PYPEX.md` (hoja de ruta y estado), `README.md`.

## 2026-12-13 · P05-03 · `px.scene`

- **Archivos creados:** `src/pypex/scene.py`, `tests/test_scene.py`
  (8 pruebas).
- **Archivos modificados:** `src/pypex/core.py` (reparte avisos, `update` y
  `draw` a la escena de arriba / a todas; abre y cierra la pila con `run`),
  `src/pypex/graphics.py` (`_reset_transform`, usado antes de dibujar cada
  escena), `src/pypex/_hints.py` (`SCENE_PARAMETERS`; `enter` acepta
  cualquier parámetro), `src/pypex/__init__.py` (`px.scene`),
  `docs/contrato-api.md` (sección «Escenas»).
- **Incidente:** el aviso de nombres parecidos confundía `resumen` con
  `resume`. Para `enter`, `leave`, `pause` y `resume` solo vale ahora la
  coincidencia sin mayúsculas ni `_`; probado con `resumen` y `entra`.
- **API pública:** nuevo módulo `px.scene` (D-039); nada de lo anterior
  cambia.

## 2026-12-13 · P05-04 · Fortín organizado en escenas

- **Archivos creados:** `games/defense/datos.py`, `estado.py`,
  `recursos.py`, `interfaz.py`, `titulo.py`, `partida.py`, `pausa.py`,
  `mapa_superado.py`, `resultado.py`;
  `examples/tutorial_fortin/paso7_juego.py` (el `main.py` de 0.3, que pasa a
  ser el paso 7 del tutorial) y `examples/tutorial_fortin/maps/2.txt`.
- **Archivos modificados:** `games/defense/main.py` (40 líneas),
  `games/defense/README.md`, `tests/test_defense.py` (mismas 23 pruebas con
  escenas), `tests/conftest.py` (`defense(nombre)` importa los módulos de
  Fortín; `main` como `fortin_main`), `tests/test_hints.py`,
  `tests/test_tutorial_fortin.py` y `docs/tutorial/fortin.md` (el paso 7 es
  ahora `paso7_juego.py`; editado a mano, el script generador de la sesión
  anterior ya no es la fuente), `examples/tutorial_fortin/README.md`,
  `docs/diseno-defensa.md`.
- **Medidas:** preguntas por la pantalla, de 19 a 0 (quedan 4 por la fase de
  la partida); `paused_from` desaparece; `global`, de 25 a 28 repartidos (no
  mejora); archivo más largo, de 673 a 500 líneas.
- **Verificación:** el bot gana los dos mapas con `dt` 0,1 y 1/30; sin torres
  se pierde. Capturas sin pantalla del título, la pausa (partida congelada
  debajo, con caracol, torre y «+5») y «¡Mapa 1 superado!», revisadas.
- **Cambio visible:** el título dibuja el mapa 1 sin el panel inferior.
- **Incidentes:** una prueba nueva que comprobaba la pausa por píxeles
  capturaba la pantalla en el `draw` del juego, que va antes que las escenas;
  se retiró (lo cubre `tests/test_scene.py`). La prueba del botón «Jugar»
  esperaba el título en el primer fotograma, pero el clic llega antes del
  primer `update`; se añadió un fotograma vacío.

## 2026-12-13 · P05-05 · Guía de escenas y ejemplo

- **Archivos creados:** `docs/tutorial/escenas.md`, `examples/escenas/`
  (`main.py`, `titulo.py`, `juego.py`, `pausa.py`, `resultado.py`,
  `estado.py`: recoger monedas en 20 s), `tests/test_guia_escenas.py`
  (6 pruebas: el ejemplo con el comando, una partida entera con pausa, la
  pausa congela y deja ver la partida, cada línea de código de la guía existe
  en el código real, enlaces y `doctor`).
- **Aviso:** el ejemplo y Fortín usan nombres de archivo iguales (`titulo`,
  `pausa`…). Cada juego en su proceso no tiene problema; en las pruebas, la
  ayuda `example` los aísla en `sys.modules`. Probado en los dos órdenes.

## 2026-12-13 · P05-06 · `pypex doctor` con proyectos de varios archivos

- **Archivo modificado:** `src/pypex/_doctor.py`: lee todos los `.py` de la
  carpeta del juego (sin subcarpetas), busca los recursos en todos y revisa
  las funciones de cada archivo que se pasa a `px.scene.switch` o `push`.
  Con cero recursos fijos dice «ninguno».
- **Resultados:** Fortín, cinco escenas sin avisos y 4 recursos con nombre
  fijo; `examples/escenas`, cuatro escenas sin avisos.

## 2026-12-13 · 0.5 · Cierre en Linux

- **Comandos y resultados:** `.venv/bin/python -m pytest` → 285 aprobadas
  (antes, 271).
- **Documentación:** `docs/referencia-api.md` (sección `px.scene`, novedades
  y errores), `docs/arquitectura.md`, `docs/compatibilidad.md`, `README.md`.
- **Pendientes:** P05-07, que el usuario juegue a Fortín reorganizado y al
  ejemplo con ventana real; Windows (P01-05); licencia (P00-07).

## 2026-12-13 · P05-07 · Prueba manual de 0.5 en Linux

- **Objetivo:** registrar la prueba del usuario con ventana real de
  `pypex run games/defense` (Fortín en escenas: pausa, reiniciar mapa, paso
  al mapa 2) y `pypex run examples/escenas`.
- **Resultado:** el usuario informa: «todo va bien según mis pruebas». Sin
  fallos.
- **Archivos modificados:** `docs/compatibilidad.md`, `docs/plan-0.5.md`,
  `PLAN_MAESTRO_PYPEX.md`.
- **Pendientes:** Windows (P01-05) y licencia (P00-07).

## 2026-12-13 · P00-07 · Preguntas para la revisión legal de la licencia

- **Objetivo:** a petición del usuario (opción B), preparar lo que necesita la
  persona que revise la licencia. No resuelve P00-07: falta la revisión.
- **Archivo creado:** `docs/licencia-preguntas.md` (16 preguntas en seis
  grupos: permiso adicional, titularidad, partes que no son el motor,
  terceros, nombre y alternativa permisiva; y lo que debe responder el autor).
- **Archivo modificado:** `docs/licencia.md` (enlace).
- **Hechos comprobados para el documento:** el wheel de pygame-ce 2.5.8
  declara `License: LGPL v2.1` pero no incluye textos de licencia en
  `dist-info`; `pygame_ce.libs/` trae 28 bibliotecas compiladas (SDL2 y sus
  módulos, FreeType, HarfBuzz, mpg123, FluidSynth…); la fuente por defecto es
  `pygame/freesansbold.ttf` (GNU FreeFont, «Copyright 2002 Free Software
  Foundation»), usada por los tres juegos al llamar a `new_font` sin ruta.
- **Pendientes:** la revisión legal y las respuestas del autor (sección 4 del
  documento).

## 2026-12-13 · P00-07 · Primera revisión de la licencia recibida

- **Objetivo:** registrar la revisión que el usuario pegó en la conversación
  como respuesta a `docs/licencia-preguntas.md`. No adopta nada.
- **Archivo creado:** `docs/licencia-revision.md` (recomendación MPL-2.0 y
  licencias por componente, respuestas por grupo, observaciones del agente y
  decisiones pendientes del autor).
- **Archivos modificados:** `docs/decisiones/README.md` (A-002 anota la
  propuesta), `docs/licencia.md` (enlace).
- **Sin cambios:** `LICENSE`, `LICENSE.exception`, `pyproject.toml`, D-008.
- **Pendientes:** que el autor elija la licencia del motor y confirme la
  titularidad; después, nueva decisión que sustituya a D-008 y aplicación
  técnica.

## 2026-12-13 · P00-07 · Titularidad confirmada

- **Hecho:** el autor confirma en la conversación que los derechos de PyPex son
  suyos («los derechos son mios»), respondiendo a la advertencia de la revisión
  sobre una posible cesión al empleador (art. 28, Ley 1450 de 2011).
- **Archivo modificado:** `docs/licencia-revision.md` (decisión 3 cerrada).
- **Pendiente:** la elección de la licencia del motor.

## 2026-12-13 · P00-07 · Licencias adoptadas: MPL-2.0 y reparto por carpeta (D-040)

- **Objetivo:** aplicar la elección del autor (MPL-2.0 para el motor y el
  reparto propuesto para el resto), tras confirmar la titularidad.
- **Archivos creados:** `LICENSES/` (`MPL-2.0.txt` y `CC0-1.0.txt` de
  `/usr/share/common-licenses`; `CC-BY-4.0.txt` y `0BSD.txt` de
  `spdx/license-list-data`), `REUSE.toml`, `THIRD_PARTY_NOTICES.md`,
  `LICENSE` en `src/pypex/plantilla/` (0BSD), `examples/`, `games/` y `docs/`.
- **Archivos modificados:** `LICENSE` (ahora MPL-2.0), `pyproject.toml`
  (`license = "MPL-2.0 AND 0BSD"`, `license-files`, `authors`, hatchling
  ≥1.27 por PEP 639, sdist limitado a motor y avisos), cabecera SPDX en los 43
  `.py` de `src/pypex` y `tests`, `docs/licencia.md` (reescrito),
  `docs/decisiones/README.md` (D-040; D-008 sustituida; A-002 resuelta;
  abiertas A-015 nombre, A-016 fuente, A-017 DCO), `AGENTS.md`,
  `CONTRIBUTING.md`, `README.md`, `PLAN_MAESTRO_PYPEX.md`,
  `docs/plan-0.0-0.1.md` (P00-07 cerrada), `docs/compatibilidad.md`,
  `docs/licencia-revision.md`, `docs/licencia-preguntas.md`,
  `examples/minimal/assets/README.md`.
- **Archivo eliminado:** `LICENSE.exception`.
- **Comandos y resultados:**
  - `reuse lint` (reuse en un entorno aparte) → conforme con REUSE 3.3,
    227/227 archivos con licencia y copyright.
  - `python -m build` (entorno aparte) → wheel con `License-Expression:
    MPL-2.0 AND 0BSD`, `LICENSE`, `LICENSES/MPL-2.0.txt`, `LICENSES/0BSD.txt`
    y `THIRD_PARTY_NOTICES.md` en `dist-info/licenses/`; sdist solo con
    `src/pypex`, licencias, avisos, `README.md` y `pyproject.toml` (la
    primera versión arrastraba los `README.md` y `LICENSE` de subcarpetas;
    corregido con rutas ancladas `/…`).
  - `pytest` → todas aprobadas.
- **`pypex new`:** solo copia `main.py` y `README.md`; el `LICENSE` de la
  plantilla no llega a los juegos nuevos.
- **Pendientes:** A-015 (nombre, bloquea publicar en PyPI), A-016 (fuente
  OFL), A-017 (DCO); Windows (P01-05).

## 2026-12-13 · A-015, A-016, A-017 · Nombre del paquete, fuente por defecto y DCO

- **Objetivo:** resolver lo que faltaba tras D-040 («vayamos con lo que
  falta»). El autor eligió: paquete `pypex-engine`, Noto Sans Bold y DCO 1.1.
- **Hallazgo:** `pypex` ya existe en PyPI (biblioteca de polígonos 2D de
  mikecokina, 0.2.2, 12/02/2025; `curl https://pypi.org/pypi/pypex/json` → 200).
  `pypex-engine`, `py-pex` y `pypexengine` → 404. Búsqueda web de marcas: sin
  registros de «PyPex»; parecidos: `pygex` (motor sobre pygame), PEX.
- **D-041:** `pyproject.toml` `name = "pypex-engine"`; `import pypex` y el
  comando `pypex` no cambian. Reinstalado el entorno (`pip uninstall pypex`,
  `pip install -e ".[dev]"`) → `pip show pypex-engine` correcto.
- **D-042:** `src/pypex/fonts/NotoSans-Bold.ttf` (notofonts, hinted, 631 484
  bytes) y `LICENSES/OFL-1.1.txt`. `graphics._default_font(size)` la carga al
  0,6875 de `size` (factor de Pygame para su fuente); la usan `new_font()` sin
  ruta y `--stats`. Medida a `size=20` con el texto «Oro: 60  Vidas: 10
  ¡Mapa superado! Empezar oleada ÁÉÍÓÚñ»: ancho 413 px en ambas; alto de
  línea 15 → 20 px. Prueba nueva
  `tests/test_graphics.py::test_default_font_is_the_bundled_noto_sans_scaled_like_pygame`.
  Capturas antes/después (título de los tres juegos; partida, pausa y
  victoria de Fortín) revisadas: sin desbordes; el texto baja unos píxeles y
  se corrige el espaciado de la fuente anterior («Empez ar»).
- **D-043:** `CONTRIBUTING.md` exige `Signed-off-by` (DCO 1.1).
- **Otros archivos:** `REUSE.toml` (fuentes OFL-1.1), `THIRD_PARTY_NOTICES.md`,
  `pyproject.toml` (`MPL-2.0 AND 0BSD AND OFL-1.1`, sdist con OFL),
  `docs/decisiones/README.md` (D-041 a D-043; A-015 a A-017 resueltas; sin
  cuestiones abiertas), `docs/contrato-api.md`, `docs/referencia-api.md`,
  `docs/licencia.md`, `docs/compatibilidad.md`, `AGENTS.md`, `README.md`,
  `PLAN_MAESTRO_PYPEX.md`, `src/pypex/_stats.py`.
- **Comandos y resultados:** `pytest` → 286 aprobadas; `reuse lint` →
  conforme REUSE 3.3; `python -m build` → `pypex_engine-0.0.0` con la fuente y
  las cinco licencias en `dist-info/licenses/`; instalación limpia del wheel
  en un entorno nuevo + `pypex new` + `pypex run --headless --frames 20` →
  código 0, fuente cargada desde `site-packages/pypex/fonts/`.
- **Pendientes:** registrar la marca en la SIC es opcional y del autor;
  Windows (P01-05); publicar en PyPI solo cuando el autor lo pida.

## 2026-12-13 · Publicación · Preparación de `pypex-engine` 0.5.0 para PyPI

- **Objetivo:** el autor pidió publicar («publicalo»). Eligió versión 0.5.0 y
  un README propio para PyPI (el repositorio no tiene remoto público).
- **Archivos:** `PYPI.md` (nuevo: qué es, instalación, `pypex new`/`run`, un
  ejemplo, qué incluye y licencia, sin enlaces al repositorio);
  `pyproject.toml` (`version = "0.5.0"`, `readme = "PYPI.md"`, `keywords`,
  `classifiers`: Beta, Linux, Python 3.12, sin clasificadores de licencia por
  PEP 639); `src/pypex/__init__.py` (`__version__ = "0.5.0"`); `REUSE.toml`;
  `docs/compatibilidad.md`.
- **Comandos y resultados:**
  - el ejemplo de `PYPI.md` con `pypex run --headless --frames 30
    --screenshot` → código 0; captura revisada (texto y cuadrado).
  - `python -m build -o dist` → `pypex_engine-0.5.0-py3-none-any.whl`
    (383 438 bytes) y `pypex_engine-0.5.0.tar.gz` (369 754 bytes).
  - `twine check --strict dist/*` → PASSED los dos.
  - instalación limpia del wheel y del sdist en un entorno nuevo →
    `pypex version` → `PyPex 0.5.0 · pygame-ce 2.5.8 · SDL 2.32.10 ·
    Python 3.12.3 · linux`.
  - `reuse lint` conforme; `pytest` → 286 aprobadas.
- **Incidente evitado:** el primer borrador de `PYPI.md` decía «probada con
  Python 3.10 a 3.12»; solo hay evidencia de 3.12, corregido.
- **Pendiente:** la subida con `twine upload`, que necesita el token de PyPI
  del autor (no hay credenciales en el equipo).

## 2026-12-13 · Compatibilidad · Python 3.10 a 3.14 con el wheel 0.5.0

- **Objetivo:** `requires-python >=3.10` solo tenía evidencia en 3.12.
- **Comandos:** `uv venv -p 3.10|3.11|3.13|3.14`, instalación del wheel
  `pypex_engine-0.5.0` y `pytest` desde la raíz del repositorio.
- **Resultados:** 3.11.13, 3.13.15 y 3.14.7 → 286 aprobadas; 3.10.21 → 284
  aprobadas y 2 omitidas (`tests/test_hints.py:159` y `:177`, `add_note` es de
  3.11). pygame-ce 2.5.8 instala en las cinco versiones.
- **Archivos:** `pyproject.toml` (clasificadores 3.10–3.14), `PYPI.md`,
  `docs/compatibilidad.md`; `dist/` reconstruido (sobrescrito), `twine check`
  PASSED.

## 2026-12-13 · P10-01, P10-02, P10-03 · Plan de 1.0, política de versiones y CHANGELOG

- **Objetivo:** empezar 1.0 a petición del autor («trabajemos para la 1»).
- **Archivos creados:** `docs/plan-1.0.md` (P10-01 a P10-12, criterio de
  salida, A-018 a A-020), `CHANGELOG.md` (0.5.0 como primera versión
  publicada; sección «Sin publicar»).
- **Archivos modificados:** `docs/contrato-api.md` (sección «Política de
  versiones», D-045), `docs/decisiones/README.md` (D-044, D-045; abiertas
  A-018 a A-020), `PLAN_MAESTRO_PYPEX.md`, `README.md`, `REUSE.toml`.
- **Superficie pública medida:** `__all__` en los 6 módulos; los nombres sin
  `_` fuera de `__all__` (`graphics.DEFAULT_FONT_SIZE`,
  `tilemap.DEFAULT_TILE_SIZE`, `mouse.BUTTONS`, `keyboard.name`) quedan
  declarados internos.
- **Prueba de viabilidad para A-018 (sin código en el repositorio):**
  PyInstaller 6 `--onedir` con el wheel 0.5.0 en Python 3.12 sobre
  `games/invaders`:
  1. sin opciones extra, el juego exportado falla: `FileNotFoundError` de
     `pypex/fonts/NotoSans-Bold.ttf` (PyInstaller no recoge los datos del
     paquete);
  2. con `--collect-data pypex` y `--add-data` de `assets` y `sounds`:
     carpeta de 38 MB, arranca con `env -i` (sin el Python del proyecto) y
     sigue en marcha a los 4 s (`timeout` → 124);
  3. la carpeta no lleva ningún texto de licencia de Python, pygame-ce, SDL ni
     PyPex (solo el `LICENSE` de la plantilla, que sobra). Confirma P10-07.
- **Verificación:** `reuse lint` conforme.
- **Pendientes:** decisiones A-018, A-019 y A-020 del autor; subida de 0.5.0.

## 2026-12-13 · D-048 · Historial reescrito con el correo anónimo antes de publicar

- **Objetivo:** el autor eligió que su correo personal no aparezca en el
  repositorio público. Los 53 commits tenían ese correo como autor y como
  quien confirma.
- **Comandos:** copia completa previa con `git bundle create … --all`
  (fuera del repositorio); `git filter-branch --env-filter` cambiando solo
  ese correo por `173072002+epimient@users.noreply.github.com`; borrado de
  `refs/original`, `git reflog expire --expire=now --all`, `git gc
  --prune=now`. `git config user.email` del repositorio cambiado a la
  dirección anónima para los commits siguientes.
- **Resultado:** `git log --all --format='%ae%n%ce'` → 106 apariciones, todas
  de la dirección anónima. Ningún archivo versionado contenía el correo.
  Contenidos, mensajes y fechas sin cambios.
- **Equivalencias:** las entradas anteriores citan los identificadores
  antiguos; esta tabla da el nuevo de cada uno, en orden.

| Antiguo | Nuevo | Antiguo | Nuevo |
| --- | --- | --- | --- |
| `c4279ab` | `b1e98aa` | `36da0f2` | `d6a749b` |
| `b27904e` | `68f930a` | `ffec984` | `ccda29b` |
| `1ab9d5c` | `fbe7f1a` | `d94b45d` | `fd65509` |
| `7a662ed` | `e3c17d2` | `aa3e131` | `b146634` |
| `4747055` | `64c0ee2` | `92cae6f` | `32060c4` |
| `1af0505` | `67d4721` | `1236077` | `3229375` |
| `01d08cb` | `2400ebd` | `1e81651` | `e1f2269` |
| `b7ede92` | `c49f2bb` | `23bca39` | `b28ba6e` |
| `538f5d5` | `c25f2e1` | `a447607` | `3e09632` |
| `d92024c` | `d49b2c3` | `b736315` | `895e420` |
| `a83d220` | `312871b` | `04c3477` | `509974a` |
| `8e95dd2` | `2f21f52` | `1e72201` | `6390887` |
| `2738829` | `5adba09` | `4d9aa00` | `45ccbfb` |
| `eaf81a5` | `d0a3c8b` | `b90a93c` | `194ef40` |
| `071f7c9` | `3cd3d2a` | `fe1c90b` | `ae37b46` |
| `6d87148` | `be0e209` | `ea6c267` | `0b54425` |
| `12d3a91` | `60a9aef` | `788d145` | `41a3e81` |
| `a58ff1a` | `d5af830` | `2a4763c` | `4967f9b` |
| `deb82c4` | `9fdfe35` | `79b7eea` | `d5bd4e6` |
| `7416a3d` | `f199218` | `fb7ddbf` | `e9615de` |
| `8011164` | `dd40491` | `06e98bb` | `5aec789` |
| `7c5184f` | `64dd1a7` | `8d1519f` | `d68bfa1` |
| `ed02951` | `b61c1bd` | `8e2cbe0` | `192005e` |
| `b2eeae7` | `2c284fe` | `10e2ef6` | `2106f5e` |
| `e12b3b1` | `3168d7c` | `2217ddd` | `923adc3` |
| `8c4c5b0` | `b4eecb3` | `d22f396` | `cc37ac5` |
| `ff5d751` | `db8fddf` | | |

## 2026-12-13 · P10-08 · Primera ejecución en Windows: rutas con barras duplicadas

- **Contexto:** primera ejecución de `.github/workflows/pruebas.yml` en
  `https://github.com/epimient/pypex` (ejecución 49085234196, commit
  `03875fa`). Linux 3.10–3.14 y «Paquete y licencias»: todo verde.
  Windows 3.10–3.14: **3 fallos idénticos** en las cinco versiones
  (`test_audio.py::test_bad_volume_and_missing_file`,
  `test_graphics.py::test_missing_sprite_names_path_and_game_folder`,
  `test_tilemap.py::test_load_errors`); el resto aprobadas (3.10 con sus 2
  omitidas).
- **Causa (error real del motor, no de las pruebas):** los mensajes de
  recurso no encontrado formateaban las rutas con `!r`; en Windows `repr`
  duplica cada `\`, así que el jugador leía `'C:\\Users\\…'`.
- **Corrección:** `src/pypex/graphics.py`, `src/pypex/audio.py` (rutas entre
  comillas sin `repr`) y `src/pypex/_hints.py` (la sugerencia usa
  `as_posix()`). `CHANGELOG.md` actualizado.
- **Verificación local:** `pytest` → 286 aprobadas en Linux. Windows: se
  comprueba en la siguiente ejecución.

## 2026-12-13 · P10-08 · Windows en verde

- **Ejecución 49085631582** (commit `7e39635`, con la corrección de rutas):
  los 11 trabajos en verde: Linux y Windows con Python 3.10–3.14 y «Paquete
  y licencias». Es la primera evidencia de PyPex en Windows (P01-05 abierta
  desde 0.1). Falta la prueba manual en un PC con Windows.
- **Archivos:** `PYPI.md` (Windows por pruebas automáticas), `pyproject.toml`
  (clasificador Windows; `[project.urls]` al repositorio público),
  `CHANGELOG.md` (la corrección de Windows entra en 0.5.0, aún sin subir),
  `docs/compatibilidad.md`.

## 2026-12-13 · P10-04 · Revisión final de la API (hecha; cambios pendientes de aprobación)

- **Objetivo:** revisar cada nombre público antes de congelar la API.
- **Método:** volcado con `inspect` de `__all__` de `pypex` y de los 6
  módulos, firmas y métodos públicos de cada clase; lectura de `clear`,
  `TileMap.move`/`find_path` (`solid`), atributos de `Sprite`, `Font`,
  `Quad`, `Rect`; uso de `TileMap.width` en juegos y tutoriales (ninguno).
- **Archivo creado:** `docs/revision-api-1.0.md`: todo se mantiene salvo
  C1 (`clear()` sin argumentos usa el color de fondo), C2 (atributos de
  `Sprite`, `Font` y `Quad` de solo lectura) y C3 (los constructores de las
  clases exportadas no son API). Carencias aditivas F1 (pantalla completa),
  F2 (rotar y escalar), F3 (timer), F4 (`textinput`, rueda), F5 (`quit`).
- **Pendiente:** aprobación del autor de C1–C3 y de qué carencias entran en
  1.0.

## 2026-12-13 · P10-04 · Cambios de la revisión de la API aplicados (sustituye el pendiente de la entrada anterior)

- **Objetivo:** aplicar lo que el autor aprobó de `docs/revision-api-1.0.md`:
  C1–C3 y las carencias F1–F5.
- **Decisiones:** D-049 (`clear()` con el color de fondo; atributos de
  `Sprite`, `Font` y `Quad` de solo lectura; constructores fuera de la API),
  D-050 (`px.window`), D-051 (girar y escalar en `draw`), D-052
  (`px.timer`), D-053 (`textinput`, `wheelmoved`, `quit`).
- **Cambio de API pública:** módulos nuevos `px.window` y `px.timer`;
  parámetros nuevos solo por nombre en `graphics.draw`; tres funciones del
  juego nuevas. Cambios de comportamiento: `clear()` sin argumentos y
  asignar atributos de solo lectura (`AttributeError`). Marcados «desde 0.6».
- **Archivos creados:** `src/pypex/window.py`, `src/pypex/timer.py`,
  `tests/test_api_1_0.py` (17 pruebas).
- **Archivos modificados:** `src/pypex/_pygame.py` (modo de ventana con
  `SCALED | FULLSCREEN`, `set_size`, `set_title`), `core.py` (abre y cierra
  `timer` y `window`, `timer._tick(dt)`, `quit` antes de cerrar;
  `CALLBACKS` sale de `_hints.PARAMETERS`), `graphics.py`, `keyboard.py`
  (`TEXTINPUT`), `mouse.py` (`MOUSEWHEEL`), `scene.py` (`quit` de la escena
  de arriba), `_hints.py`, `__init__.py`; `docs/contrato-api.md` (también
  arregla la tabla de `px.graphics`, que una frase partía en dos),
  `docs/referencia-api.md`, `docs/arquitectura.md`,
  `docs/decisiones/README.md`, `docs/revision-api-1.0.md`, `README.md`,
  `CHANGELOG.md`.
- **Comandos:** `.venv/bin/python -m pytest -q` → 303 pasan (286 + 17);
  `uvx reuse lint` → conforme con REUSE 3.3; `pypex doctor games/invaders`
  → sin errores (el aviso de PATH ya estaba).
- **Incidentes:** tres pruebas nuevas fallaron por expectativas mías, no por
  el motor: `dt` se limita a 0,1; `scale_y` copia a `scale_x` (como LÖVE),
  así que `scale_x=-1` también refleja en vertical; la utilidad `frames`
  ejecuta un fotograma más tras `px.quit()`. Se corrigieron las pruebas.
- **Verificación visual:** captura con `--headless` de 8 naves giradas de
  45° en 45° con escala 2 alrededor de su centro: giran en sentido horario y
  el centro queda en el punto marcado. Pantalla completa en X11 real
  (Linux): `get_fullscreen()` → `True` y la resolución sigue en 600×300.
- **Pendientes:** pantalla completa, rueda y escritura con teclado real en
  Windows (P10-08); jugar a mano la escritura con acentos en Linux.

## 2026-12-13 · P10-04 · Evidencia de integración continua

- Commit `f578ca2`: ejecución 49087313910 de `pruebas.yml` en verde, los 11
  trabajos (ubuntu y windows × Python 3.10–3.14, y «Paquete y licencias»).
  Las 17 pruebas nuevas pasan también en Windows (sin pantalla real).

## 2026-12-13 · Publicación · Etiqueta v0.5.0 en GitHub

- A petición del autor, `git push origin v0.5.0`: la etiqueta apunta a
  `f7d493f` (el commit de la 0.5.0 construida en `dist/`), comprobado con
  `git ls-remote --tags origin`.
- Pendiente: subir la 0.5.0 a PyPI (lo hace el autor con twine) y
  comprobar `pip install pypex-engine`.

## 2026-12-13 · Documentación · Menos referencias a LÖVE

- **Objetivo:** a petición del autor, que la documentación no dé la
  impresión de copia. Se quitan los «como en LÖVE» y «equivale a
  `love.…`» de la documentación para usuarios y de las docstrings (que se
  ven con `help()`), y se deja un único reconocimiento explícito, con
  enlace, en `README.md` y `PYPI.md` (sección «Inspiración»: PyPex es
  independiente y no contiene código de LÖVE).
- **Archivos modificados:** `README.md`, `PYPI.md`, `pyproject.toml`
  (palabra clave `love2d` quitada), `CHANGELOG.md`, `CONTRIBUTING.md`,
  `docs/referencia-api.md`, `docs/contrato-api.md`, `docs/arquitectura.md`,
  `docs/tutorial/README.md`, `brinco.md`, `fortin.md`,
  `games/invaders/README.md` y las docstrings y comentarios de
  `src/pypex/` (`__init__`, `core`, `cli`, `audio`, `keyboard`, `mouse`,
  `graphics`, `particles`, `timer`, `window`).
- **Sin tocar, a propósito:** el registro interno (decisiones, bitácora,
  planes, diseños, revisión de la API, plan maestro), que explica por qué se
  decidió cada cosa; las pruebas. Ninguna firma ni comportamiento cambia.
- **Comandos:** `pytest -q` → 303 pasan; `uvx reuse lint` → conforme.
- **Nota:** los archivos de la 0.5.0 ya construidos en `dist/` llevan el
  `PYPI.md` anterior («al estilo de LÖVE» en la primera línea); el cambio se
  verá en PyPI desde la siguiente versión.

## 2026-12-15 · P10-05, P10-06, P10-07 · `pypex export` en Linux con avisos de licencia

- **Objetivo:** con el diseño aprobado por el autor (D-054), exportar un juego
  a una carpeta que se abre sin Python y que lleva las licencias de todo.
- **Archivos creados:** `src/pypex/_export.py` (nombre del juego, copia de
  archivos, PyInstaller `--onedir`, tabla `COMPONENTS`/`LIBRARIES`, regla de
  seguridad, `LICENCIAS/` y `AVISOS.txt`), `tests/test_export.py` (26 rápidas
  y 2 de exportación real con `PYPEX_PRUEBA_EXPORT=1`), nueve textos en
  `src/pypex/_licencias/` (PyPex MPL, Noto OFL, SDL2_ttf, OpenSSL, Expat, XZ,
  bzip2, GPL-3.0 y excepción de ejecución de GCC; origen en su `README.md`).
- **Archivos modificados:** `src/pypex/cli.py` (orden `export`, revisa como
  `doctor` antes), `pyproject.toml` (extra `export = ["pyinstaller>=6.10"]`),
  `.github/workflows/pruebas.yml` (trabajo «Exportar» en ubuntu y windows que
  sube el `.zip` de Invasores como artefacto), `.gitignore` (`exportado/`),
  `docs/contrato-api.md`, `docs/referencia-api.md`,
  `docs/diseno-empaquetado.md` (aprobado; diferencias anotadas),
  `docs/decisiones/README.md` (D-054), `CHANGELOG.md`.
- **Evidencia (Ubuntu 24.04, Python 3.12.3 del sistema, PyInstaller 6.22.3):**
  primera exportación de prueba: 79 bibliotecas en `_internal/`; seis sin
  texto (SDL2_ttf y las del sistema), que se añadieron. `pypex export` de
  Invasores, Brinco, Fortín y el ejemplo de escenas: los cuatro arrancan con
  `env -i` (sin variables de Python) y siguen vivos a los 4 s; Fortín abre
  su ventana en X11 real. Invasores: 38 MB, 20 MB en `.zip`, 33 textos en
  `LICENCIAS/`. Rueda construida con `pyproject-build`: 34 textos y el extra
  `export`. `pytest -q` → 329 pasan, 2 omitidas;
  `PYPEX_PRUEBA_EXPORT=1 pytest tests/test_export.py -k exported` → 2 pasan.
- **Incidentes:** un bucle de comprobación mío leía `$?` después de otras
  órdenes y daba salida 0; repetido bien, los cuatro siguen vivos (124).
  `reuse lint` solo falla por `course_videogame/`, del autor, sin seguimiento
  y fuera de este trabajo.
- **Pendientes:** que la integración continua exporte en Windows (las
  bibliotecas de Windows no están probadas y pueden faltar textos); prueba
  manual en un PC con Windows (P10-08); guía «Publica tu juego» (P10-10).

## 2026-12-15 · P10-06, P10-08 · Bibliotecas de la integración continua y de Windows

- **Incidente:** la ejecución 49696596106 (commit `04352a8`) falló en el
  trabajo «Exportar» de los dos sistemas por la regla de seguridad, como debía:
  en Ubuntu, `libzstd.so.1` (lo trae el Python de `setup-python`); en Windows,
  `select.pyd` y `unicodedata.pyd` (biblioteca estándar suelta en
  `_internal/`, sin `_` delante), `VCRUNTIME140.dll`, `VCRUNTIME140_1.dll`,
  `ucrtbase.dll` y 42 `api-ms-win-*.dll`.
- **Corrección:** `.pyd` sueltos en `_internal/` → Python; componentes
  `zstd` (`LICENSE` de Zstandard `v1.5.5`) y `msvc` (`PC/crtlicense.txt` de
  CPython 3.12: el aviso que el Python de Windows da para el código
  distribuible de Microsoft). Cinco casos nuevos en `tests/test_export.py`.
- **Comandos:** `pytest -q tests/test_export.py` → 31 pasan, 2 omitidas.

## 2026-12-15 · P10-06, P10-08 · Exportación verde en Linux y Windows

- Ejecución 49696984656 (commit `4dd998a`): todos los trabajos en verde,
  también «Exportar · ubuntu-latest» y «Exportar · windows-latest». En los
  dos, Invasores y el ejemplo de escenas se exportan, llevan sus licencias y
  el ejecutable sigue vivo a los 3 s sin las variables de Python
  (`SDL_VIDEODRIVER=dummy`).
- Artefactos descargables 14 días: `invasores-Windows` (14 MB) e
  `invasores-Linux` (32 MB).
- **Pendiente:** abrir el `.zip` de Windows en un PC con Windows real, con
  pantalla y sonido (P10-08).

## 2026-12-15 · Publicación · pypex-engine 0.5.0 en PyPI

- El autor subió desde su terminal `dist/pypex_engine-0.5.0-py3-none-any.whl`
  y `dist/pypex_engine-0.5.0.tar.gz` (construidos el 13 de diciembre desde la
  etiqueta `v0.5.0`; `twine check` → PASSED) con
  `python -m twine upload dist/pypex_engine-0.5.0*`. El token no pasó por la
  conversación. https://pypi.org/project/pypex-engine/0.5.0/
- **Incidente:** el primer intento dio `403 Forbidden` (token mal pegado); el
  nombre seguía libre (`/pypi/pypex-engine/json` → 404). El segundo subió los
  dos archivos.
- **Verificación:** entorno virtual limpio con Python 3.12 en Linux:
  `pip install pypex-engine==0.5.0` → `pypex.__version__ == "0.5.0"`;
  `pypex new juego` y `pypex run juego --frames 30` con SDL `dummy` → salida 0.
- **Observación:** `pypex --version` no existe (error «opciones
  desconocidas»); la versión se consulta con `python -c "import pypex;
  print(pypex.__version__)"`.
- **Pendiente:** limitar el token de PyPI al proyecto `pypex-engine`.

## 2026-12-15 · P10-10 · Guía «Publica tu juego»

- **Objetivo:** del juego terminado a una página de itch.io, con lo que exigen
  las licencias (plan 1.0).
- **Creado:** `docs/publica-tu-juego.md`: revisión previa (`pypex doctor`,
  rutas relativas, recursos ajenos), exportación, Windows y Linux, tabla de
  obligaciones de licencia, página de itch.io campo a campo (Draft,
  Restricted, Public), qué ve quien descarga (SmartScreen, `chmod +x`),
  versiones nuevas y `butler`, y problemas frecuentes.
- **Modificado:** `README.md` (punto 6 de «Empieza aquí»; «aún no está
  publicado» → enlace a PyPI), `PYPI.md` (enlace a la guía),
  `docs/referencia-api.md` (enlace desde `pypex export`), `CHANGELOG.md`,
  `docs/licencia.md` y `docs/inicio-rapido.md` (se instala con
  `pip install pypex-engine`; antes decía que no estaba publicado).
- **Verificación:** `pypex export games/invaders` en Linux → nombres, salida
  y tamaños citados en la guía (38 MB la carpeta, 20 MB el `.zip`); el `.zip`
  conserva el permiso de ejecución (`0o755`). Los mensajes de error citados
  existen en `src/pypex/_export.py`. `pytest` → 334 pasan, 2 omitidas.
  `reuse lint` solo marca archivos sin registrar del autor (`DESIGN.md`,
  `assets/`, `course_videogame/`), ninguno de este commit.
- **Corrección a la entrada anterior:** la versión se consulta con
  `pypex version` (existe); lo que no existe es `pypex --version`.
- **Sin comprobar:** los pasos dentro de la web de itch.io (nombres de los
  campos tomados de la web de itch.io, que puede cambiar) y `butler`. Se
  comprueban cuando el autor suba Invasores en borrador, y en P10-11.

## 2026-12-15 · Publicación · Versión 0.6.0 preparada

- **Objetivo:** que las pruebas externas (P10-08, P10-11) y la guía «Publica
  tu juego» usen una versión publicada con `pypex export`, y que el
  `AVISOS.txt` de los juegos exportados enlace el código exacto.
- **Commit `3fda7e8` («Versión 0.6.0»):** `pyproject.toml` y
  `src/pypex/__init__.py` → `0.6.0`; `CHANGELOG.md` (sección `[0.6.0] -
  2026-12-15`, `[Sin publicar]` vacía); `PYPI.md` (versión 0.6, ventana,
  tiempo, giro y `pypex export` en «Qué incluye»); `docs/referencia-api.md`
  («Novedades de 0.6») y `docs/contrato-api.md` (vigente de 0.1 a 0.6).
  Etiqueta `v0.6.0` sobre ese commit.
- **Comandos:**
  - `pytest` → 334 pasan, 2 omitidas.
  - `git archive HEAD` en una carpeta aparte y `pyproject-build -o dist` →
    `pypex_engine-0.6.0-py3-none-any.whl` y `pypex_engine-0.6.0.tar.gz`, sin
    archivos sin registrar del autor. `twine check` → PASSED. La rueda lleva
    los textos de `_licencias/`, el extra `export` (`pyinstaller>=6.10`) y
    `License-Expression: MPL-2.0 AND 0BSD AND OFL-1.1`.
  - Entorno limpio con la rueda y `[export]`: `pypex version` → 0.6.0;
    `pypex new juego6` y `pypex export juego6` → `AVISOS.txt` dice «PyPex
    0.6.0» y enlaza `tree/v0.6.0`; el ejecutable sigue vivo a los 4 s con
    `env -i` y SDL `dummy`.
- **Pendiente:** el autor sube a PyPI con
  `python -m twine upload dist/pypex_engine-0.6.0*`.

## 2026-12-15 · Publicación · pypex-engine 0.6.0 en PyPI

- El autor subió `dist/pypex_engine-0.6.0*` (entrada anterior) desde su
  terminal. https://pypi.org/project/pypex-engine/0.6.0/
- **Verificación:** entorno limpio en Linux con Python 3.12:
  `pip install "pypex-engine[export]==0.6.0"` desde PyPI → `pypex version`
  dice 0.6.0; `pypex new` y `pypex export` crean el `.zip`, y su
  `AVISOS.txt` enlaza `tree/v0.6.0`.

## 2026-12-16 · P10-09 · Web pública de PyPex

- **Objetivo:** leer la documentación sin clonar el repositorio, con la
  identidad de `DESIGN.md` (autor) y un menú tipo lanzador de escritorio
  inspirado en el de Omarchy (diseño propio, sin código ni recursos suyos).
- **Creado:**
  - `web/build.py`: convierte 12 `.md` públicos (inicio rápido, tutoriales,
    escenas, referencia, contrato, publica tu juego, licencia, preguntas,
    compatibilidad y `CHANGELOG.md`) con markdown-it-py y Pygments; los
    enlaces a `.md` publicados van a su página y el resto a GitHub; genera
    `indice.json` para el menú y deja todo en `_site/`.
  - `web/plantilla.html`, `web/inicio.html`, `web/404.html`,
    `web/estilos.css` (tokens de `DESIGN.md` §12) y `web/web.js`: barra
    superior con cinco espacios numerados; lanzador con `Ctrl K`, `/` o la
    marca (niveles grupo → página → secciones, búsqueda sin tildes,
    `↑ ↓ ⏎ → ← Esc`); portada con el contorno del logo trazado, barrido,
    campo de píxeles que reacciona al puntero, tres ventanas en mosaico y
    terminal que escribe salidas reales de `pypex`. Sin animaciones con
    `prefers-reduced-motion`.
  - `web/capturas.py` y `web/img/{invaders,platformer,defense}.png`: los
    tres juegos jugados con eventos simulados y capturados sin pantalla.
  - `web/fuentes/`: VT323, IBM Plex Mono e IBM Plex Sans (woff2 latín de
    Fontsource, OFL 1.1). `web/img/favicon.svg`: la P del logotipo
    (isotipo provisional). `web/requirements.txt`.
  - `.github/workflows/web.yml`: construye y publica en GitHub Pages en cada
    cambio de `main`.
  - `LICENSES/LicenseRef-PyPex-Marca.txt`: logotipo reservado como marca.
- **Añadido al repositorio a petición del autor:** `DESIGN.md` (CC BY 4.0) y
  `assets/PYPEX_logo.svg` (marca reservada).
- **Modificado:** `REUSE.toml`, `docs/licencia.md` (filas del logotipo y de
  la web), `docs/decisiones/README.md` (D-055), `.gitignore` (`_site/`).
- **Verificación:** `python web/build.py` → 12 páginas, portada, 404 e
  índice (149 entradas). Chrome sin ventana con Puppeteer a 1440×900 y
  390×844: animaciones, menú con teclado (entrar en «Aprende», buscar
  «sonido» → `px.audio` y los pasos de sonido) y sin errores de JavaScript.
  Comprobador propio: todos los enlaces internos y anclas existen, y los
  enlaces a GitHub apuntan a archivos registrados. `pytest` → 334 pasan,
  2 omitidas. `reuse lint` en una copia limpia del índice → conforme.
- **Pendiente:** el autor activa Pages (Settings → Pages → Source: GitHub
  Actions); después, enlazar la web desde `README.md` y `PYPI.md`. Sin
  probar en Firefox, Safari ni con lector de pantalla.

## 2026-12-16 · P10-09 · Web publicada y enlazada

- El autor activó GitHub Pages (Source: GitHub Actions). Se relanzó la
  ejecución 49725607814 del flujo «Web» (la primera falló con 404 porque
  Pages no estaba activado): «Construir» y «Publicar» en verde.
- **Verificación en https://epimient.github.io/pypex/:** portada,
  `docs/referencia/` e `indice.json` → 200; en Chrome, `Ctrl K` abre el menú
  con 9 opciones; `/no-existe/` → 404 con estilos; sin errores de
  JavaScript ni peticiones fallidas.
- **Enlaces:** `README.md` («Empieza aquí» lleva a la web), `PYPI.md` (los
  enlaces de documentación van a la web) y `pyproject.toml`
  (`[project.urls]`: Documentación, Código, Registro de cambios). La página
  de PyPI cambia con la próxima versión publicada.
- Con esto P10-09 cumple su criterio: la documentación se lee sin clonar nada
  y los enlaces de `PYPI.md` apuntan allí.

## 2026-12-16 · P10-09 · Corrección: `pyproject.toml` inválido

- **Incidente:** el commit `aaea995` dejó claves sin comillas con tildes
  (`Documentación`, `Código`) en `[project.urls]`; TOML no las admite y
  `pytest` no arrancaba («Expected '=' after a key»). Se subió sin ver ese
  error porque el resultado de `pytest` se leyó mal (salida vacía).
- **Corrección:** claves entre comillas. `tomllib` lee el archivo;
  `pytest` → 334 pasan, 2 omitidas.

## 2026-12-16 · P10-11, P10-12 · Bloque A: preparar la 1.0

- **Objetivo:** dejar listo lo que no depende de las pruebas externas.
- **Creado:**
  - `docs/cambios-1.0.md`: pasar un juego de 0.5 a 1.0 (hasta 0.6.0). Cinco
    puntos que pueden afectar: funciones propias `quit`, `textinput` o
    `wheelmoved` (comprobado: una `quit` propia que devuelve `True` impide
    cerrar el juego con 0.6), `clear()` sin argumentos usa el fondo,
    `clear` con uno o dos números da `TypeError`, atributos de solo lectura
    y constructores fuera de la API. Tabla de novedades con enlaces.
  - `docs/prueba-externa.md` y `.github/ISSUE_TEMPLATE/prueba.yml`: qué
    hace, anota y envía quien prueba (P10-08 y P10-11).
- **Repaso de documentación desactualizada:** `README.md` (cabecera con el
  logotipo; decía «motor 2D en planificación» y «prototipo 0.0»; ahora
  estado de 0.6.0, web e instalación; dos guías nuevas en «Empieza aquí»),
  `CONTRIBUTING.md` (decía que no había integración continua ni
  distribución), `docs/contrato-api.md` y `docs/inicio-rapido.md` (Windows
  pendiente, «PyPex 0.4»), `docs/compatibilidad.md` (sección 0.6.0).
  `CHANGELOG.md`: web y guías en `[Sin publicar]`.
- **Web:** las dos guías nuevas se publican; `web/build.py` comprueba los
  enlaces internos y anclas y termina con error si hay alguno roto
  (probado inyectando dos enlaces rotos: los detecta). La integración
  continua genera la web en el trabajo «Paquete y licencias».
- **Comandos:** `python web/build.py` → sin enlaces rotos; `pytest` → 334
  pasan, 2 omitidas; YAML de la plantilla y del flujo válidos.
- **Sin cambios de API.**

## 2026-12-16 · Bloque B (0.7, sin publicar) · Guardado, sistema, acabado gráfico, ventana y mandos

- **Objetivo:** cubrir las carencias principales de `docs/comparacion-love.md`
  con funciones nuevas y opcionales. Diseño en `docs/diseno-bloque-b.md`,
  aprobado por el autor el 16/12/2026 con salida en 0.7.0 antes de la 1.0.
- **Decisiones:** D-056 (`px.save`, `px.system`), D-057 (grosor, recorte y
  mezcla), D-058 (icono y tamaño del escritorio), D-059 (`px.gamepad`; amplía
  el alcance de 1.0). Contrato y referencia actualizados («desde 0.7»).
- **Creado:** `src/pypex/save.py`, `src/pypex/system.py`,
  `src/pypex/gamepad.py`, `tests/test_save_system.py`,
  `tests/test_graphics_0_7.py`, `tests/test_gamepad.py`,
  `docs/diseno-bloque-b.md`.
- **Modificado:** `src/pypex/__init__.py` (exporta `gamepad`, `save`,
  `system`), `core.py` (abre y cierra `save` y `gamepad`; reparte los eventos
  del mando), `_hints.py` (parámetros de `gamepad*`), `graphics.py` (todo lo
  que se dibuja pasa por `_blit`, que aplica la mezcla), `particles.py`
  (`_render` recibe la función de dibujar), `window.py`;
  `tests/test_api_1_0.py` (la lista de `px.window` ahora se comprueba como
  subconjunto); `docs/referencia-api.md`, `docs/contrato-api.md`,
  `docs/decisiones/README.md`, `CHANGELOG.md`.
- **Compatibilidad:** sin cambios en lo que ya existía. Mezcla y recorte se
  anulan cada fotograma; el grosor empieza en 1.
- **Incidente:** Pyright señaló que, con un mando desconectado (hueco `None`
  en la lista), un evento sin `instance_id` se tomaba por ese mando. Corregido
  antes de las pruebas; la prueba `test_a_new_gamepad_takes_the_free_number`
  manda una tecla después de desconectar.
- **Comandos:** `pytest` → 354 pasan, 2 omitidas (20 pruebas nuevas). Los tres
  juegos con `pypex run --headless --frames 120` → salida 0.
  `python web/build.py` → sin enlaces rotos. `reuse lint` en una copia
  limpia → compatible. Sistema: Ubuntu 24.04, Python 3.12.3, pygame-ce 2.5.8.
- **Pendiente:** probar `px.gamepad` con un mando real (las pruebas simulan
  los eventos de SDL), ver `"add"` y `"multiply"` en una pantalla real,
  ponerle `set_icon` a un juego de ejemplo, Windows en integración continua
  con este commit, y publicar 0.7.0 cuando el autor lo pida.

## 2026-12-16 · Bloque B (0.7) · Probador de mandos

- **Objetivo:** que el autor pueda probar `px.gamepad` y los modos de mezcla
  con un mando real (pendiente de la entrada anterior).
- **Creado:** `examples/mandos/main.py` (0BSD): muestra los mandos
  conectados, los botones pulsados, las palancas y gatillos, y los últimos
  avisos; la palanca, la cruceta o las flechas mueven una luz que se mezcla
  con franjas de colores; A o Espacio cambia entre `"alpha"`, `"add"` y
  `"multiply"`.
- **Modificado:** `tests/test_gamepad.py` (el ejemplo arranca con
  `--headless`), `docs/referencia-api.md` (cómo comprobar un mando).
- **Verificado:** captura con un mando simulado (A y X pulsados, palanca
  izquierda a 20000 → `LX +0.54`, gatillo derecho a fondo → `RT +1.00`,
  mezcla `"add"`); el texto cabe en 640×480. `pytest tests/test_gamepad.py`
  → 7 pasan.
- **Pendiente:** la prueba con un mando real, que hace el autor.

## 2026-12-16 · Bloque B (0.7) · Primera prueba con un mando real

- **Mando:** PDP Rock Candy Wired Controller for Nintendo Switch, USB
  (`0e6f:0187`), Ubuntu 24.04, pygame-ce 2.5.8 / SDL 2.32.10. SDL lo reconoce
  como mando de juego con su propia tabla de botones.
- **Resultado (el autor con `examples/mandos`):** botones correctos, incluido
  el de abajo (B en Switch) → `"a"`; cruceta, `+`/`−`, L/R y palanca
  izquierda bien. Sin cambiar nada de `px.gamepad`.
- **ZL, ZR y palanca derecha «no salían»:** grabación de eventos sin traducir
  (script temporal fuera del repositorio): SDL envía ZL/ZR como ejes 4 y 5,
  con solo dos valores (0 o 32767), y la palanca derecha como ejes 2 y 3.
  Grabación con `px.gamepad` en cada fotograma: `LT`/`RT` pasan de 0 a 1 y
  vuelven a 0 al soltar. El motor funcionaba; el ejemplo solo los mostraba
  como un número pequeño y la palanca derecha no movía nada.
- **Cambio en `examples/mandos/main.py`:** la palanca derecha mueve una
  segunda luz; barras para los gatillos; aviso «Gatillo … apretado» al pasar
  de 0,5 (los gatillos son ejes, no llaman a `gamepadpressed`). Captura con
  eventos simulados correcta; `pytest tests/test_gamepad.py` → 7 pasan.
- **Pendiente:** que el autor vea la palanca derecha en el ejemplo (por SDL ya
  se ve que llega por el mismo camino que la izquierda); probar un mando de
  Xbox o PlayStation y Windows.

## 2026-12-16 · Bloque B (0.7) · Mando real: palanca derecha confirmada

- El autor confirma con `examples/mandos` (commit `c398352`) que la luz azul
  sigue a la palanca derecha del Rock Candy de Switch. Con esto quedan
  probados con un mando real todos los botones, las dos palancas y los dos
  gatillos de `px.gamepad` en Linux.
- **Pendiente:** un mando de Xbox o PlayStation y Windows.

## 2026-12-16 · Versión 0.7.0 preparada

- **Objetivo:** publicar en PyPI lo nuevo de 0.7 (bloque B), por petición del
  autor tras probar el mando.
- **Commit de la versión:** `pyproject.toml` y `__init__.py` a 0.7.0;
  `CHANGELOG.md` con la sección `[0.7.0] - 2026-12-16`; «sin publicar»
  retirado de la referencia y el contrato; `PYPI.md` (mandos, guardado,
  acabado), `README.md` (estado), `CONTRIBUTING.md`,
  `docs/cambios-1.0.md` (hasta 0.7.0, con las novedades). Etiqueta `v0.7.0`.
- **Comandos:** `pytest` → 355 pasan, 2 omitidas; `web/build.py` sin enlaces
  rotos; paquetes construidos desde `git archive HEAD` con
  `uvx --from build pyproject-build`; `twine check` → PASSED en los dos; el
  wheel lleva `gamepad.py`, `save.py`, `system.py` y los textos de licencia.
- **Entorno limpio:** instalar el wheel → `pypex version` da «PyPex 0.7.0 ·
  pygame-ce 2.5.8 · SDL 2.32.10 · Python 3.12.3 · linux»; `pypex new` y
  `pypex run --headless --frames 30` → 0. Con `[export]`: exportado, el
  ejecutable sigue vivo a los 4 s con `env -i` y sin pantalla, así que
  PyInstaller incluye `pygame._sdl2.controller` (que ahora se carga en cada
  `px.run`); `AVISOS.txt` dice 0.7.0.
- `docs/compatibilidad.md`: sección 0.7.0.
- **Pendiente:** que el autor suba `dist/pypex_engine-0.7.0*` a PyPI y
  comprobarlo desde PyPI; mando de Xbox o PlayStation; Windows real.

## 2026-12-16 · pypex-engine 0.7.0 publicado en PyPI

- El autor subió `dist/pypex_engine-0.7.0*` con twine.
- **Comprobado desde PyPI:** la API JSON da versión 0.7.0 con el wheel y el
  sdist (pip tardó un minuto en verla). En un entorno nuevo,
  `pip install "pypex-engine[export]==0.7.0"` → `pypex version` da
  «PyPex 0.7.0 · pygame-ce 2.5.8 · SDL 2.32.10 · Python 3.12.3 · linux»;
  `pypex new` y `pypex run --headless --frames 30` → 0; `px.gamepad` y
  `px.save` presentes; `pypex export` → el ejecutable sigue vivo a los 4 s
  con `env -i` y sin pantalla.
- **Pendiente:** mando de Xbox o PlayStation; Windows real (P10-08).

## 2026-12-16 · Invasores guarda el récord (`px.save`)

- **Objetivo:** primer uso real de `px.save` (D-056) en un juego de ejemplo,
  a petición del autor.
- **Modificado:** `games/invaders/main.py` (`load_record()` lee el récord y
  devuelve 0 si falta, está dañado o no es un entero no negativo; `finish()`
  lo guarda al terminar la partida si se supera; portada, marcador y
  resultado lo muestran, con «¡Nuevo récord!»), `games/invaders/README.md`,
  `docs/diseno-space-invaders.md` (nota de 0.7; las reglas no cambian).
- **Pruebas:** `tests/conftest.py` gana el fixture automático
  `save_folder`: todas las pruebas guardan en una carpeta temporal
  (`PYPEX_SAVE_DIR`); sin él, las pruebas que ejecutan Invasores sin
  `--headless` habrían escrito en `~/.local/share`. Nuevas en
  `tests/test_invaders.py`: el récord se guarda al ganar y se lee en la
  siguiente partida; un archivo dañado o con otro tipo da 0.
- **Comandos:** `pytest` → 357 pasan, 2 omitidas; `~/.local/share` sin
  carpeta de Invasores tras las pruebas; capturas del resultado y del
  marcador con récord correctas; `web/build.py` sin enlaces rotos.
- **Pendiente:** el tutorial de Invasores (`examples/tutorial`) no incluye el
  récord; la captura de la web es anterior.

## 2026-12-16 · Mando en los tres juegos de ejemplo

- **Objetivo:** usar `px.gamepad` (D-059) en Invasores, Brinco y Fortín, a
  petición del autor.
- **Invasores y Brinco:** la palanca izquierda o la cruceta de cualquier
  mando dan el mismo `axis` que las flechas (`gamepad_axis()`, umbral 0,5);
  `gamepadpressed` traduce `A` a `keypressed("space")` y `Start` a
  `"space"`/`"return"`; en Invasores, `A` mantenido dispara como Espacio; en
  Brinco, soltar `A` corta el salto como soltar Espacio. Portadas con «Con
  mando: palanca o cruceta y A».
- **Fortín:** `interfaz.py` gana un cursor de mando (`pointer()`,
  `move_cursor`, `use_mouse`, `draw_cursor`, dibujado al final de
  `draw_buttons`); `main.py` lo mueve en `update` (mover el ratón le
  devuelve el control) y convierte `A`/`B` en clics de
  `px.scene.current()`; `partida.py` añade atajos (`X` oleada, `Y` ×2,
  `L`/`R` torre, `Start` pausa) y `pausa.py`, `Start` para continuar.
- **Documentación:** README de los tres juegos (tablas de controles con
  columna de mando), `docs/tutorial/brinco.md` (portada nueva y una idea en
  «¿Y ahora qué?»), `CHANGELOG.md` en `[Sin publicar]`.
- **Incidente:** `test_tutorial_code_matches_the_real_programs` falló porque
  cambié la línea de `keyreleased` que cita el tutorial; se dejó como estaba y
  la comprobación del mando pasó a `gamepadreleased` (con un `shortcut:` para
  el caso, sin importancia, de soltar Espacio con `A` aún pulsado).
- **Comandos:** `pytest` → 362 pasan, 2 omitidas (5 nuevas en
  `tests/test_gamepad_juegos.py`: Invasores empieza, se mueve y dispara;
  Brinco salta, corta el salto y corre con la cruceta; Fortín lleva el cursor
  hasta «Jugar» y lo pulsa con `A`; atajos `R` y `Start`).
  `pypex doctor` en los tres → «todo bien». Capturas de las tres portadas y
  del cursor de Fortín sobre «Jugar» revisadas. `web/build.py` sin enlaces
  rotos.
- **Pendiente:** que el autor lo juegue con su mando; en Fortín el cursor no
  oculta el puntero del sistema.

## 2026-12-16 · Diseño de la física con pymunk (para 1.1)

- **Objetivo:** proponer la integración de un motor de física, a petición del
  autor, sin cambiar el alcance de la 1.0.
- **Creado:** `docs/diseno-fisica.md` (propuesta pendiente de aprobación; sin
  decisión registrada todavía). Fase 1: extra `pypex-engine[physics]` con
  `pymunk>=7.4,<8`, `pypex export` que reconoce sus licencias, guía y
  ejemplo. Fase 2: `px.physics`, capa fina al estilo de LÖVE, con acceso a
  `pymunk.Space`. Tres preguntas abiertas para el autor.
- **Evidencia** (Ubuntu 24.04, Python 3.12.3, entorno limpio con
  `pypex-engine[export]==0.7.0`): PyPI da pymunk 7.4.0 (24/11/2026, MIT,
  paquetes para 3.10 a 3.14 en Linux, Windows y macOS; depende de cffi).
  Instalado: pymunk 7.4.0, Chipmunk 2.4.1, cffi 2.1.1. Un juego con pymunk
  directo → `pypex run --headless --frames 60` sale con 0. `pypex export` se
  detiene: «llevaría bibliotecas sin su aviso de licencia… `_chipmunk.abi3.so`».
  Tamaños: `_chipmunk.abi3.so` 3,1 MB, `_cffi_backend` 0,35 MB.
- **Incidente:** el primer borrador estimaba «pocos cientos de kB» sin
  medirlo; corregido con la medida antes del commit.
- **Sin cambios de código ni de API.**

## 2026-12-16 · Tutorial de Invasores: paso 10, guardar el récord

- **Objetivo:** que el tutorial llegue al juego actual, que desde `9707c37`
  guarda el récord (pendiente anotado en esa entrada).
- **Modificado:** `docs/tutorial/README.md`: paso 10 «Guardar el récord»
  (variables `record` y `new_record`, `load_record()` con el porqué de
  tolerar un archivo dañado, `load()`, `finish()` guardando al terminar la
  partida, las tres pantallas, dónde queda el archivo y la carpeta temporal
  de `--headless`); la introducción y el paso 8 dicen ahora paso 10; el final
  avisa de que el juego terminado tiene además mando; «¿Y ahora qué?»
  propone guardar más cosas con `px.save`. `docs/inicio-rapido.md`: «10
  pasos».
- **Comandos:** `test_tutorial_code_matches_the_real_programs` pasa: cada
  línea de código del paso 10 está tal cual en `games/invaders/main.py`, y
  ese código lo prueban `tests/test_invaders.py` (guardar, leer y archivo
  dañado). `pytest` → 362 pasan, 2 omitidas; `web/build.py` sin enlaces rotos.
- **Sin cambios de código.** El paso 10 no tiene archivo propio en
  `examples/tutorial/`, igual que los pasos 8 y 9.

## 2026-12-16 · Repaso de documentación tras 0.7

- **Objetivo:** responder al autor si todo está al día y sincronizado.
- **Desactualizado y corregido:**
  - `docs/plan-1.0.md`: los mandos seguían «fuera de alcance» (entraron por
    D-059; la física queda para 1.1, con su diseño); P10-07 nombraba
    `licenses/` y `THIRD_PARTY_NOTICES.txt` en vez de `LICENCIAS/` y
    `AVISOS.txt` (D-054); nueva sección «Avance (16/12/2026)».
  - `docs/diseno-bloque-b.md` y D-059: decían que faltaba el mando real; ya
    probado.
  - `docs/publica-tu-juego.md`: «nuevo en 0.6» → «existe desde 0.6».
  - `web/inicio.html`: la cuadrícula de módulos no tenía `px.gamepad`,
    `px.save` ni `px.system` (ahora 12 tarjetas) y `px.graphics` menciona la
    mezcla.
- **Comandos:** búsqueda de textos que tratan 0.6 como actual (solo quedaba
  el de la guía); `web/build.py` sin enlaces rotos; captura con Puppeteer a
  1440×900 de la cuadrícula, sin errores de JavaScript; `git fetch`: `main`
  igual a `origin/main` antes de este commit.
- **Sin tocar (del autor):** cambios sin commit en `README.md` (entrada
  «PyPex frente a LÖVE») y `docs/bitacora.md` (cuatro entradas del 15/12),
  y los archivos sin seguimiento `docs/comparacion-love.md` y
  `course_videogame*`.
- **Pendiente:** la captura de Invasores de la web es anterior al récord.

## 2026-12-15 · Ventana · Escalado en modo ventana

- **Objetivo:** corregir que los juegos se vieran demasiado pequeños en
  pantallas grandes. La ventana se abría con el tamaño lógico exacto
  (`640×480`, `432×243`…), sin ampliación; solo la pantalla completa usaba
  `SCALED`.
- **Archivos modificados:** `src/pypex/_pygame.py` (el modo ventana usa
  `pygame.SCALED` y la pantalla completa añade `FULLSCREEN`),
  `docs/contrato-api.md`, `docs/referencia-api.md`, `CHANGELOG.md`.
- **Comportamiento:** la resolución lógica y `get_width()`/`get_height()` no
  cambian; Pygame elige el múltiplo entero que quepa en el monitor. El ratón
  sigue dando coordenadas del juego y las capturas de `--screenshot`
  conservan la resolución lógica.
- **Comandos:** `.venv/bin/python -m pytest -q` → 303 pasan. Prueba con
  ventana X11 real: `px.run("Prueba de escala", 640, 480)` abre una ventana de
  1280×960; `px.run("Pong", 432, 243)` abre 1728×972; en ambos casos
  `px.graphics.get_width()` devuelve la resolución lógica.
- **Pendientes:** comprobar el escalado en Windows y en un monitor HiDPI real.

## 2026-12-15 · Ventana y Pong · Suavizado y código sin clases

- **Objetivo:** corregir la pixelación que introdujo el escalado de ventana y
  adaptar el Pong de la clase 0 a las reglas del motor: funciones y
  diccionarios, sin programación orientada a objetos.
- **Archivos modificados:** `src/pypex/_pygame.py` (`SDL_RENDER_SCALE_QUALITY=1`
  por defecto: la ventana se amplía con filtrado lineal y el texto deja de
  verse pixelado), `course_videogame/pong/main.py` (reescrito con funciones y
  diccionarios, resolución 1280×720, fuentes de 24 y 96),
  `course_videogame/lecture_0_pong_pypex.md` (misma adaptación sin clases),
  `docs/contrato-api.md`, `docs/referencia-api.md`, `CHANGELOG.md`.
- **Comportamiento:** la resolución lógica no cambia y `get_width()`/
  `get_height()` devuelven la pedida. Un juego de pixel art puede pedir
  `SDL_RENDER_SCALE_QUALITY=0` antes de importar PyPex.
- **Comandos:** `.venv/bin/python -m pytest` → 303 pasan.
  `pypex run course_videogame/pong --headless --frames 60 --screenshot ...` y
  `pypex doctor course_videogame/pong` → todo bien.
- **Verificación con ventana real (X11, 1920×1080):** Pong abre a 1280×720 y
  el texto se ve nítido; una prueba a 432×243 se amplía a 1728×972 con
  filtrado lineal, sin bordes de píxel.
- **Pendientes:** comprobar el escalado en Windows y en un monitor HiDPI real;
  decidir si el filtrado lineal debe ser configurable por juego.

## 2026-12-15 · Ventana y Pong · Reversión del escalado y Pong a 1280×720

- **Objetivo:** atender la revisión del autor: el escalado automático de la
  ventana pixelaba los juegos y el Pong estaba escrito con clases. Esta
  entrada sustituye a la anterior («Suavizado y código sin clases»).
- **Decisión:** se revierte el escalado de ventana; vuelve el comportamiento
  de D-050 (solo la pantalla completa usa `pygame.SCALED`). El tamaño grande
  se consigue en el propio juego: Pong se diseña a 1280×720, así que la ventana
  es grande y el texto es nítido sin ampliar nada.
- **Archivos modificados:** `src/pypex/_pygame.py` (revertido),
  `docs/contrato-api.md`, `docs/referencia-api.md`, `CHANGELOG.md` (revertidos),
  `course_videogame/pong/main.py` (1280×720, funciones y diccionarios),
  `course_videogame/lecture_0_pong_pypex.md`.
- **Comandos:** `.venv/bin/python -m pytest` → 303 pasan.
  `pypex run course_videogame/pong --headless --frames 60 --screenshot ...` y
  `pypex doctor course_videogame/pong` → todo bien.
- **Verificación con ventana real (X11, 1920×1080):** la ventana de Pong mide
  1280×720 (sin decoración) y el texto se ve nítido, sin píxeles ampliados.
- **Pendientes:** Windows y HiDPI. Los demás juegos de ejemplo conservan su
  resolución de diseño (640×480); si también deben verse mayores, conviene
  decidir una política de escalado antes de tocar el motor.

## 2026-12-15 · Documentación · Informe PyPex frente a LÖVE

- **Objetivo:** dejar por escrito qué le falta a PyPex respecto a un motor
  consolidado (LÖVE), para decidir el trabajo posterior a 1.0 sin cambiar el
  alcance acordado en D-044.
- **Archivos creados:** `docs/comparacion-love.md` (estado, fuentes, tabla de
  los 21 módulos de LÖVE con su equivalente en PyPex, huecos con coste
  aproximado, lo que PyPex aporta de más, qué se puede hacer hoy por género,
  prioridades propuestas y límites del informe).
- **Archivos modificados:** `README.md` (entrada 27 del índice «Empieza aquí»;
  la guía de contribución pasa a 28).
- **Evidencia usada:** listado de `src/modules` de `love2d/love` (rama `main`,
  21 módulos) y última versión estable 11.5 (3/12/2023) por la API de GitHub;
  recuento local con `wc -l` de `src/pypex` (3.340 líneas, 11 módulos);
  `grep` de `joystick`, `physics`, `shader`, `canvas`, `touch`, `blend` y
  `scissor` en `src/pypex` para confirmar qué no existe.
- **Decisiones aplicadas:** D-044 (fuera de 1.0: Studio, web, móviles, mandos,
  física y ejecutable único) y D-040 (documentación CC BY 4.0; no hace falta
  cabecera por archivo, la carpeta está anotada en `REUSE.toml`).
- **Verificación:** los enlaces internos del informe apuntan a archivos
  existentes (`referencia-api.md`, `diseno-empaquetado.md`); no se ejecutaron
  pruebas porque no se tocó código. `reuse` no está instalado en este entorno,
  así que la comprobación de licencias queda pendiente.
- **Pendientes:** revisar el informe cuando cambie un módulo público o el
  alcance de 1.0; la comparación usó la rama `main` de LÖVE, no la 11.5
  estable, y los costes en líneas son estimaciones.

## 2026-12-16 · Informe PyPex frente a LÖVE actualizado a 0.7 y entradas del 15/12

- **Objetivo:** a petición del autor, poner al día `docs/comparacion-love.md`
  y subirlo al repositorio con su entrada del índice del README y las cuatro
  entradas de la bitácora anteriores.
- **Entradas del 15/12 movidas aquí:** las cuatro entradas de arriba
  («Escalado en modo ventana», «Suavizado y código sin clases», «Reversión
  del escalado y Pong a 1280×720» e «Informe PyPex frente a LÖVE») estaban
  sin commit e insertadas en medio del archivo; se añaden al final, sin
  cambiar su texto, para respetar que la bitácora solo crece por el final.
  Las dos primeras quedaron revertidas por la tercera, como ella misma dice.
  `course_videogame/`, que citan, no está en el repositorio.
- **Informe actualizado:** estado de 0.7.0; tabla de módulos con
  `px.gamepad`, `px.save` y `px.system`, y `love.graphics` y
  `love.window` con lo nuevo; tabla de huecos cerrados con el coste real
  medido (`gamepad.py` 168 líneas, `save.py` 139, `system.py` 49, unas
  130 en `graphics.py` y 30 en `window.py`); lo que sigue faltando; «Qué se
  puede hacer hoy» y prioridades al día; 14 nombres públicos y unas 4.100
  líneas (`cat src/pypex/*.py | wc -l` → 4141).
- **README:** entrada «PyPex frente a LÖVE» del autor en el índice.
- **Pendiente:** la captura de Invasores de la web sigue siendo anterior al
  récord, por decisión del autor.

## 2026-12-16 · D-060 · Física con pymunk, fase 1 (para 0.8)

- **Objetivo:** el autor aprobó `docs/diseno-fisica.md`: fase 1 adelantada a
  0.8, fase 2 (`px.physics`) en 1.1 con choques en `world.set_callbacks`.
  Hecha la fase 1: juegos con pymunk que también se exportan. Sin API nueva.
- **Archivos:**
  - `pyproject.toml`: extra `physics = ["pymunk>=7.4,<8"]`.
  - `src/pypex/_export.py`: componentes `pymunk` (pymunk y Chipmunk2D, MIT)
    y `cffi` (cffi MIT-0 y libffi MIT); `component_of` reconoce
    `pymunk/…` y `_cffi_backend…`, que antes se habría tomado por un módulo
    de Python por ir suelto en `_internal`.
  - `src/pypex/_licencias/`: `LICENSE.pymunk.txt` y `LICENSE.cffi.txt` de
    los paquetes instalados (pymunk 7.4.0, cffi 2.1.1);
    `LICENSE.chipmunk2d.txt` y `LICENSE.libffi.txt` de sus repositorios
    (`gh api`). libffi va enlazada dentro de `_cffi_backend` (`nm -D`: 15
    símbolos `ffi_`), por eso su aviso. Origen anotado en su `README.md`.
  - Nuevos `examples/fisica/main.py` (bolas y cajas con clic), `docs/fisica.md`
    (guía; página web «Física con pymunk» en Aprende) y `tests/test_fisica.py`.
  - `tests/test_export.py`: casos de `component_of` y exportación real de
    `examples/fisica`. `pruebas.yml` instala `[physics]` en las pruebas y en
    la exportación de Linux y Windows.
  - D-060 en `docs/decisiones/README.md`; estado en `diseno-fisica.md`,
    `plan-1.0.md`, `comparacion-love.md`; README (índice) y CHANGELOG
    `[Sin publicar]`.
- **Comprobado (Ubuntu 24.04, Python 3.12.3):**
  - `pytest`: 367 passed, 3 skipped.
  - `PYPEX_PRUEBA_EXPORT=1 pytest tests/test_export.py -k fisica`: 1 passed.
  - `pypex export examples/fisica`: `AVISOS.txt` con pymunk y cffi;
    `LICENCIAS/` con `pymunk.txt`, `chipmunk2d.txt`, `cffi.txt`,
    `libffi.txt`; el ejecutable sigue vivo a los 4 s con `env -i`.
  - El código de la guía corre con `pypex run --headless`; los nombres de
    pymunk que cita (`on_collision`, `apply_impulse_at_local_point`,
    `Body.STATIC`, `constraints`) existen en 7.4.0.
  - `pypex doctor examples/fisica`: todo bien. Web sin enlaces rotos.
    `reuse lint`: compatible.
- **Pendiente:** la exportación en Windows la comprueba la integración
  continua; no se ha visto el ejemplo en una ventana real (solo sin
  pantalla). Publicar 0.8 cuando el autor lo pida.

## 2026-12-16 · D-060 · Derribo: juego de ejemplo y tutorial de física

- **Objetivo:** a petición del autor, un juego demo con física y su tutorial.
  Usa pymunk directamente (fase 1 de D-060); sin API nueva en PyPex.
- **Archivos nuevos:**
  - `games/demolition/`: `main.py` (honda con el ratón, niveles como texto,
    dianas que se rompen por impulso, 3 niveles, 4 piedras, récord con
    `px.save`), `assets/generate_assets.py` y sus 3 PNG (CC0), `README.md`.
  - `docs/tutorial/derribo.md` (6 pasos) y `examples/tutorial_derribo/`
    (`paso1_mundo`, `paso2_torre`, `paso3_honda`, `paso4_dianas`, copia de
    `assets/`).
  - `tests/test_derribo.py` (7) y `tests/test_tutorial_derribo.py` (6): se
    omiten sin pymunk. Incluyen que cada línea de código del tutorial exista
    en un paso o en el juego final.
  - `web/img/demolition.png`, hecha con `web/capturas.py`, que gana la
    acción `arrastre` (pulsar, mover y soltar el ratón).
- **Modificados:** `web/build.py` (página «Tutorial: Derribo»),
  `web/inicio.html` (cuarta tarjeta, «Cuatro juegos completos»), README
  (juegos e índice), `docs/fisica.md` (enlace al tutorial), CHANGELOG.
- **Ajuste de la física, medido con simulaciones sin pantalla:**
  - Con los valores por defecto la torre del nivel 3 temblaba y una diana se
    rompía sola. Con `space.iterations = 30` y
    `space.sleep_time_threshold = 0.5` las 3 torres quedan quietas 10 s; el
    mayor impulso al asentarse es 30, la mitad del umbral `BREAK = 60`.
  - Potencia: con `POWER = 6` la piedra no llegaba a la torre (alcance
    máximo ~480 px, hacen falta ~650); con 8, sí. Piedra de masa 2: de 33
    tiros repartidos por toda la honda, rompen alguna diana 4, 8 y 11 en
    los niveles 1, 2 y 3; cada nivel se supera con un buen tiro.
- **Comprobado (Ubuntu 24.04, Python 3.12.3):** `pytest` 380 passed,
  3 skipped; `pypex doctor games/demolition`: todo bien; los 4 pasos corren
  sin pantalla; `pypex export games/demolition` y el ejecutable sigue vivo
  a los 4 s con `env -i`; web sin enlaces rotos; `reuse lint` compatible.
  Capturas del juego revisadas a ojo (apuntar e impacto).
- **Pendiente:** jugarlo en una ventana real con ratón (solo probado con
  eventos simulados); sin sonido ni mando (ideas en «¿Y ahora qué?»); la
  tarjeta de la portada no se vio en el navegador (la animación de entrada
  tapa la captura sin pantalla).

## 2026-12-16 · D-061 · Sonido y mando en Derribo, puntero oculto en Fortín, captura de Invasores

- **Objetivo:** las tres mejoras pequeñas que pidió el autor.
- **`px.mouse.set_visible` / `is_visible` (D-061, API nueva desde 0.8):**
  - `src/pypex/mouse.py`: guarda el estado y llama a
    `pygame.mouse.set_visible`; un valor que no es `bool` → `TypeError`;
    cada `run` empieza con el puntero visible (`_open`), y `_reset` lo deja
    en `True`.
  - Fortín (`games/defense/interfaz.py`): `move_cursor` lo oculta y
    `use_mouse` lo muestra.
  - Documentado en contrato, referencia, `cambios-1.0.md`,
    `comparacion-love.md`, README de Fortín y CHANGELOG.
  - Pruebas: `test_mouse.py` (ocultar, error, vuelve a verse en la partida
    siguiente) y la de Fortín con mando (visible al empezar, oculto tras
    mover la palanca).
- **Derribo con sonido:** `games/demolition/sounds/` con
  `generate_sounds.py` (biblioteca estándar, a partir del de Brinco) y
  `launch`, `pop`, `knock` y `clear` (CC0). Suenan al lanzar, al romper una
  diana, al superar el nivel y, con un segundo aviso de pymunk
  (`collision_type` `BALL` y `on_collision(BALL, begin=knock)`), cuando la
  piedra choca a más de 200 px/s.
- **Derribo con mando:** `stick()` lee la palanca izquierda; `pull()` la usa
  si no se está tensando con el ratón; `A` lanza solo con la palanca
  tensada; `A`/`Start` pasan de pantalla y `Y` repite el nivel. Pruebas con
  eventos simulados (la palanca en reposo no lanza; tensada, sale hacia la
  derecha) y de los sonidos (con sonidos de mentira, sin `load`).
- **Tutorial de Derribo:** «¿Y ahora qué?» ya no propone sonido y mando como
  ideas, sino que señala dónde están en el juego final.
- **Captura de Invasores:** `python web/capturas.py invaders`; ahora se ve
  «Récord: 30» en el marcador.
- **Comprobado:** `pytest` 383 passed, 3 skipped; `pypex doctor` en Derribo
  y Fortín: todo bien; web sin enlaces rotos; `reuse lint` compatible.
- **Pendiente:** oír los sonidos y probar el mando real en Derribo, y ver en
  Fortín que el puntero desaparece con el mando del autor.

## 2026-12-16 · D-062 · Ventana ampliada y nítida: `px.window.set_scale`

- **Objetivo:** el autor pidió que los juegos de ejemplo se vieran más
  grandes y nítidos, «como Pong». Eligió escala en el motor frente a
  rediseñar cada juego a 1280×720. Sustituye el enfoque revertido el
  15/12/2026 (ampliar el fotograma ya dibujado pixelaba o emborronaba el
  texto): ahora el texto y las formas se dibujan grandes.
- **Motor:**
  - `_pygame.py`: `Media` guarda la escala y abre la ventana a
    `tamaño × escala`, también en pantalla completa y con `set_size`.
  - `window.py`: `set_scale` (entero ≥ 1; si no cabe en el primer monitor,
    con el 90 % del alto, baja hasta la mayor que quepa) y `get_scale`.
  - `graphics.py`: `_scale`; `_px` multiplica; `get_width`/`get_height`
    dividen; rectángulos, círculos, líneas, grosor y recorte en píxeles de
    la ventana; `Sprite._scaled` guarda cada imagen ampliada por el vecino
    más próximo (una vez, no en cada fotograma); `_draw_transformed` calcula
    en píxeles de la ventana; `Font._at(escala)` crea la fuente a
    `size × escala` y `measure`/`printf` devuelven medidas del juego.
  - `particles.py`: `_render` recibe la escala para el lado del cuadrado.
  - `mouse.py`: las posiciones de los eventos se dividen por la escala.
  - Con escala 1 todo es igual que antes: las 383 pruebas anteriores pasan
    sin cambios.
- **Juegos:** Invasores, Brinco y Fortín llaman a `px.window.set_scale(2)`
  en `load`. Derribo (960×540) no: al doble no cabe en 1920×1080.
- **Pruebas nuevas** (`tests/test_scale.py`, 7): formas, cámara, grosor,
  círculo, imágenes sin colores mezclados, giro centrado, texto con fuente
  grande, recorte, partículas, ratón y `set_size` en una partida real,
  escala que no cabe y vuelta a 1 en la partida siguiente.
- **Comprobado (Ubuntu 24.04, X11, monitor de 1920×1080):**
  - `pytest` 390 passed, 3 skipped; web sin enlaces rotos; `pypex doctor`
    en los cuatro juegos: todo bien.
  - Capturas con ventana real (`pypex run games/<juego> --frames 20
    --screenshot`): 1280×960, texto nítido y tiles con el píxel limpio
    (Fortín y Brinco revisados a ojo).
  - 300 fotogramas con ventana real: Brinco 5,6 s, Fortín 6,2 s, Invasores
    5,4 s, arranque incluido (unos 60 por segundo).
  - Sin pantalla, SDL dice que el escritorio mide 1024×768: los juegos se
    quedan a escala 1, así que las pruebas y las capturas de la web no
    cambian.
- **Pendiente:** jugarlos el autor; pantalla completa con escala en un
  monitor real; Windows y monitores HiDPI.

## 2026-12-16 · Juegos de ejemplo · F11 para pantalla completa

- **Objetivo:** a petición del autor, `F11` pone y quita la pantalla completa
  en Invasores, Brinco, Derribo y Fortín
  (`px.window.set_fullscreen(not px.window.get_fullscreen())`).
- **Archivos:** `keypressed` de `games/invaders/main.py`,
  `games/platformer/main.py` y `games/demolition/main.py`; en Fortín, un
  `keypressed` nuevo en `games/defense/main.py`, que el motor llama además del
  de la escena de arriba, así que vale en el título, la partida y la pausa.
  Tablas de controles de los cuatro README; CHANGELOG.
- **Pruebas:** `tests/test_f11_juegos.py` (3): F11 pone, la suelta no cambia
  nada y otro F11 quita, en los cuatro juegos (Derribo solo con pymunk).
  `pytest`: 393 passed, 3 skipped.
- **Pantalla completa con `set_scale(2)` en un monitor real** (X11,
  1920×1080): un programa de prueba con `set_scale(2)` y
  `set_fullscreen(True)` da escala 2, pantalla completa, superficie de
  1280×960 y juego de 640×480, sin errores. SDL amplía esos 1280×960 al
  monitor (×1,125) con franjas a los lados.
- **Pendiente:** que el autor lo vea en su monitor y diga si el texto se ve
  bien en pantalla completa: la ampliación de 1,125 no es entera.

## 2026-12-16 · Publicación · Versión 0.8.0 preparada

- **Objetivo:** a petición del autor, preparar 0.8.0 con lo que estaba en
  «Sin publicar»: física con pymunk (D-060), Derribo, `set_visible` (D-061),
  `set_scale` (D-062), mando y F11 en los juegos y récord en Invasores.
- **Commit `Versión 0.8.0` y etiqueta `v0.8.0`:** versión en `pyproject.toml`
  y `src/pypex/__init__.py`; CHANGELOG `[0.8.0] - 2026-12-16` con «Comprobado»;
  estado en README, CONTRIBUTING, PYPI.md (física y `set_scale`), contrato
  («de 0.1 a 0.8»), referencia («Novedades de 0.8»), `cambios-1.0.md` y
  `plan-1.0.md`.
- **Comprobado:**
  - `pytest` 393 passed, 3 skipped; web sin enlaces rotos.
  - `git archive v0.8.0` → `pyproject-build`: wheel 518 kB y sdist 475 kB;
    `twine check` PASSED en los dos; el wheel trae los 4 textos de licencia
    nuevos y `Provides-Extra: physics`.
  - Entorno limpio sin extras: `pypex version` → «PyPex 0.8.0 · pygame-ce
    2.5.8 · SDL 2.32.10 · Python 3.12.3 · linux»; `new` y `run --headless`
    funcionan; `import pymunk` falla, como debe.
  - Entorno limpio con `[physics,export]`: pymunk 7.4.0; Derribo corre;
    `pypex export` lo exporta con los avisos de pymunk y cffi y el
    ejecutable sigue vivo a los 4 s con `env -i`.
  - El autor probó F11 con la ventana al doble en su monitor: bien.
- **Sección 0.8.0** en `docs/compatibilidad.md`.
- **Pendiente:** subir a PyPI (lo hace el autor con su token:
  `.venv/bin/python -m twine upload dist/pypex_engine-0.8.0*`) y comprobar
  después la instalación desde PyPI.

## 2026-12-16 · Publicación · 0.8.0 en PyPI, verificada

- **Objetivo:** comprobar la 0.8.0 que el autor subió a PyPI.
- **Comprobado (Ubuntu 24.04, Python 3.12.3, entorno limpio):**
  - `pip install "pypex-engine[physics,export]==0.8.0"`: `pypex version` →
    «PyPex 0.8.0 · pygame-ce 2.5.8 · SDL 2.32.10 · Python 3.12.3 · linux»;
    pymunk 7.4.0.
  - `pip download pypex-engine==0.8.0`: el primer intento falló porque el
    índice de PyPI aún no la listaba; al minuto, el wheel descargado tiene el
    mismo SHA-256 que el construido desde `v0.8.0` (`817c1b65ef75b5f1…`).
  - `pypex new` y `pypex run --headless` funcionan; `pypex export` de Derribo
    funciona y el ejecutable sigue vivo a los 4 s con `env -i`.
- **Archivos:** fila «Instalación desde PyPI» en la sección 0.8.0 de
  `docs/compatibilidad.md`.

## 2026-12-16 · D-062 · Revisión de `px.window.set_scale`

- **Objetivo:** revisar a fondo el cambio de escala de 0.8, el mayor del
  motor en esa versión. Veredicto: **aceptada con observaciones**.
- **Equivalencia comprobada:** un programa dibuja 40 escenas al azar
  (imágenes, recortes, volteos, ampliaciones con origen, rectángulos opacos
  y semitransparentes, `translate`, `push`/`pop` y mapas) a escala 1 en
  120×80 y a escala 2 en 240×160: en las 40, cada píxel del juego es a
  escala 2 un bloque de 2×2 idéntico. 0 diferencias.
- **Giro:** 60 imágenes giradas al azar (ángulo, escala, reflejo, origen y
  cámara): el centro de lo dibujado coincide entre escala 1 y 2 con 0,56
  píxeles del juego de media y 1,06 como máximo, por el redondeo de la
  imagen girada (a escala 2 es más fino).
- **Fallo encontrado y corregido:** `set_size` conservaba la escala sin
  mirar si cabía (un juego al doble que pasara a 800×600 pediría
  1600×1200). Ahora `set_size` baja la escala si hace falta, con la regla
  de `set_scale` (`_fitting`, compartida). Prueba en `test_scale.py`;
  contrato y CHANGELOG `[Sin publicar]` al día.
- **Observaciones que se dejan así:** tras `set_scale`, `get_position()`
  conserva la posición anterior del puntero hasta que se mueve (un
  fotograma); la superposición de `--stats` se dibuja en píxeles de la
  ventana, así que a escala 2 se ve a la mitad de tamaño relativo.
- **Comprobado:** `pytest` 393 passed, 3 skipped.

## 2026-12-16 · P10-04 (segunda pasada) y publicación en GitHub · Revisión de la API desde 0.6, D-063 y página de versión

- **Objetivo:** a petición del autor, (3) revisar a fondo `set_scale`, (4)
  publicar las versiones en GitHub con los juegos exportados y (2) revisar
  la API añadida desde la revisión P10-04 del 13/12.
- **Escala:** entrada propia más arriba (commit `bccb2f4`).
- **Página de versión (commit `0c9d1fd`):** nuevo
  `.github/workflows/exportar.yml`: con cada etiqueta `v*` (o a mano con una
  etiqueta) exporta Invasores, Brinco, Fortín y Derribo en Linux y Windows
  con el código de esa etiqueta y adjunta los `.zip` a la página de la
  versión. `gh release create v0.8.0` con notas sacadas del CHANGELOG, el
  wheel y el sdist (SHA-256 del wheel `817c1b65ef75b5f1…`, igual que en
  PyPI). Ejecución manual del flujo con `v0.8.0`: success; la página tiene
  8 `.zip` (Linux unos 32 MB, Windows 15 MB). `Derribo-linux.zip`
  descargado de la página arranca con `env -i` y sigue vivo a los 4 s.
  GitHub cambia los espacios del nombre por puntos
  (`Invasores.de.PyPex-linux.zip`).
- **Revisión de la API (`docs/revision-api-1.0.md`, sección 5):** nombres
  nuevos coherentes con LÖVE, ninguno cambia. Un programa llamó a cada
  función pública con un tipo malo y con un valor fuera de rango: 12 casos
  daban `ValueError` con tipo malo y `Source.set_looping("x")` no daba
  error. D-063: tipo malo → `TypeError` siempre; corregido en `core.py`,
  `window.py`, `graphics.py`, `gamepad.py`, `tilemap.py`, `particles.py` y
  `audio.py`. Regla escrita en «Reglas comunes» del contrato; nueva
  `tests/test_errores_api.py` (13 pruebas); punto 6 en `cambios-1.0.md`;
  CHANGELOG `[Sin publicar]`. Carencias para 1.x: `get_color`,
  `get_background_color`, `get_font`, `get_scissor`.
- **Pendiente:** publicar estos cambios en una 0.9 cuando el autor lo pida;
  probar un `.zip` de Windows en un PC real (P10-08).

## 2026-12-16 · Juego de ejemplo · Batalla de robots, primera parte

- **Objetivo:** a petición del autor, un juego de lucha en plataformas con
  tema propio (robots de chatarra en un desguace), sin copiar nombres,
  personajes ni aspecto de ningún juego existente. Primera de cuatro partes:
  2 jugadores, un escenario, golpes, porcentaje, retroceso y vidas.
- **Archivos nuevos:** `games/robots/` (`main.py`, `__init__.py`,
  `README.md`), `assets/` (`generate_assets.py`, `robot_orange.png`,
  `robot_blue.png`, `README.md`), `sounds/` (`generate_sounds.py`, cinco
  WAV, `README.md`), `tests/test_robots.py` (9 pruebas). Modificados:
  `tests/test_f11_juegos.py` (F11 en el juego nuevo), `README.md` (lista de
  juegos e índice) y CHANGELOG `[Sin publicar]`. Sin cambios en el motor.
- **Ajuste del retroceso:** una simulación probó varias combinaciones con el
  rival intentando volver con el salto en el aire. Elegidas: normal
  100 + 3·%, fuerte 180 + 6·%, frenado 2,5. El fuerte saca desde 130 % en
  el centro y 75 % junto al borde; el normal, desde 250 % y 170 %. Los
  primeros valores (140 + 5·% y 240 + 9·%) sacaban con el fuerte desde 40 %
  en el borde.
- **Incidentes:** un robot quieto sobre una plataforma fina la atravesaba
  poco a poco (la comprobación pedía bajar medio píxel por fotograma);
  corregido y cubierto por una prueba. En la pantalla de título, la
  plataforma de arriba cruzaba el texto: panel oscuro detrás.
- **Comprobado:** `pypex doctor games/robots` «todo bien»; capturas sin
  pantalla del título y de un golpe fuerte (chispas, porcentaje en rojo,
  robot lanzado); `pytest` completo (ver commit).
- **Pendiente:** jugarlo de verdad con dos personas, teclado y mando (el
  ajuste solo está simulado); objetos, poderes, más robots y escenarios,
  4 jugadores; tutorial, captura en la web y añadirlo a
  `.github/workflows/exportar.yml` cuando esté terminado.

## 2026-12-16 · Juego de ejemplo · Batalla de robots: rival de la máquina

- **Objetivo:** el autor pidió poder jugar solo. Sin cambios en el motor.
- **Cambios en `games/robots/main.py`:** menú de título con «1 jugador
  (contra la máquina)» o «2 jugadores» (`1`, `2`, flechas o cruceta);
  `M` o `Back` vuelven al menú al acabar. `think(robot, dt)` decide por el
  robot azul en solitario: perseguir, saltar a una plataforma si el rival
  está arriba, bajar si está abajo, golpear de cerca (golpe fuerte más a
  menudo desde 80 %), volver al escenario si sale lanzado y esperar en el
  centro mientras el rival parpadea. Espera 0,25–0,5 s tras cada golpe.
  En solitario, las dos filas de teclas controlan al robot naranja.
- **Comprobado con simulación:** contra un jugador que no se mueve, la
  máquina gana en 5 de 5 peleas (unos 18 s); máquina contra máquina, en
  5 peleas se perdieron 24 vidas, ninguna sin un golpe en los 3 s previos
  (no se tira sola). Pruebas nuevas en `tests/test_robots.py` (menú,
  gana a un jugador quieto, no se cae sola); `pypex doctor` «todo bien».
- **Pendiente:** saber si es demasiado fácil o difícil contra una persona;
  solo una dificultad.

## 2026-12-16 · Juego de ejemplo · «Noche de titanes»: nombre y menús

- **Objetivo:** el autor pidió un menú con opciones y el nombre «Noche de
  titanes» para el juego de robots (carpeta `games/robots`, sin cambiar).
- **Cambios en `games/robots/main.py`:** título de ventana y portada
  «Noche de titanes» con luna y estrellas; pantallas `title`, `menu`,
  `controls`, `fight`, `pause` y `over`. Menú principal (1 JUGADOR,
  2 JUGADORES, DIFICULTAD, CONTROLES, SALIR), pausa con `Escape` o `Start`
  (SEGUIR, REVANCHA, MENÚ PRINCIPAL) y menú al acabar (REVANCHA, MENÚ
  PRINCIPAL). Se navega con flechas, WASD, cruceta o palanca (`stick_menu`
  detecta cada inclinación). Dificultad en `LEVELS`: espera de la máquina
  tras golpear 0,55–0,9 s (Fácil), 0,25–0,5 (Normal), 0,08–0,2 (Difícil) y
  más golpes fuertes al subir. `Escape` ya no cierra en mitad de la pelea:
  la pausa.
- **Comprobado:** capturas sin pantalla de portada, menú con «Difícil»,
  pelea y pausa; `pypex doctor` «todo bien»; `tests/test_robots.py` con
  pruebas nuevas de dificultad, controles, volver atrás, pausa (nada se
  mueve) y revancha; las de teclado y mando recorren ya el menú.
- **Pendiente:** probar la palanca en los menús con un mando real; si las
  tres dificultades se notan distintas jugando.

## 2026-12-16 · Juego de ejemplo · «Noche de titanes»: objetos

- **Objetivo:** el autor notó que no caían objetos (era la parte 2).
- **Cambios en `games/robots/`:** `ITEMS` con espada (10 usos, +18 px de
  alcance y +3 % / +5 %), pistola láser (8 disparos, rayo de 5 % o grande de
  9 %) y bomba (1 uso, arco, explota al contacto, al tocar suelo o a los
  2 s, radio 52 px, 16 %, también a quien la lanza). Caen cada 6–10 s,
  como mucho dos; se cogen al pasar; desaparecen a los 12 s; se pierden con
  la vida. `hurt` reúne el daño y retroceso de golpes, rayos y bombas. La
  máquina va a por objetos y los usa. Opción «OBJETOS: Sí/No» en el menú.
  Tres PNG (`sword`, `laser`, `bomb`) y tres WAV (`pickup`, `laser`,
  `boom`) generados por los scripts de la carpeta. Brillo aditivo bajo
  objetos y bombas para que se vean de noche.
- **Comprobado:** simulación máquina contra máquina, 6 peleas (514 s): 46
  objetos cogidos, 52 rayos, 11 bombas, 143 golpes con espada, 30 vidas
  perdidas. Captura con rayo, espada en mano, objeto en el suelo y bomba.
  7 pruebas nuevas en `tests/test_robots.py` (caer y coger, opción,
  espada, láser, bomba, perder el objeto, la máquina lo usa); `pytest`
  429 passed, 3 skipped; `pypex doctor` «todo bien».
- **Incidente:** una prueba pasaba sola y fallaba en la batería porque otra
  dejaba la dificultad en «Fácil»; el fixture la pone en «Normal».
- **Pendiente:** probarlo jugando; equilibrio de los objetos.

## 2026-12-16 · Juego de ejemplo · «Noche de titanes»: palanca en los menús y prueba del autor

- **Prueba del autor:** jugó con teclado y después con su mando
  (PDP Rock Candy Wired Controller for Nintendo Switch, USB, Linux, detectado
  por SDL con mapeo de controlador): «el control funciona».
- **Commit `ef91228`:** la palanca también se mueve a izquierda y derecha en
  los menús (cambia DIFICULTAD y OBJETOS), un paso por inclinación;
  prueba nueva en `tests/test_robots.py`.
- **Incidente:** el `pytest` lanzado justo antes de ese commit dio
  «2 failed, 428 passed»; el comando encadenaba el commit tras `tail` y se
  hizo igual (error del agente). Al repetirlo, sin cambiar nada: 430
  passed, 3 skipped, dos veces, y la integración continua de `ef91228` en
  verde. Causa probable: el mando real estaba conectado y en uso durante
  la ejecución; las pruebas que arrancan `px.run` lo ven. No se
  identificaron las dos pruebas.
- **Pendiente:** que las pruebas ignoren un mando real conectado, para que
  no dependan de lo que se pulse mientras corren.

## 2026-12-16 · Juego de ejemplo · «Noche de titanes»: arte nuevo, cuatro titanes con poderes y sensación

- **Objetivo:** el autor pidió revisar las habilidades disponibles para
  mejorar el diseño y hacer más robots con superpoderes. Se aplicaron las
  habilidades `create-game-assets` (sistema visual, hoja de muestras y
  `asset_report.py`) y `game-feel` (temblor por energía, destello,
  aplastar y estirar, polvo, opción para quitar el temblor).
- **Arte (`assets/generate_assets.py`, reescrito):** sistema visual común
  (contorno `#0E0C16`, tres tonos por pintura con luz arriba a la derecha,
  suelo en la fila 31, cuerpo centrado en la columna 16, nada de color en
  los lados) y una silueta por robot. Cuatro tiras de cinco fotogramas
  (`robot_tuerca`, `robot_voltio`, `robot_yunque`, `robot_helice`;
  quieto, golpe, fuerte, poder, golpeado). Eliminados `robot_orange.png` y
  `robot_blue.png`. `asset_report.py --expect-size 160x32 --require-alpha
  --max-colors 24`: ok, 9–12 colores. Comprobado a escala 6× y a tamaño de
  juego sobre el fondo. Corregidos el puño de Yunque cortado por el borde
  y los brazos que dejaban el contorno fuera del lienzo.
- **Juego (`main.py`):** `ROBOTS` (velocidad, salto, peso que divide el
  retroceso, fuerza, saltos en el aire) y `POWERS` con recarga: embestida
  (Tuerca), descarga (Voltio), pisotón con onda (Yunque) y hélice que sube
  (Hélice). Botón de poder `Y` / `O` / `Y` del mando (el salto queda solo en
  `A`). Pantalla «Elige tu titán»; la máquina elige otro al azar y usa su
  poder, también para volver al escenario. Barra de recarga en el marcador.
  Menús con ELEGIR ROBOT y TEMBLOR DE PANTALLA. Dos WAV nuevos (`zap`,
  `whoosh`).
- **Incidente encontrado con simulación:** la máquina con Tuerca se tiraba
  sola de la pantalla (10 caídas en 48 peleas): al acabar la embestida
  conservaba 560 px/s en el aire. Ahora frena al 40 % de su carrera al
  terminar, y la máquina solo embiste si acabaría sobre el escenario.
- **Comprobado:** simulación de todas las parejas (24 peleas máquina contra
  máquina): victorias Tuerca 7, Voltio 4, Yunque 7, Hélice 6; 2 caídas
  solas de 113 vidas; todos usan el poder. Capturas de portada, elección,
  descarga y embestida. `tests/test_robots.py`: 33 pruebas (elección,
  peso, cada poder, golpe que corta el poder, temblor que vuelve a cero y
  se puede quitar, aplastar que vuelve a su forma, frenazo de la
  embestida). `pypex doctor` «todo bien».
- **Pendiente:** jugarlo; ver el destello y el aplastado en movimiento;
  Voltio gana algo menos en la simulación.

## 2026-12-16 · Juego de ejemplo · «Noche de titanes» probado por el autor y publicado en la web

- **Objetivo:** el autor jugó la versión con cuatro titanes (`1ba0f04`) y
  confirmó «funciona». Pidió documentarlo y que saliera en la web.
- **Archivos:** `web/build.py` (página `docs/noche-de-titanes/` a partir de
  `games/robots/README.md`, en el grupo «Aprende»), `web/inicio.html`
  (quinta tarjeta, marcada «nuevo · sin tutorial», y texto de la sección),
  `web/estilos.css` (`.juego-nuevo`), `web/capturas.py` (guion `robots`:
  portada, 1 JUGADOR, elegir Tuerca, acercarse y golpear), `web/img/robots.png`
  (nueva, 640×360), `games/robots/README.md` (habla de cuatro titanes),
  `README.md` y `CHANGELOG.md`.
- **Comandos:** `python web/capturas.py robots` → `web/img/robots.png`
  (vista: Tuerca contra Yunque de la máquina, 15 %); `uv run --with-requirements
  web/requirements.txt python web/build.py <tmp>` → «Web creada»; existe
  `docs/noche-de-titanes/index.html`, la portada la enlaza y los enlaces a
  archivos del juego van a GitHub. Captura con Chrome sin ventana de la
  página del juego: menú, tabla de controles y de titanes bien.
- **Pendiente:** la portada en Chrome sin ventana sale vacía por las
  animaciones al hacer scroll, así que la tarjeta nueva se revisa en la web
  publicada. Con cinco tarjetas, en pantallas anchas la quinta queda sola en
  la segunda fila. Sin tutorial todavía.

## 2026-12-16 · Tutorial · Noche de titanes en 8 pasos

- **Objetivo:** el autor pidió el tutorial del juego de lucha, como los de
  Brinco, Fortín y Derribo: programas que funcionan al final de cada paso.
- **Archivos nuevos:** `docs/tutorial/titanes.md`;
  `examples/tutorial_titanes/` con `paso1_moverse.py` (correr, doble salto,
  plataformas finas), `paso2_golpes.py` (tiempos del golpe, porcentaje,
  retroceso, parón), `paso3_vidas.py` (zona de expulsión, vidas, ganador),
  `paso4_maquina.py` (cerebro de la máquina), `paso5_poderes.py` (`ROBOTS`,
  `POWERS`, peso, fuerza, recarga), `README.md` y `assets/` (copia de los
  cuatro robots); `tests/test_tutorial_titanes.py` (8 pruebas).
- **Modificados:** `web/build.py` (página `docs/tutorial-titanes/`),
  `web/inicio.html` (la tarjeta lleva al tutorial; «Cinco juegos
  completos»), `README.md` (índice renumerado), `games/robots/README.md`,
  `CHANGELOG.md`.
- **Pasos 6 a 8** muestran partes del juego final: temblor por energía,
  destello, aplastar y estirar, polvo; menús, elegir robot, objetos, sonido y
  mando; exportar.
- **Comprobado:** las 8 pruebas pasan: cada paso hace lo que dice el texto
  (aterriza en la fina, baja con S, salta; un golpe sube un 4 % y lanza;
  perder tres vidas acaba la pelea; la máquina gana a un jugador quieto sin
  caerse sola; los cuatro poderes aciertan), toda línea de código del
  tutorial existe en un paso o en `games/robots/main.py`, y los enlaces
  apuntan a archivos que existen. `pyflakes` limpio en los cinco pasos.
  Web generada en local y página vista con Chrome sin ventana.
- **Pendiente:** que alguien siga el tutorial desde cero; en el paso 4 la
  máquina tira al jugador quieto por el borde hacia el 44 %, lo que es
  correcto pero rápido.

## 2026-12-16 · Versión 0.9.0 preparada

- **Objetivo:** el autor pidió «hagamos la 0.9». Novedades desde 0.8.0:
  Noche de titanes con su tutorial, D-063 (`TypeError` para tipos
  equivocados) y el arreglo de `set_size` con la ventana ampliada.
- **Archivos:** `pyproject.toml` y `src/pypex/__init__.py` (0.9.0);
  `CHANGELOG.md` (sección `[0.9.0] - 2026-12-16`); `README.md`,
  `CONTRIBUTING.md`, `PYPI.md` (cinco juegos con tutorial),
  `docs/contrato-api.md` (vigente de 0.1 a 0.9), `docs/cambios-1.0.md`
  (hasta 0.9.0), `docs/plan-1.0.md`, `docs/referencia-api.md` (novedades de
  0.9), `docs/compatibilidad.md` (sección 0.9.0);
  `.github/workflows/exportar.yml` exporta también `games/robots` y se lo
  salta en etiquetas anteriores, donde no existe.
- **Comandos:** pruebas completas → 448 pasan, 3 omitidas;
  `uvx --from build pyproject-build` → wheel y sdist 0.9.0; `twine check` →
  PASSED; el sdist no lleva archivos sin registrar del autor. Instalación
  limpia del wheel con `[export]` (Python 3.14.7): `version`, `new`,
  `run --headless`, `doctor` y `export` de Noche de titanes bien; el
  exportado sigue vivo a los 4 s con `env -i`.
- **Incidente:** al rehacer `dist/` lo borré entero con `rm -rf dist`;
  contenía los archivos de 0.8.0, que siguen en PyPI y en la versión v0.8.0
  de GitHub, así que no se perdió nada.
- **Pendiente:** que el autor suba 0.9.0 a PyPI (`twine upload
  dist/pypex_engine-0.9.0*`); comprobar después la instalación desde PyPI y
  los zip de los cinco juegos en la página de la versión.

## 2026-12-16 · Versión 0.9.0 publicada en PyPI

- **Objetivo:** el autor subió 0.9.0 a PyPI; comprobar que es el paquete
  construido y que funciona instalado desde allí.
- **Comprobado:** la API JSON de PyPI da para el wheel
  `1cc93e41c638…` y para el sdist `d369692d7aac…`, los mismos SHA-256 que
  `dist/` (construidos desde `git archive v0.9.0`). Entorno limpio en Linux,
  Python 3.14.7, `pypex-engine[export]==0.9.0` desde PyPI: `pypex version`
  da 0.9.0; `new`, `run --headless`, y `export` de Noche de titanes
  funcionan; el exportado sigue vivo a los 4 s con `env -i`. La versión
  `v0.9.0` de GitHub tiene 12 archivos: wheel, sdist y los cinco juegos para
  Linux y Windows. La web muestra v0.9.0.
- **Archivos:** `docs/compatibilidad.md` (filas de PyPI y de GitHub en 0.9.0).
- **Pendiente:** P10-08 (Windows a mano), P10-11 (persona ajena) y P10-12
  (1.0).

## 2026-12-16 · Juego de ejemplo · Noche de titanes: tres arenas

- **Objetivo:** el autor pidió ampliar el juego con otras arenas.
- **Archivos:** `games/robots/main.py` (`ARENAS`, `VENT`, `set_arena`,
  `change_arena`, `update_arena`, `vent_state`, `draw_rooftop`,
  `draw_foundry`, `draw_vents`; opción ARENA en el menú, con vista previa de
  fondo; nombre de la arena al empezar; la máquina se aparta de un chorro que
  va a salir), `games/robots/README.md`, `docs/tutorial/titanes.md` (idea
  final), `CHANGELOG.md`, `tests/test_robots.py` (4 pruebas nuevas; la del
  menú cuenta la opción nueva y el arreglo de prueba deja la arena en
  Desguace).
- **Diseño:** `FLOOR` y `LEDGES` siguen siendo globales y los cambia
  `set_arena`, así que el resto del código (choques, objetos, máquina) no
  cambia. El andamio de la Azotea es la última fina: `update_arena` la mueve
  con un seno y mueve también a robots, objetos y bombas que estén encima.
  Los chorros de la Fundición salen por turnos cada 5 s, avisan 1,2 s y
  soplan 0,5 s; cada chorro golpea una sola vez a cada robot (`vent_hits`).
- **Comprobado:** simulación de 8 peleas máquina contra máquina por arena:
  Desguace 36 vidas y 1 caída sola; Azotea 38 y 0; Fundición 38 y 0, con 15
  golpes de vapor. Capturas de las tres arenas, del chorro y del menú: se
  bajaron el humo y el resplandor de la Fundición, y el menú ya no dibuja
  los robots, que tapaban las opciones. Pruebas y `pypex doctor` abajo.
- **Pendiente:** jugarlo a mano; la vista previa del menú no muestra «Al
  azar» (deja la última arena).

## 2026-12-16 · Juego de ejemplo · Noche de titanes: marcador, menús e instrucciones

- **Objetivo:** el autor pidió mejorar el marcador, el menú y las
  instrucciones con la habilidad de interfaces de juego (`game-ui-ux`).
- **Criterios aplicados:** contraste (tarjetas oscuras y sombra en el
  porcentaje, panel al 92 % de opacidad); no fiarlo todo al color (el poder
  listo se escribe, «J1/J2/CPU» además del color, vidas perdidas como
  círculos apagados); foco siempre visible (franja y barra lateral en la
  opción elegida, flechas solo en la opción que se cambia); ayuda en
  contexto (una frase por opción, `HELP`); indicaciones de teclado y mando a
  la vez en cada pantalla (`prompts`, `keycap`); texto importante a 14 px
  lógicos (28 px en la ventana al doble) y solo detalles a 10.
- **Archivos:** `games/robots/main.py` (`draw_card`, `HELP`, `option_value`,
  `draw_options`, `keycap`, `prompts`, `PAGES` con `page_goal`,
  `page_controls`, `page_titans`, `page_items_and_arenas`, `turn_page`;
  «CONTROLES» pasa a «CÓMO SE JUEGA»; panel en la pausa; indicaciones en la
  portada, menú, elección, pausa y final), `tests/test_robots.py` (2
  pruebas: páginas y que todas las pantallas se dibujan con `load()` real),
  `games/robots/README.md`, `CHANGELOG.md`, `web/img/robots.png`
  (regenerada con `web/capturas.py robots`).
- **Incidente:** la fuente incluida no trae ↑↓←→ y salían cuadrados; las
  flechas se dibujan como triángulos de píxeles dentro de la tecla. Los
  textos de poderes y notas, a 10 px, se veían pequeños: pasaron a 14.
- **Comprobado:** capturas de todas las pantallas y las cuatro páginas
  revisadas a mano; pruebas abajo.
- **Pendiente:** recorrerlo con mando real; no se muestra cuál de los dos
  dispositivos se usa (se enseñan los dos a la vez).

## 2026-12-16 · Juego de ejemplo · Noche de titanes: chispas y sonido metálico

- **Objetivo:** el autor preguntó si salen chispas al golpear y si suena a
  metal. Había chispas, pocas y en todas direcciones, y el golpe era ruido
  con un tono grave: no sonaba a metal.
- **Cambios:** `games/robots/main.py`: dos sistemas de partículas `metal`
  (uno hacia cada lado, con gravedad: saltan hacia donde va el golpe y caen
  en arco), `glints` (destello blanco de 0,04 a 0,08 s en el impacto) y
  chispas dibujadas con mezcla aditiva. `sounds/generate_sounds.py`: función
  `clang` (cuatro parciales no armónicos con caídas exponenciales);
  `punch.wav` y `smash.wav` regenerados. `sounds/README.md`, `CHANGELOG.md`,
  `tests/test_robots.py` (el arreglo silencia también `metal` y `glints`).
- **Comprobado:** capturas de cuatro instantes tras un golpe fuerte: el
  destello y la lluvia de chispas hacia el lado del golpe se ven; se
  aumentaron tamaño y cantidad tras la primera captura. Pruebas abajo.
- **Pendiente:** oír los sonidos nuevos (no se pueden escuchar aquí); el
  autor decide si el metal suena bien o hay que ajustar el tono.

## 2026-12-17 · Juego de ejemplo · Noche de titanes: onomatopeyas y presentación del poder

- **Objetivo:** el autor pidió onomatopeyas al golpear y una animación al
  usar el poder especial (el robot en grande, una frase).
- **Cambios en `games/robots/main.py`:** `WORDS`, `pop_word`, `popups` y
  `draw_popups` (texto con contorno de 2 px, sube y se apaga en 0,7 s);
  `hurt(..., word=None)` elige la palabra; el láser, el vapor, la bomba, el
  pisotón y cada poder ponen la suya. `PHRASES`, `CUTIN`, `CUTIN_STOP`,
  `start_cutin` y `draw_cutin`: franja que entra por el lado del jugador,
  líneas de velocidad, el titán a 4× en pose de poder, el nombre del poder y
  una frase; el juego para 0,45 s (`freeze`) y la franja dura 0,9 s.
  `update_effects` hace avanzar la presentación y las palabras también
  durante el parón. Opción de menú PRESENTACIÓN (`cutins_on`).
- **Incidente:** una captura de la presentación de Voltio cerró el juego con
  `ValueError: radius debe ser positivo`: con la pausa, la descarga se
  dibuja antes de avanzar y su radio era 0. `draw_power` usa como mínimo un
  5 % del radio, y `test_every_screen_and_page_draws` dibuja ahora esa
  situación.
- **Pruebas:** `tests/test_robots.py` (presentación que para el juego y
  luego sigue; palabra que aparece y se va; la prueba del menú cuenta la
  opción nueva; el arreglo de pruebas quita la presentación para que las
  pruebas de poderes no la esperen).
- **Comprobado:** capturas de la presentación en cuatro momentos (entra,
  quieta, quieta, sale) y desde los dos lados, y de «¡CLANK!» tras un golpe
  fuerte. Pruebas completas y `pypex doctor` abajo.
- **Pendiente:** jugarlo para ver si medio segundo de pausa por poder cansa;
  por eso se puede quitar.

## 2026-12-17 · Documentación · Noche de titanes: puesta al día tras jugarlo

- **Objetivo:** el autor jugó la versión con arenas, marcador nuevo,
  chispas, sonido metálico, onomatopeyas y presentación del poder («lo jugué
  y está mejor») y pidió actualizar todo.
- **Archivos:** `README.md` (descripción del juego y del índice: arenas y
  marcador), `docs/tutorial/titanes.md` (paso 6: chispas en dos sistemas y
  mezcla aditiva; paso 7: menús con ayuda e indicaciones, «Cómo se juega» en
  páginas, marcador, arenas, sonido metálico, onomatopeyas y presentación;
  «¿Y ahora qué?»: tus frases).
- **No se tocó:** `docs/compatibilidad.md` y `PYPI.md` describen la 0.9.0
  publicada, que no lleva estos cambios; se actualizarán con la próxima
  versión.
- **Comprobado a mano por el autor:** Linux, la pelea con los efectos nuevos.

## 2026-12-17 · Versión · 0.9.1

- **Objetivo:** el autor pidió preparar la 0.9.1 con las mejoras de Noche de
  titanes (arenas, marcador, menús, chispas, sonido metálico, onomatopeyas,
  presentación del poder). Versión de parche: el motor no cambia.
- **Archivos:** `pyproject.toml` y `src/pypex/__init__.py` (0.9.1),
  `README.md`, `CHANGELOG.md` (`[0.9.1] - 2026-12-17`),
  `docs/compatibilidad.md` (sección 0.9.1).
- **Comandos y resultados:** `pytest -q` → 456 pasan, 3 omitidas.
  `git archive v0.9.1` + `pyproject-build` → wheel `5dd682dd9c21…` y sdist
  `0b1eab34ef0e…`; `twine check` aprobado. Entorno limpio con Python 3.14.7 y
  el wheel `[export]`: `pypex version` 0.9.1, `doctor` «todo bien», `run
  --headless` vivo a los 8 s (`timeout` → 124), `export` crea la carpeta y el
  zip, el ejecutable vivo a los 4 s con `env -i`.
- **Incidente:** la primera prueba lanzó `pypex run --headless` sin límite y
  se quedó corriendo; se detuvo esa tarea y se repitió con `timeout 8`.
- **Pendiente:** subir a PyPI (el autor, con
  `python -m twine upload dist/pypex_engine-0.9.1*`) y comprobar después que
  los SHA-256 de PyPI coinciden; los zip de los juegos los adjunta la
  integración continua al publicar la etiqueta.

## 2026-12-17 · API y documentación · Vibración del mando (D-064) e informe frente a LÖVE al día

- **Objetivo:** el autor preguntó qué faltaba de su informe
  `docs/comparacion-love.md` y pidió las dos tareas propuestas: ponerlo al
  día y añadir la vibración del mando, que Noche de titanes usaría.
- **API pública nueva:** `px.gamepad.vibrate(strength, duration, gamepad=1)
  -> bool` (desde 0.10, D-064, aprobada por el autor el 17/12/2026). Los dos
  motores con la misma fuerza mediante `Controller.rumble` de pygame-ce;
  `False` si el mando no está o no tiene motores; 0 la para; duración con
  tope de 65,535 s; `TypeError`/`ValueError` según D-063. Va en 0.10 y no
  en un parche porque añade API (política de versiones, D-045).
- **Archivos:** `src/pypex/gamepad.py`, `tests/test_gamepad.py` (2 pruebas
  con motores simulados, `__all__` ampliado), `games/robots/main.py`
  (`rumble`: golpe fuerte 0,6 × 0,2 s y vida perdida 1,0 × 0,45 s, solo en
  el mando de quien juega), `tests/test_robots.py` (1 prueba: la máquina no
  vibra y el golpe flojo tampoco), `examples/mandos/main.py` (B hace vibrar
  y dice si el mando puede), `docs/decisiones/README.md`,
  `docs/contrato-api.md`, `docs/referencia-api.md`, `CHANGELOG.md`,
  `games/robots/README.md`, `docs/comparacion-love.md` (estado 0.9.1;
  4.300 líneas y 14 nombres contados de nuevo; huecos cerrados en 0.8 y la
  vibración; cinco juegos; prioridades y límites).
- **Comprobado:** pruebas abajo. Sin mando real con motores en esta sesión.
- **Pendiente:** que el autor pruebe `pypex run examples/mandos` y pulse B
  con su mando (el Rock Candy de Switch puede no tener motores: entonces el
  probador dirá «no puede vibrar») y después Noche de titanes.

## 2026-12-17 · Seguimiento · Prueba pendiente: vibración con mando real

- **Objetivo:** el autor pidió dejar marcada la prueba de la vibración
  (D-064) con un mando de verdad.
- **Archivos:** `docs/compatibilidad.md` (sección «Sin publicar (camino a
  0.10)» con la comprobación hecha y la pendiente, paso a paso),
  `docs/plan-1.0.md` (avance: prueba a mano pendiente antes de publicar
  0.10, con enlace).
- **Pendiente:** la prueba misma; al hacerla, se añade una entrada nueva con
  el mando usado y el resultado, y se pasa a la sección de 0.10.

## 2026-12-17 · Diseño · Propuesta del bloque C (0.10)

- **Objetivo:** el autor preguntó qué falta, según su informe frente a
  LÖVE, para hacer toda clase de juegos 2D, y pidió escribir el diseño.
- **Archivos:** `docs/diseno-bloque-c.md` (nuevo, propuesta pendiente de
  aprobar: formas, `rotate`/`scale`/puntos transformados, canvas,
  `get_pixel`, audio en streaming con paneo y tono, `px.math.noise`, ratón
  atrapado y relativo con `mousemoved`, portapapeles; qué queda fuera y por
  qué; fases C1 a C5; pruebas; cuatro preguntas), `docs/comparacion-love.md`
  (el canvas sale de «shaders y canvas»: no necesita OpenGL; huecos nuevos
  con su coste y enlace al diseño).
- **Prototipo:** pygame-ce 2.5.8, SDL 2.32.10, Python 3.12.3, mezclador
  44 100 Hz estéreo con `SDL_AUDIODRIVER=dummy`: cambiar el tono con `array`
  (sin numpy) tarda 16,6 ms (factor 0,8) y 10,6 ms (1,25) con `smash.wav`
  (0,7 s) y 50 ms con 3 s estéreo; `Channel.set_volume(izq, der)`,
  `pygame.mixer.music`, `pygame.draw.polygon/ellipse/arc` y
  `pygame.transform.rotozoom` existen.
- **Sin código del motor ni API nueva todavía:** las decisiones D-065 a
  D-069 se registran cuando el autor apruebe.
- **Pendiente:** respuestas del autor a las cuatro preguntas del diseño.

## 2026-12-17 · Bloque C, fases C1 y C2 · Formas nuevas y cámara con zoom y giro (D-065, D-066)

- **Objetivo:** el autor aprobó `docs/diseno-bloque-c.md` entero («vamos a
  trabajar con ese documento, cumplamos con todo»); las cuatro preguntas se
  resuelven con las propuestas del documento (canvas nítido, `set_pitch`,
  `px.math`, todo el bloque para 0.10).
- **API nueva (desde 0.10):** `polygon`, `ellipse`, `arc`, `points`
  (D-065); `rotate`, `scale`, `transform_point`, `inverse_transform_point`
  (D-066). Cambio de comportamiento: `translate` con `nan`/`inf` →
  `ValueError` (CHANGELOG, «Cambiado»).
- **Cómo:** `src/pypex/graphics.py` cambia `_offset` por una matriz afín
  `_tf`; `_plain()` conserva el camino de 0.9 cuando solo hay
  desplazamiento (las 459 pruebas previas pasan sin tocarlas). Con giro:
  rectángulos y elipses como polígonos; imágenes y texto con
  `_blit_affine` (escala por vecino más próximo, reflejo y giro);
  `_visible_area` con giro devuelve la caja de lo visible (la usa
  `TileMap.draw`).
- **Archivos:** `src/pypex/graphics.py`, `tests/test_graphics_0_10.py` (16
  pruebas), `examples/formas/main.py` (nuevo), `games/robots/main.py`
  (`view`, `follow`, `ZOOM_MAX` 1,25; TEMBLOR quita también el zoom),
  `tests/test_robots.py` (1 prueba), `docs/contrato-api.md`,
  `docs/referencia-api.md`, `docs/decisiones/README.md`, `CHANGELOG.md`,
  `games/robots/README.md`, `docs/diseno-bloque-c.md` (estado).
- **Incidentes:** el ejemplo usaba las teclas `+` y `kp+`, que PyPex no
  nombra (`ValueError`); el zoom del ejemplo va con Z, X y la rueda. Dos
  pruebas mías tenían coordenadas mal calculadas (partícula girada; robot
  en el borde que la cámara descarta) y se corrigieron.
- **Medido:** Noche de titanes a `set_scale(2)`, 120 fotogramas por arena:
  sin zoom 0,86/1,62/1,07 ms, con zoom 1,25 0,99/1,69/1,35 ms por
  fotograma.
- **Comprobado:** capturas del ejemplo (zoom 1 y 1,8 con giro de 29°; marca
  del clic en su sitio) y de Noche de titanes (zoom 1,25 con los robots
  juntos, 1 separados). Pruebas abajo.
- **Pendiente:** C3 a C5; jugar el ejemplo y el zoom a mano.

## 2026-12-17 · Bloque C, fase C3 · Canvas y get_pixel (D-067, D-068)

- **API nueva (desde 0.10):** `new_canvas`, `set_canvas`, `get_canvas`,
  clase `Canvas` (subclase de `Sprite`: `clear`, `get_width`,
  `get_height`, `get_pixel`) y `Sprite.get_pixel`.
- **Cómo:** `src/pypex/graphics.py` separa `_window_scale` (la ventana) de
  `_scale` (donde se dibuja); `_canvas()` devuelve el destino actual y
  `_window()` la ventana (`get_width`, `get_height`, `get_surface`). El
  canvas guarda su densidad (`_k`) y no usa caché de recortes porque su
  contenido cambia. `draw` pasa a `_draw_transformed`/`_blit_affine` el
  tamaño en píxeles del juego, no el de la superficie. En un canvas,
  `"replace"` pinta directo con Pygame (copia la transparencia) y `"add"`
  usa `BLEND_RGBA_ADD`. `src/pypex/mouse.py` pasa a `_window_scale`.
  `_begin_frame` vuelve a la pantalla.
- **Archivos:** `src/pypex/graphics.py`, `src/pypex/mouse.py`,
  `tests/test_graphics_0_10.py` (5 pruebas más y la del ejemplo
  parametrizada), `examples/terreno/main.py` (nuevo),
  `docs/contrato-api.md`, `docs/referencia-api.md`,
  `docs/decisiones/README.md`, `CHANGELOG.md`, `docs/diseno-bloque-c.md`.
- **Incidente:** la prueba de escala 2 abría la ventana por defecto
  (640×480), que no cabe al doble en el monitor ficticio y se quedaba en
  escala 1; usa una ventana de 160×120.
- **Comprobado:** captura del ejemplo: cráter donde cae la bala y el tanque
  que cae por el agujero abierto bajo él. Pruebas abajo.
- **Pendiente:** C4 y C5; probar el ejemplo a mano.

## 2026-12-17 · Bloque C, fase C4 · Música en streaming, paneo y tono (D-069)

- **API nueva (desde 0.10):** `px.audio.new_source(path, kind="static")`
  con `"stream"`; `Source.kind`, `set_pan`/`get_pan`,
  `set_pitch`/`get_pitch`.
- **Cómo:** `src/pypex/audio.py`. `"stream"` usa `pygame.mixer.music`
  (`_music` guarda cuál suena; tocar otra la para). El paneo va con
  `Channel.set_volume(izq, der)` en cada `play` y al cambiarlo. El tono
  remuestrea las muestras crudas (`Sound.get_raw`) con `array`, según el
  formato del mezclador, y guarda hasta 8 tonos por fuente (`OrderedDict`).
  Sin mezclador, todo sigue en silencio.
- **Juegos:** Brinco toca `sounds/music.wav` (melodía original generada por
  `generate_sounds.py`: 16 s, 706 KB, CC0 por `REUSE.toml`; los otros cinco
  efectos salen idénticos al regenerar) en streaming y en bucle. Noche de
  titanes prepara tres tonos de `punch` y `smash` (`blows`, `pitched`,
  `play_at`) y los panea según `x`; carga en 48 ms en total.
- **Archivos:** `src/pypex/audio.py`, `tests/test_audio_0_10.py` (6
  pruebas), `games/platformer/main.py`,
  `games/platformer/sounds/generate_sounds.py`,
  `games/platformer/sounds/music.wav` (nuevo),
  `games/platformer/sounds/README.md`, `games/platformer/README.md`,
  `games/robots/main.py`, `games/robots/sounds/README.md`,
  `tests/test_robots.py` (el arreglo silencia `blows`),
  `docs/contrato-api.md`, `docs/referencia-api.md`,
  `docs/decisiones/README.md`, `CHANGELOG.md`, `docs/diseno-bloque-c.md`.
- **Incidente:** la primera edición del arreglo de pruebas buscaba una línea
  que aparece dos veces en `tests/test_robots.py`; se aplicó a la del
  arreglo `quiet`.
- **Pendiente:** oír la música, el paneo y los tonos a mano (aquí el audio es
  el controlador ficticio de SDL); C5.

## 2026-12-17 · Bloque C, fase C5 · Ruido, ratón atrapado y relativo, portapapeles (D-070)

- **API nueva (desde 0.10):**
  - `px.math.noise(x, y=None, z=None)`, en el módulo nuevo `px.math`.
  - `px.mouse.set_grabbed`/`is_grabbed` y `set_relative_mode`/`get_relative_mode`.
  - La función del juego `mousemoved(x, y, dx, dy)`, añadida a `_hints.PARAMETERS`, que valida sus parámetros como las demás.
  - `px.system.get_clipboard_text`/`set_clipboard_text`.
- **Cómo:**
  - El ruido es Perlin clásico sin dependencias, con una permutación fija barajada con un generador congruencial propio.
  - En 1D se usa la línea `y = 0,5`, porque en una `y` entera el ruido 2D pierde la mitad de sus gradientes.
  - El 2D se escala por 0,66: medido con 200 000 puntos, el rango crudo es ±0,755.
  - Velocidad: 3,9 µs por llamada en 2D y 5,8 µs en 3D.
  - `mousemoved` divide `event.rel` por la escala de la ventana.
  - Cada `run` empieza sin atrapar el ratón y sin modo relativo.
  - El portapapeles usa `pygame.scrap`, que necesita la ventana abierta (fuera de `run` da `RuntimeError`).
- **Ejemplo nuevo:** `examples/cuevas` (0BSD), cuevas de 240×135 casillas dibujadas una vez en un canvas, en unos 0,3 s.
  - Teclas: N mapa nuevo, C copia su código `cueva-N`, V lo carga desde el portapapeles, G atrapa el ratón.
  - Se arrastra con el botón derecho en modo relativo.
  - Captura revisada: `/tmp/claude-1000/s/182403924064/scratchpad/cuevas.png`, con roca y túneles legibles, y «Cargado: cueva-42» tras copiar y pegar.
- **Archivos:**
  - Nuevos: `src/pypex/math.py`, `tests/test_math_mouse_0_10.py` (9 pruebas), `examples/cuevas/main.py`.
  - Modificados en el motor: `src/pypex/__init__.py`, `_hints.py`, `mouse.py`, `system.py`.
  - Modificadas en las pruebas: `tests/test_save_system.py` (lista pública de `px.system`) y `tests/test_graphics_0_10.py` (el ejemplo `cuevas` también se ejecuta sin pantalla).
  - Documentos: `docs/contrato-api.md`, `docs/referencia-api.md`, `docs/decisiones/README.md`, `CHANGELOG.md`, `docs/diseno-bloque-c.md` (completo) y `docs/comparacion-love.md` (huecos cerrados en 0.10).
- **Incidentes:**
  - En la primera versión del ejemplo, el tono de la roca salía negativo en el borde y `set_color` lo rechazó con su mensaje en español. Se limitó a 0.
  - Roca y túneles estaban al revés: el umbral se invirtió tras ver la captura.
  - Una edición del módulo del ratón falló a medias porque buscaba texto que no coincidía. Se repitió entera; `pyflakes` detectó los nombres que faltaban.
- **Pendientes:**
  - Probar el ratón atrapado y relativo, y el portapapeles con otro programa, en un escritorio real: aquí SDL usa el controlador ficticio.
  - Windows.

## 2026-12-17 · Bloque C, fase C5, corrección · Modo relativo que el sistema no tiene (D-070)

- **Fallo:** la integración continua de `2b687c0` falló en Windows (Python 3.10, 3.11, 3.13 y 3.14), con 1 prueba fallida y 497 pasadas. Linux pasó.
  - En el vídeo ficticio de SDL en Windows, `pygame.mouse.set_relative_mode(True)` lanza `pygame.error: No relative mode implementation available`.
  - Un equipo real sin esa capacidad habría cerrado el juego.
- **Corrección (cambio de firma antes de publicar 0.10):**
  - `px.mouse.set_relative_mode(enabled)` ahora devuelve `bool`, como `px.gamepad.vibrate`: `True` si se aplicó y `False` si el sistema no lo admite.
  - Si no lo admite, `get_relative_mode()` queda en `False`, y apagarlo siempre devuelve `True`.
  - `_open` lo apaga con la misma función.
  - D-070, el contrato y la referencia lo dicen.
  - El ejemplo de la referencia arrastra con una variable `dragging`, como `examples/cuevas`, así que funciona también sin modo relativo.
- **Archivos:** `src/pypex/mouse.py`, `tests/test_math_mouse_0_10.py` (prueba nueva que simula el `pygame.error`; la prueba de reinicio acepta los dos resultados), `docs/contrato-api.md`, `docs/referencia-api.md`, `docs/decisiones/README.md`.
- **Verificación:** las pruebas de ratón pasan en Linux (21 pasadas). El resultado de Windows se ve en la integración continua del commit de esta corrección.

## 2026-12-17 · Juego nuevo The Blood Hunt (corte vertical) y modo «add» con imágenes opacas

- **Objetivo:** construir `games/blood` a partir del documento maestro del autor (`games/blood/THE_BLOOD_HUNT_DOCUMENTO_MAESTRO.md`) y sus láminas de concepto, como un corte vertical. Incluye:
  - Black Hollow, espada y ballesta, ocho criaturas y el barón como élite;
  - rachas, Luna de Sangre, experiencia y mejoras, narrador;
  - resultados, Salón de los Cazadores, bestiario, opciones y pausa.
- **Decisiones locales (sin respuesta explícita del autor, por defecto recomendado):**
  - se usan sus imágenes recortadas y animadas por programa;
  - el cazador mide unos 32 px;
  - el Salón usa `px.save` (JSON) y no SQLite;
  - los otros dos mapas aparecen como «EN PREPARACIÓN».
  - No hay API pública nueva del juego.
- **Fallo del motor encontrado y corregido:** `px.graphics.draw` en modo `"add"` con una imagen sin canal alfa lanzaba `ValueError: source surface to be alpha pre-multiplied must have alpha channel`, porque `premul_alpha()` exige alfa.
  - `src/pypex/graphics.py` tiene ahora `_premultiplied()`: una imagen opaca se suma tal cual. Cubre la ventana y el canvas.
  - Prueba nueva en `tests/test_graphics_0_10.py`. Falla sin la corrección (comprobado con `git stash`) y pasa con ella.
- **Archivos nuevos:**
  - `games/blood/`: 15 módulos, `assets/make_sprites.py` con sus PNG, `sounds/generate_sounds.py` con 14 WAV, y tres README.
  - `tests/test_blood.py`: 16 pruebas.
- **Archivos modificados:** `src/pypex/graphics.py`, `tests/test_graphics_0_10.py`, `CHANGELOG.md`, `README.md`.
- **Comandos y resultados:**
  - `.venv/bin/python -m pytest -q -o addopts=""`: 516 pasadas, 3 omitidas.
  - `tests/test_defense.py tests/test_blood.py tests/test_defense.py` sin orden aleatorio: 62 pasadas. Los módulos de nombres repetidos (`datos`, `titulo`…) no se pisan.
  - `pypex doctor games/blood`: «todo bien».
  - `pyflakes`: limpio.
  - Jugador automático de 240 s (script fuera del repositorio): vivo, 396 bajas, nivel 9, racha máxima 235. Coste por fotograma: 0,15 ms de `update` y 5,2 ms de `draw`.
  - Jugador quieto: muere a los 144 s. Se ven la pantalla de resultados, el título «Exterminador» y la partida guardada una sola vez.
  - Carga de 150 criaturas más un barón con Luna de Sangre: 0,8 ms de `update` y 5,5 ms de `draw` por fotograma (el límite de 60 fps es 16,7 ms).
- **Pruebas de `test_blood.py` (§22 del documento):**
  - Puntos: 10 sin racha, ×3 con racha de 50 y ×2 con Luna; redondeo hacia abajo.
  - Racha: cada rango se anuncia una vez y, si se cruzan varios, el más alto; se rompe a los 4 s sin perder puntos; tope ×15.
  - Una baja doble en el mismo fotograma cuenta una vez.
  - La horda aparece fuera de la pantalla y en casillas libres, y nunca deja de llegar.
  - Moverse en diagonal no es más rápido.
  - La pausa congela el reloj y la racha.
  - Al caer: escena de resultados, la partida guardada una vez y no duplicada al cerrar de nuevo.
  - Subir de nivel abre la mejora y la aplica.
  - Salón: orden, desempates, abandonadas fuera de la clasificación, paginación, récords y persistencia entre ejecuciones.
  - Recorrido completo sin pantalla: Enter, nombre, Enter, Enter y dos segundos de cacería.
- **Incidentes:**
  - La luz (`light.png`) era opaca y provocó el fallo del motor anterior.
  - La escena salía demasiado oscura y las criaturas se perdían. Las figuras se dibujan ahora encima de la oscuridad, con un borde oscuro de 1 px, y se subió el brillo del mapa y del ambiente.
  - La letra de PyPex no tiene `← → ↑ ↓ ✦ ☾ ☽` y salían cuadros vacíos. Se cambiaron por palabras y rayas.
  - Un tamaño de letra no precargado (22) daba `KeyError`. Ahora las letras se crean al pedirlas y se vacían en cada `load()`, porque al reabrir el juego las anteriores ya no valen.
- **Capturas revisadas:** cacería, Luna de Sangre, 150 criaturas, resultados, portada, nombre, mapa, mejora, pausa, Salón, bestiario y opciones (en el scratchpad de la sesión).
- **Pendientes:**
  - El autor decide la licencia y la procedencia de las láminas hechas con ChatGPT: dentro de `games/` serían CC0 según `REUSE.toml`.
  - Decidir dónde viven las láminas de referencia (`games/blood/examples`, 8,8 MB), porque `pypex export` las empaquetaría. Mientras no se decida, el juego no entra en `exportar.yml`.
  - Probarlo con teclado, ratón y mando reales, y con sonido.
  - Ajustar la dificultad con partidas de personas.
  - Windows.
- **Commits:** ninguno todavía; el juego espera la decisión de licencia.

## 2026-12-17 · The Blood Hunt: animación de las figuras

- **Objetivo:** el autor jugó el corte vertical («se juega bien») y pidió sprites animados: mirar arriba y abajo, quieto, ataque y herido.
- **Límite del arte:** las láminas solo traen una pose por figura, vista desde abajo a la derecha. Mirar arriba y abajo necesita dibujos nuevos.
- **Lo hecho, acordado con el autor («adelante»):**
  - `games/blood/animacion.py` (nuevo) define los estados `idle`, `walk`, `attack`, `shoot`, `hurt`, `dodge` y `dead`, y la dirección `up`, `down` o `side` según el ángulo de puntería.
  - **Animación por partes:** el cuerpo respira, se balancea, se echa atrás y golpea, retrocede, se dobla apartándose del golpe, gira al esquivar y cae con un rebote. Las últimas 6 filas de la imagen se dibujan como dos piernas que se alternan.
  - **Criaturas:** caminan con pasos a un ritmo proporcional a su velocidad, se doblan al ser golpeadas y se echan atrás mientras preparan un ataque. Al morir caen y se hunden en el suelo durante 1,1 s; hay como mucho 60 caídas a la vez.
  - **Tiras de fotogramas:** `recursos.load_strips()` carga `assets/anim/<figura>_<acción>_<dirección>_<n>.png` y la animación las usa si existen. La búsqueda va de la dirección pedida a `side` y después a `down`; `hunter_sword` cae en `hunter`.
  - `assets/make_animations.py` (nuevo) prepara las tiras de `assets/anim_src`: quita el fondo magenta si no hay transparencia, limpia con `crisp` y `outline` (de `make_sprites.py`), aplica una escala por tira a la altura de la figura, pone los pies en la misma fila y genera la versión `_flash`.
- **Otros archivos:**
  - `games/blood/caceria.py`: temporizadores `shot`, `hurt` y `hurt_side`; lista `corpses`; `hunter_action()`; `draw_enemy()` y `draw_corpse()`. Se quita `draw_figure`.
  - `games/blood/recursos.py`: `strips`, `ANIM` y `load_strips()`.
  - Documentación: `games/blood/README.md` y `games/blood/assets/README.md`.
  - `tests/test_blood.py`: 2 pruebas nuevas.
- **Pruebas nuevas:**
  - Las acciones del cazador cambian según lo que hace.
  - Las caídas aparecen y desaparecen.
  - Las direcciones son correctas.
  - Cada golpe termina en la pose de reposo.
  - Una tira falsa con fondo magenta pasa por `make_animations`: queda transparente, con la altura de la figura y los pies alineados, y el juego la carga y la dibuja (y usa `side` cuando falta `up`).
- **Comandos y resultados:**
  - `tests/test_blood.py`: 18 pasadas.
  - Suite completa: 518 pasadas, 3 omitidas.
  - `pypex doctor games/blood`: «todo bien».
  - `pyflakes`: limpio.
  - Jugador automático, 120 s: vivo, 250 bajas.
  - Carga de 150 criaturas: 0,8 ms de `update` y 7,1 ms de `draw` (antes 5,5 ms; cada criatura se dibuja ahora girada o escalada).
  - Capturas revisadas: hoja de poses ampliada y partida.
- **Pendientes:**
  - Tiras reales del autor (no hay ninguna todavía; `assets/anim` no existe).
  - Juzgar la animación en movimiento: aquí solo se vieron fotogramas sueltos.
  - Rendimiento en equipos más lentos.
  - La decisión de licencia de la entrada anterior.
- **Commits:** ninguno; sigue esperando la decisión de licencia.

## 2026-12-17 · The Blood Hunt: lista de animaciones y ocho direcciones

- **Objetivo:** el autor pidió una hoja con todos los archivos que debe generar para que todo esté animado: las criaturas y el cazador mirando en todas las direcciones.
- **Cambio de convención:** antes de que exista ninguna tira, las direcciones pasan de `down`, `up` y `side` a cinco dibujadas: `down`, `downright`, `right`, `upright` y `up`. La izquierda es la derecha volteada, así que el cazador mira hacia las 8.
  - `animacion.direction_of()` divide el ángulo en sectores de 22,5° y 67,5°.
  - `NEAREST` elige la dirección más parecida cuando falta una tira.
  - Las criaturas miran hacia el cazador.
- **Acciones nuevas para las criaturas:**
  - `windup`: el desollado y el barón se preparan para golpear. Avanza según su temporizador (`enemy["windup"]`); por partes, se agachan, tiemblan y se echan atrás.
  - `dash`: la embestida del barón.
  - `make_animations.py` acepta las dos y las cinco direcciones.
- **Archivos:**
  - `games/blood/assets/ANIMACIONES.md` (nuevo): 112 archivos con casilla, fotogramas, dirección, prioridad y qué muestra cada fotograma. También las reglas de las tiras, el texto para el generador y la nota de licencia. Se generó con un script para no tener erratas.
  - Modificados: `games/blood/animacion.py`, `caceria.py`, `assets/make_animations.py`, `assets/README.md` y `tests/test_blood.py` (diagonales, preparación y embestida dibujadas, nombres nuevos).
- **Verificación:**
  - Los 112 nombres de `ANIMACIONES.md` pasan `make_animations.parse` sin errores y son distintos.
  - Las acciones usadas (`attack`, `dash`, `dead`, `dodge`, `hurt`, `idle`, `shoot`, `walk`, `windup`) son las que el juego pide.
  - Recuento por prioridad: 37, 39 y 36.
  - `tests/test_blood.py`: 18 pasadas. `pypex doctor games/blood`: «todo bien». `pyflakes`: limpio.
- **Pendientes:** las tiras reales, verlas en movimiento y la decisión de licencia. **Commits:** ninguno.

## 2026-12-17 · BLOOD-ANIM-P1: primeras tiras del cazador

- **Objetivo y alcance:** iniciar la generación de las tiras de prioridad 1 de `games/blood/assets/ANIMACIONES.md`, usando las láminas actuales como referencia. Entrega parcial: 15 de 112 tiras.
- **Archivos:** creadas 15 fuentes PNG en `games/blood/assets/anim_src/` y sus 30 archivos de juego y destello en `games/blood/assets/anim/`; marcadas sus casillas en `games/blood/assets/ANIMACIONES.md`. No se cambió código ni API pública.
- **Comandos y resultados:** `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -u games/blood/assets/make_animations.py` convirtió las 15 tiras; `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -m pytest tests/test_blood.py -q` pasó 18 pruebas; `git diff --check` pasó.
- **Contrato y decisión:** se siguió el formato `<figura>_<acción>_<dirección>_<n>.png`, celdas iguales y fondo transparente de la guía. El juego carga las tiras sin cambio de API y usa `NEAREST` cuando falten. Las imágenes de `games/` quedan sujetas a la decisión de licencia CC0 descrita en la guía antes de publicarlas.
- **Incidentes:** `pygame.init()` se detuvo con el audio del entorno; la conversión terminó con el controlador SDL de audio y vídeo ficticio. La generación fue interrumpida una vez por reinicio del servidor; se comprobaron los archivos antes de retomarla.
- **Verificación y pendientes:** inspeccionadas las fuentes del cazador con espada; Linux, conversión y pruebas automatizadas. Faltan 97 tiras, inspección en movimiento y prueba en Windows. No hay commit.

## 2026-12-17 · BLOOD-ANIM-P1: ampliación de tiras del cazador

- **Objetivo y alcance:** completar las cinco direcciones de caminar del cazador con ballesta, después de la entrada parcial anterior.
- **Archivos:** añadidas cinco fuentes `hunter_crossbow_walk_*.png` en `games/blood/assets/anim_src/`, diez archivos convertidos y de destello en `games/blood/assets/anim/`; marcadas cinco casillas más en `games/blood/assets/ANIMACIONES.md`. Total acumulado: 20 de 112. Sin cambio de API pública.
- **Comandos y resultados:** `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -u games/blood/assets/make_animations.py` convirtió las 20 fuentes sin errores. Aplica el formato y las prioridades de `ANIMACIONES.md`.
- **Incidentes y pendientes:** ninguno nuevo. Siguen pendientes 92 tiras, verlas en movimiento, Windows y la decisión de publicación bajo CC0. Sin commit.

## 2026-12-17 · BLOOD-ANIM-P1: revisión de candidatos de criaturas

- **Objetivo:** revisar ocho tiras candidatas de criaturas de perfil antes de integrarlas.
- **Archivos:** sin cambios adicionales; las ocho imágenes candidatas quedaron fuera de `games/blood/assets/`.
- **Verificación e incidente:** inspección visual de `villager_walk_right_4` mostró fondo blanco texturizado y sombra, contrarios a `ANIMACIONES.md`. Se descartó la tanda para evitar rectángulos visibles en el juego. Se verificó con pygame que las 20 fuentes instaladas sí tienen alfa transparente en la esquina. No hubo cambio de API ni commit.
- **Pendientes:** rehacer las tiras de criaturas con transparencia real; siguen 92 tiras de la lista, revisión en movimiento y Windows.

## 2026-12-18 · BLOOD-ANIM: completar las 112 tiras

- **Objetivo:** completar las 112 animaciones enumeradas en `games/blood/assets/ANIMACIONES.md` para el cazador y las ocho criaturas.
- **Archivos:** añadidas las 92 fuentes restantes en `games/blood/assets/anim_src/` y diez recortes de referencia en `games/blood/assets/anim_refs/`; `games/blood/assets/anim/` contiene ahora 112 tiras de juego y 112 de destello. Marcadas las 112 casillas en `ANIMACIONES.md`. Modificados `games/blood/assets/make_animations.py` y `tests/test_blood.py`.
- **Contrato y decisión:** se conservaron nombres, acciones, cinco direcciones y cantidad de fotogramas de la guía; el juego usa las tres direcciones izquierdas volteando las derechas. No hay cambio de API pública. El conversor mide el área con alfa desde 160, como ya hace `crisp`, para que los píxeles casi transparentes no reduzcan la figura.
- **Incidentes y solución:** una tanda inicial de criaturas con referencia de lámina completa produjo fondo blanco; se descartó. Las referencias individuales transparentes permitieron generar las tiras finales. La medición anterior incluía ruido de alfa casi invisible y encogía algunas acciones; se corrigió y se volvieron a convertir las 112.
- **Comandos y resultados:** `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -u games/blood/assets/make_animations.py`: 112 conversiones, salida 0. `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -m pytest tests/test_blood.py -q`: 18 pasadas. `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -m pypex run games/blood --headless --frames 120 --screenshot /tmp/blood-animations.png`: salida 0. `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -m pypex doctor games/blood`: sin errores; un aviso esperado por pantalla ficticia, dibujó 60 fotogramas. Comprobación de inventario: 112 fuentes, 224 salidas, ninguna tira sin destello ni fotograma vacío.
- **Sistemas y pendientes:** Linux con Python 3.12.3 y pygame-ce 2.5.8. Se inspeccionaron visualmente muestras del cazador y criaturas; quedan la revisión de todas las animaciones en movimiento y Windows. Las fuentes ocupan aproximadamente 100 MB. Las imágenes generadas necesitan la decisión del autor antes de publicarse bajo CC0, como indica `ANIMACIONES.md`. Sin commit.

## 2026-12-18 · BLOOD-ANIM: revisión en cacería

- **Objetivo:** revisar las animaciones dentro del juego tras completar las 112 tiras.
- **Archivos modificados:** `games/blood/caceria.py` y `tests/test_blood.py`. No se cambió la API pública ni los recursos.
- **Incidente y corrección:** al acercarse el desollado o el barón, `update_enemy` intentaba asignar tres valores a dos destinos y lanzaba `ValueError`. Se asignan `state`, `timer` y `windup` a sus tres destinos; la prueba ahora activa las dos ramas reales antes de dibujar.
- **Comandos y resultados:** ejecución temporal sin pantalla de la cacería con las ocho criaturas durante 15, 30, 45, 60 y 180 fotogramas: salida 0; se inspeccionó un mosaico de las cuatro primeras capturas y la última. `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -m pytest tests/test_blood.py -q`: 19 pasadas. Comprobación de los 112 archivos convertidos: todos los fotogramas de cada tira son distintos; el juego cargó 112 tiras y recorrió 180 actualizaciones con las ocho criaturas.
- **Contrato y pendientes:** se mantiene la preparación y embestida descrita en `ANIMACIONES.md`. Comprobado en Linux, Python 3.12.3, pygame-ce 2.5.8. Falta prueba en Windows y revisión manual de cada acción a escala real con un control humano. Sin commit; sigue pendiente la decisión de publicación CC0.

## 2026-12-18 · BLOOD-ANIM: corrección visual de vistas traseras

- **Objetivo:** revisar las 112 tiras a escala de juego y corregir incoherencias visibles de dirección y anatomía.
- **Archivos modificados:** 16 fuentes `hunter*_(up|upright)_*.png` y dos fuentes `crawler_walk_(up|upright)_4.png` en `games/blood/assets/anim_src/`, con sus 36 salidas de color y destello regeneradas en `games/blood/assets/anim/`. No se cambiaron código, contrato ni API pública.
- **Incidentes y solución:** el cazador enseñaba el colgante del pecho en vistas de espalda; se editaron las 16 tiras para mostrar la parte posterior del abrigo. El rastrero aparecía bípedo en las dos vistas traseras; se regeneraron a cuatro patas, con la espalda hacia la cámara.
- **Verificación:** se construyeron e inspeccionaron 11 láminas temporales con todas las acciones convertidas, además de fuentes ampliadas de las correcciones. Las 112 tiras conservan fondo transparente, todos sus fotogramas distintos y destello correspondiente. Cacería automatizada con ocho criaturas durante 180 fotogramas: salida 0. `SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=dummy .venv/bin/python -m pytest -q`: salida 0, tres pruebas omitidas. `git diff --check`: sin problemas.
- **Sistema y pendientes:** Linux, Python 3.12.3, pygame-ce 2.5.8. Falta Windows y una prueba de juego manual con controles físicos. No se hizo commit ni publicación; sigue pendiente la decisión de distribuir estas imágenes generadas bajo CC0.

## 2026-12-18 · BLOOD-ANIM: reconversión y revisión de las 112 tiras

- **Objetivo:** usar en el juego las tiras generadas por el autor y señalar las defectuosas para su corrección.
- **Archivos:** regenerados los 224 archivos de `games/blood/assets/anim/` a partir de `anim_src/`, porque nueve fuentes del cazador eran más nuevas que su conversión. Sin cambios de código ni de API pública.
- **Comandos y resultados:** `.venv/bin/python games/blood/assets/make_animations.py`: 112 conversiones sin error. `.venv/bin/python -m pytest -q -o addopts=""`: 519 pasadas, 3 omitidas. Jugador automático de 120 s: vivo, 250 bajas, update 0,18 ms y draw 5,17 ms por fotograma. Se inspeccionaron hojas de contacto de las 112 tiras a escala ×3 y capturas de la cacería a 60 s y 100 s.
- **Defectos vistos (para corregir en las fuentes):** restos del fotograma vecino dentro de la celda en `baron_dash_downright_3`, `baron_dash_right_3`, `baron_dash_up_3`, `baron_dead_right_4`, `hunter_dead_right_5`, `villager_dead_right_4`, `villager_woman_dead_right_4` y un punto suelto en `hunter_sword_attack_up_4` y `hunter_sword_attack_upright_4`. Varias tiras `*_down_*` (cazador con ballesta y espada, aldeano) se ven de perfil o 3/4 en lugar de frente. `crawler_walk_up_4` tiene otra escala y postura que las demás direcciones del rastrero.
- **Pendientes:** revisión humana en movimiento, Windows, y la decisión de licencia de las imágenes generadas; las fuentes ocupan 100 MB y no deberían entrar en el repositorio tal cual. Sin commit.

## 2026-12-18 · BLOOD: pantalla completa y juego completo con mando

- **Objetivo:** poder jugar The Blood Hunt en pantalla completa y entero con mando.
- **Archivos modificados:** `games/blood/estado.py` (ajuste `fullscreen` y `set_fullscreen`, que lo aplica y lo guarda), `games/blood/opciones.py` (primera opción «Pantalla completa»), `games/blood/main.py` (aplica el ajuste al arrancar; `F11` la alterna; la palanca izquierda recorre los menús como la cruceta, un paso por empujón, fuera de la cacería), `games/blood/caceria.py` (con mando se apunta con la palanca derecha; si está quieta, hacia donde se camina con la izquierda; si tampoco, se conserva el último apuntado; mover el ratón devuelve el apuntado al ratón), `games/blood/titulo.py`, `games/blood/README.md` y `tests/test_blood.py` (prueba nueva). Sin cambios en el motor ni en la API pública: usa `px.window.set_fullscreen`, `px.gamepad.get_axis` y `px.scene.current`.
- **Comandos y resultados:** `.venv/bin/python -m pytest -q -o addopts=""`: 520 pasadas, 3 omitidas. `tests/test_blood.py`: 20 pasadas. `uvx -q pyflakes games/blood/*.py tests/test_blood.py`: limpio. `.venv/bin/pypex doctor games/blood`: «todo bien». `px.window.set_fullscreen(True)` y `False` con el controlador ficticio de SDL: sin error, el juego sigue en 640×360. Captura de Opciones revisada.
- **Pendientes:** probar con un mando real y en un monitor real (Linux y Windows); la entrada del nombre sigue sin teclado en pantalla (con mando se usa el último nombre o «Cazador»). Sin commit.

## 2026-12-18 · BLOOD-DOCS: documentación y web con The Blood Hunt

- **Objetivo:** que la documentación y la web presenten el juego nuevo.
- **Archivos modificados:** `README.md` (entrada 31 de la lista de documentos y renumeración de 32 a 37), `CHANGELOG.md` (animación en ocho direcciones, mando y pantalla completa en la entrada del juego), `PYPI.md` y `docs/comparacion-love.md` (el juego más grande, sin tutorial, desde 0.10), `docs/compatibilidad.md` (fila de lo verificado y pendiente de mando real, pantalla completa real y Windows), `games/blood/README.md` (pantalla completa, mando y animación con las 112 tiras), `games/blood/assets/README.md` (estado de las tiras y tamaño de las fuentes), `web/build.py` (página «Juego: The Blood Hunt» en `docs/the-blood-hunt/`), `web/inicio.html` (sexta ficha en la sección de juegos; «nuevo» pasa de Noche de titanes a The Blood Hunt) y `web/capturas.py` (guion de `blood`, botones del ratón mantenidos y guardado en una carpeta temporal para no tocar los ajustes ni los récords del usuario). Creado `web/img/blood.png`. Sin cambios de API pública.
- **Comandos y resultados:** `.venv/bin/python web/capturas.py blood`: captura de 640×360 a los 39 s de cacería, revisada (horda, racha, tajo y HUD). `uv run --with-requirements web/requirements.txt python web/build.py <temporal>`: «Web creada»; existe `docs/the-blood-hunt/index.html` y sus enlaces a `ANIMACIONES.md` y al documento maestro apuntan a GitHub. `uvx -q pyflakes web/capturas.py web/build.py`: limpio. `.venv/bin/python -m pytest -q -o addopts=""`: 520 pasadas, 3 omitidas. Se borró el `uv.lock` que creó `uv run`.
- **Pendientes:** los enlaces de la página a GitHub fallan hasta que el juego esté en `main`; la web no se ha visto en un navegador; `exportar.yml` sigue sin exportar `blood` hasta decidir la licencia del arte y sacar las láminas de referencia. Sin commit.

## 2026-12-18 · BLOOD-PUB: licencia del arte, láminas fuera del juego y publicación

- **Objetivo:** publicar The Blood Hunt en el repositorio con la licencia de sus imágenes decidida (D-071).
- **Archivos:** movidas las cinco láminas de `games/blood/examples/` a `docs/blood/`; `games/blood/assets/make_sprites.py` las lee de allí. `.gitignore` excluye `games/blood/assets/anim_src/`. `REUSE.toml` declara `docs/blood/*.png` como CC0 (la regla va detrás de la de documentación porque en REUSE gana la última que coincide). `docs/decisiones/README.md` añade D-071. `.github/workflows/exportar.yml` exporta también `blood`. Actualizados `games/blood/assets/README.md` y `ANIMACIONES.md`.
- **Comandos y resultados:** `make_sprites.py` con la ruta nueva: las 30 imágenes salen idénticas (sha1). `uvx -q reuse spdx`: `docs/blood/bestiario.png` es CC0-1.0. `uvx -q reuse lint`: solo faltan los 9 archivos de `course_videogame/`, que no se suben. `.venv/bin/python -m pytest -q -o addopts=""`: 520 pasadas, 3 omitidas. `pypex doctor games/blood`: «todo bien». `pypex export games/blood`: exporta y el ejecutable sigue vivo a los 5 s con `env -i`; en local pesa 141 MB porque incluye `anim_src` (sin ella, como en la integración continua, no).
- **Pendientes:** mando real, pantalla completa real y Windows. Commit y push en esta misma tarea.

## 2026-12-18 · Versión · 0.10.0

- **Objetivo:** el autor pidió preparar la 0.10.0: bloque C (D-065 a D-070), vibración del mando (D-064), arreglo del modo `"add"` y The Blood Hunt.
- **Archivos:** `pyproject.toml` y `src/pypex/__init__.py` (0.10.0); `CHANGELOG.md` (`[0.10.0] - 2026-12-18` y su enlace); `README.md`, `CONTRIBUTING.md`, `PYPI.md` y `docs/contrato-api.md` (versión y alcance «0.1 a 0.10»); `docs/referencia-api.md` («Novedades de 0.10»); `docs/cambios-1.0.md` (hasta 0.10.0, apartado 7 sobre `translate` con `nan`/`inf` y ocho filas de novedades); `docs/plan-1.0.md` (versiones publicadas y prueba a mano pendiente); `docs/comparacion-love.md` (sin «sin publicar»); `docs/compatibilidad.md` (sección 0.10.0). Commit `efd23f2` y etiqueta anotada `v0.10.0`.
- **Comandos y resultados:** `.venv/bin/python -m pytest -q -o addopts=""` → 520 pasan, 3 omitidas. `git archive v0.10.0` + `pyproject-build` → wheel `ff862b77132c…` (528 155 bytes) y sdist `a07c5eb10f68…` (484 609 bytes) en `dist/`; `twine check` aprobado. Entorno limpio con Python 3.14.7 y el wheel `[export]`: `pypex version` 0.10.0; `doctor games/blood` sin errores (un aviso por la pantalla ficticia); `run --headless` vivo a los 8 s (`timeout` → 124); `export` crea la carpeta (58 MB) y el zip; el ejecutable vivo a los 4 s con `env -i`.
- **Pendiente:** subir a PyPI (el autor, con `.venv/bin/python -m twine upload dist/pypex_engine-0.10.0*`, usuario `__token__`) y comprobar que los SHA-256 de PyPI coinciden. La vibración con un mando real y The Blood Hunt con mando y pantalla completa reales siguen sin probar; Windows a mano (P10-08). Los zip de los juegos los adjunta `exportar.yml` al subir la etiqueta.

## 2026-12-18 · Versión · 0.10.0: exportación de la etiqueta

- **Incidente:** al subir `v0.10.0` (en `efd23f2`), `exportar.yml` falló en Linux con The Blood Hunt: «llevaría bibliotecas sin su aviso de licencia: libuuid.so.1». El juego importaba `uuid` para el identificador de cada cacería. En local no se reprodujo.
- **Corrección:** `games/blood/caceria.py` usa `os.urandom(16).hex()` (mismo formato, 32 cifras hexadecimales) en lugar de `uuid` (commit `09228be`). `tests/test_blood.py`: 20 pasan. Como la versión no estaba en PyPI ni tenía página en GitHub, la etiqueta `v0.10.0` se borró del remoto y se volvió a crear en `09228be`.
- **Resultados:** wheel y sdist reconstruidos desde la etiqueta nueva, idénticos a los anteriores (`ff862b77132c…` y `a07c5eb10f68…`; los juegos no van en el paquete), `twine check` aprobado. `exportar.yml` en `v0.10.0`: éxito en Linux y Windows; la página de la versión tiene los doce zip (seis juegos × dos sistemas). Pruebas y Web en `main`: éxito.
- **Pendiente para el motor:** un juego que importe `uuid` no se puede exportar en Linux hasta que `_export.py` conozca la licencia de `libuuid` (BSD-3-Clause, de util-linux). Sigue pendiente subir a PyPI (el autor).

## 2026-12-18 · Tutorial · The Blood Hunt

- **Objetivo:** el autor subió la 0.10.0 a PyPI y pidió el tutorial de The Blood Hunt y la página al día. Comprobado antes: PyPI sirve `pypex_engine-0.10.0` con SHA-256 `ff862b77132c…` (wheel) y `a07c5eb10f68…` (sdist), los construidos.
- **Archivos creados:** `docs/tutorial/blood.md` (8 pasos: cámara y apuntado, horda con deuda de criaturas, espada en arco y ballesta, rachas, experiencia y mejoras, la noche con canvas y Luna de Sangre, del tutorial al juego, exportar); `examples/tutorial_blood/paso1_cazador.py` a `paso6_noche.py` (114 a 459 líneas), su `README.md` y `assets/` (seis imágenes copiadas de `games/blood/assets/`, CC0 por D-071); `tests/test_tutorial_blood.py` (11 pruebas).
- **Archivos modificados:** `web/build.py` (página `docs/tutorial-blood/`), `web/inicio.html` («Seis juegos completos, paso a paso»; la ficha lleva al tutorial), `README.md` (seis juegos; entrada 9 nueva y renumeración de 10 a 38), `PYPI.md`, `docs/comparacion-love.md`, `docs/referencia-api.md`, `games/blood/README.md` y `CHANGELOG.md` («Sin publicar»: el tutorial). Sin cambios en el motor ni en la API.
- **Comandos y resultados:** jugador automático de 90 s en cada paso: el 1 camina; en el 2 el cazador, sin armas, cae a los 23 s; del 3 al 6 sigue vivo con 157 a 208 bajas; el 5 sube a nivel 4 con tres mejoras y el 6 a nivel 5; de 2,6 a 5,5 ms por fotograma. Paso 6 a 150 s: 395 bajas, nivel 7. Capturas revisadas: paso 1, derrota del paso 2, mejoras del paso 5 y la noche del paso 6. `pypex doctor` en los seis pasos: «todo bien». `tests/test_tutorial_blood.py`: 11 pasan (cada línea de código del texto existe en un paso o en `games/blood`, y los enlaces existen). `.venv/bin/python -m pytest -q -o addopts=""`: 531 pasan, 3 omitidas. `web/build.py`: crea `docs/tutorial-blood/` y sus enlaces a archivos del repositorio van a GitHub.
- **Incidente:** la primera versión de la prueba del paso 4 esperaba 125 puntos; son 115 porque la quinta baja ya cuenta a ×1,2. Se corrigió la prueba, no el juego.
- **Pendientes:** que una persona siga el tutorial desde cero; Windows a mano.

## 2026-12-20 · Motor · Exportar juegos que usan la biblioteca estándar

- **Objetivo:** cerrar el pendiente del motor que dejó la 0.10.0: un juego que importa `uuid` no se podía exportar en Linux.
- **Causa:** `_export.py` no conocía las bibliotecas del sistema que traen varios módulos estándar. Una sonda que importa 15 módulos se detuvo por `libffi.so.8` (`ctypes`), `libsqlite3.so.0` (`sqlite3`), `libreadline.so.8` y `libtinfo.so.6` (`readline`, que buscan `pdb`, `cmd` y `asyncio`).
- **Archivos modificados:** `src/pypex/_export.py` (componentes libffi, libuuid, libmpdec y SQLite; `--exclude-module readline`), `tests/test_export.py` (siete nombres de biblioteca y una exportación real más), `docs/contrato-api.md`, `docs/diseno-empaquetado.md`, `docs/referencia-api.md` (también cómo dejar archivos fuera del exportado: una carpeta que empieza por punto) y `CHANGELOG.md`. **Creados:** `src/pypex/_licencias/LICENSE.libuuid.txt`, `LICENSE.mpdecimal.txt` y `LICENSE.sqlite.txt`, con el texto de util-linux 2.39.3, CPython 3.12.3 y SQLite 3.45.1.
- **Contrato:** sin cambios en la API de `px`. `readline` no se incluye en el exportado porque GNU Readline es GPL-3.0 y un juego con ventana no la usa; un juego que la importe directamente fallará al abrirse.
- **Comandos y resultados (Linux, Python 3.12):** `PYPEX_PRUEBA_EXPORT=1 pytest tests/test_export.py`: 45 pasan, con cuatro exportaciones reales que arrancan sin Python y sin `readline` dentro. Resto de la batería: 497 pasan. `pyflakes`: limpio. `reuse lint`: solo faltan los archivos de `course_videogame/`, que no están en el repositorio.
- **Pendientes:** `libuuid` y `libmpdec` no aparecen como bibliotecas sueltas en este Python, así que aquí solo se prueba que se reconocen por su nombre; `libuuid` la comprobará la integración continua de Linux, donde falló. Windows, también en la integración continua.

## 2026-12-20 · Motor · `px.physics` (fase 2 de D-060, adelantada a 0.11)

- **Objetivo:** física al estilo de PyPex. El autor aprobó hacerla para la 0.11 en lugar de la 1.1; decisión D-072.
- **Archivos creados:** `src/pypex/physics.py`, `tests/test_physics.py` (18 pruebas). **Modificados:** `src/pypex/__init__.py` (`physics` en `__all__`), `src/pypex/_export.py` (incluye pymunk si el juego nombra `physics`), `examples/fisica/main.py` y `docs/fisica.md` (reescritos con `px.physics`), `tests/test_export.py`, `tests/test_fisica.py`, contrato, referencia, decisiones, diseño, comparación con LÖVE, plan y guía de cambios de 1.0, `README.md`, `PYPI.md`, `web/build.py` y `CHANGELOG.md`.
- **API nueva:** `px.physics` con `new_world`, `new_body`, `new_circle`, `new_rectangle`, `new_polygon`, `new_edge`, `new_revolute_joint`, `new_rope_joint` y `debug_draw`. Nada existente cambia; Derribo sigue con pymunk directo.
- **Hallazgos sobre pymunk 7.4.0, resueltos en la capa:** se traga los errores que ocurren dentro de sus avisos de choque (ahora llegan al juego); una caja dormida se queda en el aire si se mueve el suelo `"static"` (ahora despierta); una fuerza solo dura un paso (ahora, todo el `dt`); multiplica los rebotes, así que con 0 en el suelo nada botaba (lo fijo vale 1).
- **Incidente:** una forma con una opción inválida quedaba unida al cuerpo a medias. Lo encontró la prueba de errores; ahora se valida antes de crearla.
- **Comandos y resultados (Linux, Python 3.12):** batería completa: 556 pasan, 4 omitidas (las exportaciones reales, que se ejecutaron aparte y pasan). Invasores exportado no lleva pymunk. El primer código de la guía pasa `pypex doctor` sin errores. La web se construye. Coste de `world.update(1/60)`, mediana de 120 fotogramas: 100 cuerpos, 0,24 ms; 300, 0,83 ms; 600, 2,15 ms.
- **Pendientes:** Windows, en la integración continua; jugar el ejemplo a mano; un juego completo con `px.physics`.

## 2026-12-20 · Juego · Luciérnaga, un pinball con `px.physics`

- **Objetivo:** el autor pidió un juego que use `px.physics` y eligió un pinball. Antes se subió `px.physics` (commit `d31fa99`): las pruebas de GitHub pasan en Linux y Windows.
- **Archivos creados:** `games/pinball/` (`main.py`, nueve PNG y siete WAV con sus generadores, y tres `README.md`), `tests/test_luciernaga.py` (18 pruebas) y `web/img/pinball.png`. **Modificados:** `web/capturas.py`, `web/build.py` (página `docs/luciernaga/`), `web/inicio.html`, `.github/workflows/exportar.yml`, `README.md`, `PYPI.md`, `docs/fisica.md`, `docs/referencia-api.md`, `docs/comparacion-love.md` y `CHANGELOG.md`. Sin cambios en el motor.
- **Contrato:** D-072. Palas `"kinematic"` con `set_angular_velocity`, molinillo con `new_revolute_joint`, choques con `set_callbacks` y `data`. No hizo falta `get_space()` ni `get_body()`.
- **Incidentes corregidos:** la bola se encajaba entre las guías y el eje de las palas (ahora acaban a ras); el rescate se renovaba en cada lanzamiento y una partida sin tocar nada no acababa (ahora, uno por luciérnaga).
- **Comandos y resultados (Linux, Python 3.12):** jugador automático, 150 partidas con fotogramas de 1/60 s y de 7 a 50 ms: ninguna bola sale de la mesa; sin tocar nada la partida dura 43 s de mediana, y jugando al azar, de 56 a 79 s. Batería completa: 574 pasan, 4 omitidas. `pypex doctor`: sin errores. `pypex export games/pinball`: 22 MB en zip; sin las variables del sistema sigue vivo a los 5 s. Web construida; `reuse lint` sin faltas en archivos del repositorio. Con tres luciérnagas, medianas por fotograma: 0,07 ms de `update` y 2,5 ms de `draw`.
- **Hallazgo para el motor:** `px.graphics.set_color` no tiñe las imágenes, al contrario que en LÖVE; el juego usa tres halos ya coloreados.
- **Pendientes:** que una persona lo juegue (tacto de las palas y dificultad), mando real, Windows a mano y tutorial.

## 2026-12-20 · Motor y tutorial · Teñir imágenes (D-073) y tutorial de Luciérnaga

- **Objetivo:** el autor pidió subir Luciérnaga (commit `ffeac57`), su tutorial, la web al día y empezar con el color de las imágenes.
- **API nueva:** `px.graphics.draw(..., color=(r, g, b, a))`, solo por nombre (D-073). `set_color` no cambia: medido en los siete juegos con `web/capturas.py`, teñir con él cambiaría The Blood Hunt, Fortín, Brinco (4896 de 4948 imágenes) y Luciérnaga.
- **Archivos creados:** `docs/tutorial/luciernaga.md` (6 pasos), `examples/tutorial_luciernaga/` (cuatro programas de 117 a 253 líneas, `README.md` y seis imágenes copiadas del juego), `tests/test_tutorial_luciernaga.py` y `tests/test_graphics_0_11.py`. **Modificados:** `src/pypex/graphics.py`, `games/pinball/` (un halo blanco teñido en lugar de tres coloreados), contrato, referencia, decisiones, guías, `README.md`, `PYPI.md`, `CHANGELOG.md`, `web/build.py`, `web/inicio.html` y `web/img/pinball.png`.
- **Comandos y resultados (Linux, Python 3.12):** batería completa: 597 pasan, 4 omitidas. `pypex doctor` en los cuatro pasos: sin errores. Las líneas de código y los enlaces del tutorial se comprueban en las pruebas. Web construida con `docs/tutorial-luciernaga/`. Luciérnaga exportada sigue viva a los 5 s sin las variables del sistema. `reuse lint`: sin faltas en archivos del repositorio.
- **Coste:** con tres luciérnagas, la mediana de `draw` pasa de 2,5 a 3,5 ms por fotograma (percentil 95: de 3,2 a 7,1 ms), porque cada halo teñido es una copia de la imagen en cada fotograma. Sin caché: si un juego tiñe muchas imágenes grandes, habrá que añadirla.
- **Pendientes:** que una persona siga el tutorial y juegue; mando real; Windows a mano.

## 2026-12-20 · Publicación · Versión 0.11.0

- **Objetivo:** el autor pidió preparar la versión nueva. Incluye `px.physics` (D-072), `draw(..., color=)` (D-073), los arreglos de `pypex export`, Luciérnaga y los tutoriales de The Blood Hunt y Luciérnaga. Ningún cambio incompatible.
- **Archivos modificados:** versión en `pyproject.toml` y `src/pypex/__init__.py`; `CHANGELOG.md`, `README.md`, `PYPI.md`, `CONTRIBUTING.md`, referencia, contrato, compatibilidad, plan y guía de cambios de 1.0 y comparación con LÖVE.
- **Orden:** primero `main` y la integración continua, después la etiqueta, para no tener que moverla como en 0.10.0. La construcción y sus pruebas van en la entrada siguiente.

## 2026-12-20 · Publicación · 0.11.0 construida, probada y etiquetada

- **Commit y etiqueta:** `551747e`, `v0.11.0`. La integración continua de `main` pasó (Pruebas y Web) antes de poner la etiqueta.
- **Paquetes en `dist/`**, construidos con `git archive` de ese commit y `pyproject-build`; `twine check` aprobado. SHA-256: wheel `b80f6ed3d5b1b51b494831ae5c9ece6490a7f9204c5daed8f95a81ab9ab9c534`; sdist `598f456d51cb5f8c4802f202e629fac6bce00df792b30a0033d8fc33806dc320`.
- **Entornos limpios (Linux):** Python 3.14.7 con `[export,physics]`: versión, `doctor`, 300 fotogramas y exportación de Luciérnaga, que arranca sin las variables del sistema. Python 3.10.21 sin extras: `new` y `run`, y el aviso de que falta pymunk.
- **`exportar.yml`:** los siete juegos exportados en Linux y Windows; 14 zip en la página de la versión en GitHub.
- **Pendiente:** la subida a PyPI (la hace el autor con su token) y comprobar después las huellas; jugar Luciérnaga a mano; Windows a mano (P10-08).

## 2026-12-20 · Publicación · 0.11.0 en PyPI

- **Subida:** la hizo el autor el 20/12/2026 a las 19:20 UTC.
- **Comprobado:** los SHA-256 que publica PyPI son los de `dist/`: wheel `b80f6ed3d5b1…` y sdist `598f456d51cb…`. En un entorno limpio de Linux con Python 3.12.3, `pip install "pypex-engine[physics]==0.11.0"` (con `uv`) instala la 0.11.0 y Luciérnaga corre 120 fotogramas con `--headless`.
- **Pendientes:** los de la entrada anterior, salvo la subida.

## 2026-12-20 · Prueba a mano · Luciérnaga

- **Resultado:** el autor jugó Luciérnaga y dio el visto bueno («todo ok»), sin mando. Cierra el pendiente del tacto de las palas y la dificultad.
- **Archivos modificados:** `docs/compatibilidad.md` y `docs/plan-1.0.md`.
- **Pendientes:** Luciérnaga con un mando real; Windows a mano (P10-08).

## 2026-12-20 · Motor · Los tintes de `draw(color=)` se guardan

- **Objetivo:** seguir con las mejoras del motor. Al perfilar los siete juegos, lo más caro de Luciérnaga era teñir los mismos halos en cada fotograma (límite anotado en D-073).
- **Archivos modificados:** `src/pypex/graphics.py` (cada `Sprite` recuerda sus 8 últimos tintes; un canvas no, porque su contenido cambia), `tests/test_graphics_0_11.py` (dos pruebas más) y `CHANGELOG.md`. Sin cambios de API.
- **Medido a solas (Linux, Python 3.12.3), Luciérnaga con tres luciérnagas, tres pasadas de 600 fotogramas:** la mediana de `draw` baja de 3,5–5,0 ms a 1,8 ms, y el percentil 95, de 5,1–7,3 ms a 2,3–2,5 ms.
- **Pruebas:** batería completa: 598 pasan, 4 omitidas y 1 falla, por un error de la prueba nueva del canvas (`clear(r, g, b)` lo deja transparente). Corregida la prueba, las 15 de su archivo pasan; el motor no cambió después. Con semilla fija, la captura de Luciérnaga es idéntica con y sin la caché.
- **Límite:** un color que cambia en cada fotograma se sigue tiñendo cada vez.
- **Hallazgo:** dibujar una imagen por su centro obliga a escribir `origin_x=image.width / 2, origin_y=image.height / 2`; hay 51 llamadas con `origin_x` en juegos y ejemplos, y varios definen su propia ayuda para eso. Sin decidir.

## 2026-12-20 · Motor · `draw(..., centered=True)` (D-074, para 0.12)

- **Objetivo:** colocar y girar una imagen por su centro sin escribir `origin_x` y `origin_y`. Aprobado por el autor.
- **Archivos modificados:** `src/pypex/graphics.py`, contrato, referencia, decisiones, `docs/fisica.md`, `docs/cambios-1.0.md` y `CHANGELOG.md`. `tests/test_graphics_0_11.py` pasa a llamarse `tests/test_draw_color_centered.py`, con 26 pruebas más.
- **API:** parámetro nuevo, solo por nombre y `False` por defecto. Con `origin_x` u `origin_y`, con partículas o con algo que no es `bool`, `TypeError`.
- **Comandos y resultados (Linux, Python 3.12.3):** batería completa: 625 pasan, 4 omitidas. En 24 combinaciones de giro, escala, volteo, tinte, recorte y cámara, los píxeles son idénticos a los de `origin_x=ancho / 2, origin_y=alto / 2`. Web construida; `reuse lint` sin faltas en archivos del repositorio.
- **Pendiente:** pasar juegos, ejemplos y tutoriales a `centered=True` cuando se publique la 0.12; hasta entonces deben funcionar con la versión de PyPI.

## 2026-12-20 · Motor y juego · Muelles y motores (D-075) y Polvareda, para 0.12

- **Objetivo:** muelles y motores en `px.physics`, y un juego de carreras de motos para probarlos. Aprobado por el autor.
- **API nueva:** `px.physics.new_spring_joint(a, b, x1, y1, x2, y2, length=, frequency=, damping=)` y `set_motor(speed, torque=None)` en las bisagras.
- **Archivos creados:** `games/motocross/` (`main.py`, `moto.py`, `circuitos.py`, cuatro PNG y diez WAV con sus generadores, y tres `README.md`), `tests/test_polvareda.py` (21 pruebas) y `web/img/motocross.png`. **Modificados:** `src/pypex/physics.py`, `tests/test_physics.py`, contrato, referencia, decisiones, guías, `README.md`, `CHANGELOG.md`, `web/` y `exportar.yml`.
- **Fallo de la 0.11.0 encontrado y corregido:** destruir una unión y después uno de sus cuerpos cerraba el juego con `AssertionError`, porque pymunk deja en `body.constraints` las uniones quitadas. Con prueba de regresión. Sin publicar.
- **Ajustes del juego con pilotos automáticos:** el terreno al azar formaba paredes y se cambió por piezas con pendiente limitada; una cuesta superaba la fuerza de la moto; y las volteretas eran imposibles porque el giro en el aire solo empujaba el chasis (ahora gira la moto entera alrededor de su centro de masas).
- **Comandos y resultados (Linux, Python 3.12.3):** batería completa: 654 pasan, 4 omitidas. Los rivales terminan los tres circuitos con fotogramas de 1/30, 1/60 y 1/144 s. Carreras de 26 a 35 s. `pypex export games/motocross`: el ejecutable sigue vivo a los 5 s sin las variables del sistema. Web construida; `reuse lint` sin faltas en archivos del repositorio.
- **Coste, medido a solas en el Volcán con cuatro motos:** medianas de 0,49 ms de `update` y 3,29 ms de `draw` por fotograma; montar la salida tarda 94 ms.
- **Pendientes:** que una persona lo juegue (tacto y dificultad), mando real, Windows a mano y tutorial.

## 2026-12-20 · Juego · Polvareda: salto, troncos y más dificultad

- **Objetivo:** el autor la jugó («me gusta») y pidió saltar para tomar impulso y ganar turbo, y que fuera más desafiante.
- **Cambios:** salto con carga (`Espacio` o `RB`), que empuja hacia delante sin pasar de la velocidad máxima; turbo en `Mayúsculas` o `X`, que ahora empuja también en el aire y se carga con aterrizajes limpios; troncos en los tres circuitos; menos ayuda en el aire; caída de 1,5 s; rivales que saltan, usan el turbo y suben de nivel en cada circuito. Los resultados esperan 1 s antes de aceptar teclas, porque se llega a la meta pulsando el salto.
- **Archivos modificados:** `games/motocross/` (código, sonidos `jump.wav` y `clean.wav`, y `README.md`), `tests/test_polvareda.py` (26 pruebas), `web/`, `CHANGELOG.md`. Sin cambios en el motor.
- **Ajuste con pilotos automáticos (Dunas / Cantera / Volcán, en segundos):** conducción completa 27/32/37; mejor rival 31/32/34; sin turbo 30/35/41; sin saltar los troncos 32/32/41; saltar sin parar 33/38/42; solo acelerar 41/51/51. Se probaron 16 combinaciones; antes de limitar el impulso, saltar sin parar ganaba en Dunas por 5 s.
- **Comandos y resultados (Linux, Python 3.12.3):** batería completa: 659 pasan, 4 omitidas. El juego exportado sigue vivo a los 5 s sin las variables del sistema. Web construida; `reuse lint` sin faltas en archivos del repositorio. Coste a solas en el Volcán con cuatro motos: medianas de 0,57 ms de `update` y 2,10 ms de `draw`; la salida tarda 111 ms.
- **Pendientes:** que el autor pruebe el salto y la dificultad nuevos; mando real; Windows a mano; tutorial.
- **Salto en llano, medido:** sin inclinar, con y sin gas y a tres velocidades, la moto gira 25° como mucho y cae de pie; desde 150 px/s sin gas se para antes de saltar. La voltereta de la captura de la web viene de rozar el tronco.

## 2026-12-20 · Juego · Polvareda: colocar la moto en el aire

- **Objetivo:** el autor pidió poder acomodar la moto durante el salto para preparar la caída.
- **Causa:** inclinar giraba a toda velocidad desde el primer toque y, al soltar, la moto seguía girando.
- **Cambios en `games/motocross/`:** un toque corrige poco y mantener acelera el giro hasta la voltereta (`lean_keys`); al soltar, la moto se queda como está; si no se toca, conserva el giro que llevaba. Una marca en el suelo enseña dónde y con qué inclinación va a caer, en verde si será limpio (`landing`, `draw_landing`). La palanca del mando ya era gradual. Textos de la portada y `README.md` al día. Sin cambios en el motor.
- **Comparación con un piloto simulado con teclas, puntería imperfecta y 0,1 o 0,2 s de reacción (4 carreras por caso):** las caídas por carrera pasan de 3,5–5,8 a 0–1,0, y los aterrizajes limpios, de 5–23 % a 38–73 %. Los tiempos de los rivales no cambian.
- **Comandos y resultados (Linux, Python 3.12.3):** batería completa: 664 pasan, 4 omitidas (31 de Polvareda). El juego exportado sigue vivo a los 5 s; web construida; `reuse lint` sin faltas en archivos del repositorio. Coste a solas en el Volcán: medianas de 0,53 ms de `update` y 2,05 ms de `draw`.
- **Pendientes:** que el autor pruebe el control nuevo; mando real; Windows a mano; tutorial.

## 2026-12-20 · Tutorial · Polvareda

- **Objetivo:** el autor pidió subir Polvareda (commit `76574ea`), su tutorial y la web al día.
- **Archivos creados:** `docs/tutorial/polvareda.md` (6 pasos), `examples/tutorial_polvareda/` (cuatro programas, `README.md` y tres imágenes copiadas del juego) y `tests/test_tutorial_polvareda.py` (7 pruebas). **Modificados:** `web/build.py` (página `docs/tutorial-polvareda/`), `web/inicio.html` («Ocho juegos completos»), `README.md`, `CHANGELOG.md`, `docs/fisica.md`, `docs/referencia-api.md`, `docs/comparacion-love.md` y `games/motocross/README.md`. Sin cambios en el motor.
- **Incidentes corregidos:** en los pasos 2 y 3 la moto salía de la pista y el programa se cerraba (ahora hay una pared en cada punta); el texto decía que la moto del paso 2 siempre vuelca, y no siempre; y `pip install … git+https` no cambiaba nada con la 0.11.0 instalada, porque `main` lleva el mismo número de versión (el tutorial usa `--force-reinstall`, probado en un entorno limpio).
- **Comandos y resultados (Linux, Python 3.12.3):** en la batería completa pasaron 670 y falló una, la prueba nueva del paso 2; corregidos la prueba y el texto, las 7 del tutorial pasan. `pypex doctor` en los cuatro pasos: sin errores. Web construida; `reuse lint` sin faltas en archivos del repositorio. En el paso 4, acelerar sin más llega el último.
- **Pendientes:** publicar la 0.12, que el tutorial necesita; que una persona lo siga desde cero; mando real; Windows a mano.

## 2026-12-20 · Corrección · Motos atascadas en Polvareda y su tutorial

- **Incidente:** la integración continua de `aa378f3` falló en Windows con Python 3.12, 3.13 y 3.14: en la prueba del paso 4 del tutorial, un rival no llegó a la meta en 45 s. En Linux no se reprodujo en 1.900 carreras con variaciones mínimas, así que depende de diferencias numéricas entre sistemas.
- **Causa probable y arreglo:** el tutorial no tenía el rescate que sí tiene el juego, para una moto encajada o colada bajo la pista. Se añade `rescue` al paso 3 en adelante, y el texto lo explica. Al probarlo apareció un fallo también del juego: al rescatar una moto encajada se montaba en el mismo sitio y se volvía a encajar sin fin. Ahora se monta 60 píxeles más adelante (`games/motocross/moto.py` y el tutorial). La prueba del paso 4, si vuelve a fallar, dice dónde estaba cada moto.
- **Archivos modificados:** `games/motocross/moto.py`, `examples/tutorial_polvareda/paso3_salto.py` y `paso4_carrera.py`, `docs/tutorial/polvareda.md`, `tests/test_polvareda.py` y `tests/test_tutorial_polvareda.py` (una prueba de rescate en cada uno).
- **Comandos y resultados (Linux, Python 3.12.3):** en la batería completa pasaron 672 y falló una, la prueba nueva del muro, porque el muro era más ancho que el avance de 60 píxeles; con un muro fino, las 8 del tutorial pasan. 400 carreras del paso 4: todas llegan. `pypex doctor` en los cuatro pasos: sin errores.
- **Pendiente:** confirmar en la integración continua de Windows.

## 2026-12-20 · Publicación · Versión 0.12.0

- **Objetivo:** el autor pidió preparar la versión. Incluye `draw(..., centered=True)` (D-074), muelles y motores (D-075), el tinte más rápido, el arreglo de destruir una unión y después su cuerpo, Polvareda y su tutorial. Ningún cambio incompatible.
- **Archivos modificados:** versión en `pyproject.toml` y `src/pypex/__init__.py`; `CHANGELOG.md`, `README.md`, `PYPI.md`, `CONTRIBUTING.md`, referencia, contrato, compatibilidad, plan y guía de cambios de 1.0, comparación con LÖVE, el tutorial de Polvareda (ya instala la 0.12 desde PyPI) y la web.
- **Orden:** `main` y su integración continua, después la etiqueta. La construcción y sus pruebas van en la entrada siguiente.
- **Sin hacer:** pasar juegos y tutoriales a `centered=True` (D-074). Los que usan `origin_x` siguen funcionando igual.

## 2026-12-20 · Publicación · 0.12.0 construida, probada y etiquetada

- **Commit y etiqueta:** `18b9275`, `v0.12.0`. La integración continua de `main` pasó (Pruebas y Web) antes de la etiqueta.
- **Paquetes en `dist/`**, construidos con `git archive` de ese commit y `pyproject-build`; `twine check` aprobado. SHA-256: wheel `586b3267b781280f4617649ad7ff332ddbc817750f5f44ecc1829f1a04a5e68e`; sdist `8fa167bdaccb7674e3ad6819fe3f968acd904cacebdb21e735a089bb5eef60bc`.
- **Entornos limpios (Linux):** Python 3.14.7 con `[export,physics]`: versión, `doctor`, Polvareda y el paso 4 de su tutorial con `--headless`, y exportación que arranca sin las variables del sistema. Python 3.10.21 sin extras: `new` y `run`, y el aviso de que falta pymunk.
- **`exportar.yml`:** los ocho juegos exportados en Linux y Windows; 16 zip en la página de la versión en GitHub.
- **Pendiente:** la subida a PyPI (la hace el autor con su token) y comprobar después las huellas; Polvareda a mano con el salto nuevo; mando real; Windows a mano (P10-08).

## 2026-12-20 · Publicación · 0.12.0 en PyPI

- **Subida:** la hizo el autor el 20/12/2026 a las 20:56 UTC.
- **Comprobado:** los SHA-256 que publica PyPI son los de `dist/`: wheel `586b3267b781…` y sdist `8fa167bdaccb…`. En un entorno limpio de Linux con Python 3.12.3, la orden del tutorial de Polvareda (`pypex-engine[physics]>=0.12`, con `uv`) instala la 0.12.0 y el paso 4 corre 120 fotogramas con `--headless`. El primer intento, recién subida, no la encontró porque el índice de PyPI aún no la mostraba; un reintento sí.
- **Pendientes:** Polvareda a mano con el salto nuevo; mando real; Windows a mano (P10-08); prueba con una persona ajena (P10-11).

## 2026-12-20 · Prueba a mano · Polvareda

- **Resultado:** el autor jugó Polvareda 0.12.0, con el salto y el control en el aire («ya probe polvareda!»), sin informar de problemas. Cierra el pendiente del tacto y la dificultad.
- **Archivos modificados:** `docs/compatibilidad.md` y `docs/plan-1.0.md`.
- **Pendientes:** mando real; Windows a mano (P10-08); prueba con una persona ajena (P10-11).

## 2026-12-20 · Motor · `group=` en `px.physics` (D-076)

- **Objetivo:** el autor pidió tres mejoras: grupos de choque, tono del sonido en tiempo real y juegos en el navegador. Esta es la primera.
- **API nueva:** `group=` en `new_circle`, `new_rectangle`, `new_polygon` y `new_edge`; las formas del mismo grupo no chocan entre sí. `shape.group` lo devuelve.
- **Archivos modificados:** `src/pypex/physics.py`, `tests/test_physics.py` (3 pruebas), `games/motocross/moto.py` y `main.py` (un mundo y una pista para todas las motos, en el grupo `"motos"`; el piloto lleva su moto en `data`), `games/motocross/README.md`, `tests/test_polvareda.py` (1 prueba), contrato, referencia, `docs/fisica.md`, decisiones, guía de cambios de 1.0 y `CHANGELOG.md`. El tutorial de Polvareda sigue con un mundo por moto, porque debe funcionar con la 0.12 de PyPI.
- **Medido a solas, Volcán con cuatro motos, tres pasadas:** la salida de una carrera baja de 76–113 ms a 26–41 ms, y la física por fotograma, de 0,50–0,68 a 0,45–0,52 ms. El dibujo salió en 3,3–3,9 ms (antes, 2,0–2,8 ms) sin cambios en ese código: variación entre tandas, sin explicar.
- **Comandos y resultados (Linux, Python 3.12.3):** batería completa: 677 pasan, 4 omitidas. Los pilotos automáticos dan los mismos tiempos de carrera. Web construida. `reuse lint` no se pudo ejecutar: la red no respondió al descargarlo.
- **Incidentes:** dos pruebas nuevas estaban mal planteadas (exigían ruedas en el suelo a una moto en plena loma, y daban la vuelta solo al chasis); el código era correcto.

## 2026-12-20 · Motor · Tono en tiempo real en los bucles (D-077)

- **Objetivo:** la segunda de las tres mejoras que pidió el autor.
- **Cambio:** con `set_looping(True)` y tono distinto de 1, la fuente suena a trozos de 0,07 s, leídos del original al tono del momento; `audio._feed()`, llamado desde `core` en cada fotograma, deja preparado el siguiente en la cola del canal. Los sonidos sueltos y los bucles a tono 1 se reproducen como antes.
- **Archivos modificados:** `src/pypex/audio.py`, `src/pypex/core.py`, contrato, referencia, decisiones, guía de cambios de 1.0 y `CHANGELOG.md`; `games/motocross/` (un solo `engine.wav` que sube de tono; se borran `engine1`, `engine3` y `engine4`, y `engine2` pasa a llamarse `engine`), el paso 5 de `docs/tutorial/polvareda.md` y los `README.md` del juego. **Creado:** `tests/test_audio_pitch_live.py` (4 pruebas, una con medio segundo de reproducción real).
- **Comprobado antes con pygame-ce 2.5.8 y el controlador ficticio de SDL:** la cola del canal avanza sola a los 70 ms; preparar un trozo cuesta 1,19 ms.
- **Comandos y resultados (Linux, Python 3.12.3):** batería completa: 681 pasan, 4 omitidas. La prueba de reproducción real falló una vez, sin dejar mensaje, al contar trozos por `id()`, que Python reutiliza; ya cuenta llamadas, y pasó 6 veces seguidas y otras 15 con la batería completa corriendo a la vez. En Polvareda, medido a solas: preparar el audio cuesta 0 ms de mediana y entre 0,8 y 1,2 ms en el percentil 95.
- **Pendiente:** oírlo. El controlador ficticio no suena; falta escuchar Polvareda con altavoces.

## 2026-12-20 · Motor · `pypex export --web` (D-078)

- **Objetivo:** la tercera de las mejoras que pidió el autor: juegos en el navegador.
- **Investigación previa, en una carpeta temporal y con Chrome sin ventana leyendo su consola por el protocolo de depuración:** pygbag 0.9.3 (MIT) lleva al navegador un pygame puro (fotograma 120 a los 22 s). Con PyPex aparecieron cuatro obstáculos, en este orden: (1) el pygame-ce de pygbag no trae las constantes de mandos de SDL y `px.gamepad` fallaba al importarse; (2) pygbag solo descarga los paquetes que ve importados en `main.py`, y sin `import pygame` cargaba un pygame a medias; (3) en el navegador `asyncio.run` vuelve en seguida y `px.run` cerraba todo antes del primer fotograma; (4) `px.save` importa `safe_name` de `_export`, y sin ese archivo pygbag lo buscaba en PyPI. Además, pygbag trae pymunk 6.4 y la página se cuelga al cargarlo («memory access out of bounds»): la física queda fuera.
- **Cambios:** `src/pypex/core.py` (la partida es un generador de fotogramas: en el escritorio se recorre de seguido y en el navegador con `asyncio`, cediendo en cada uno); `src/pypex/gamepad.py` (sin soporte de mandos, ninguno conectado); `src/pypex/_export.py` (`prepare_web`, `export_web`, avisos web); `src/pypex/cli.py` (`--web`); `pyproject.toml` (extra `web = ["pygbag==0.9.3"]`). **Creados:** `src/pypex/_licencias/LICENSE.pygbag-MIT.txt` (del paquete pygbag 0.9.3) y `tests/test_export_web.py` (9 pruebas: carpeta preparada, imports del motor completos, física rechazada, sin pygbag, avisos, orden, bucle del navegador simulado y mandos ausentes). **Documentación:** «Publica tu juego» (sección «En el navegador»), referencia, contrato, decisiones, guía de cambios de 1.0, comparación con LÖVE, plan de 1.0 y `CHANGELOG.md`.
- **Comprobado de punta a punta (Linux, Chrome sin ventana):** `python -m pypex export --web games/invaders` crea `Invasores de PyPex-web/` y su zip con `index.html` en la raíz; la página pinta el juego a los 21 s de abrirla (incluida la descarga de Python y pygame-ce) y, tras pulsar Enter, empieza la partida (captura revisada). Con el exportador provisional de la investigación, Invasores y The Blood Hunt van a 60 FPS medidos a solas; The Blood Hunt, en su portada, sin jugar. `px.save` escribe y lee dentro de la página.
- **Comandos y resultados:** batería completa: 690 pasan, 4 omitidas. Web construida. `reuse lint`: sin faltas en archivos del repositorio. `pyflakes`: limpio en lo tocado.
- **Pendientes:** el sonido no se ha oído (Chrome sin ventana y controlador ficticio); guardar entre visitas sin comprobar (lo más probable es que se pierda); otros navegadores y Windows; itch.io de verdad; la integración continua no construye la versión web (necesita red y navegador).

## 2026-12-20 · Investigación · Física en el navegador

- **Objetivo:** el autor probó el motor con tono y la exportación web («lo probé y sí funcionó») y le preocupa que la física no funcione en el navegador.
- **Pruebas en Chrome sin ventana, con un programa mínimo de pymunk sin PyPex (espacio, suelo, bola y aviso de choques):** con pygbag 0.9.3 (pymunk 6.4.0, el único en su índice) se cuelga en `pygame.display.set_mode`, también si pymunk se importa después de abrir la ventana: basta con que pygbag cargue pymunk y cffi. Con pygbag 0.9.2 y 0.9.1, la ventana se abre y se cuelga en `import pymunk`. Un pygame puro, en cambio, funciona.
- **Conclusión:** la física en el navegador está bloqueada por pygbag, no por PyPex ni por la versión de pymunk que usa PyPex. `pypex export --web` sigue negándose con los juegos que usan física; el mensaje y la guía lo explican sin culpar a la versión de pymunk.
- **Archivos modificados:** `docs/compatibilidad.md` (sección «Sin publicar», con lo que probó el autor), `docs/publica-tu-juego.md` y el mensaje de `src/pypex/_export.py`.
- **Pendiente:** contárselo al proyecto pygbag, si el autor quiere; la alternativa, una física propia en Python puro para el navegador, sería grande y lenta.
- **Decisión del autor (20/12/2026):** esperar a una versión nueva de pygbag, sin abrir incidencia por ahora. Anotado en `docs/plan-1.0.md` («Para más adelante»).

## 2026-12-20 · Motor · `px.input`, acciones de entrada (D-079, en curso)

- **Objetivo:** primera de tres tareas pedidas por el autor («vamos con 2 4 1»): acciones de entrada, detalles pequeños y publicar la 0.13.
- **Hecho:** `src/pypex/input.py` (`bind`, `unbind`, `get_bindings`, `clear`, `is_down`, `get_value`, `get_axis`; controles `"space"`, `"mouse:1"`, `"pad:a"`, `"pad2:a"`, `"pad:leftx+"`, `"pad:triggerright"`; una palanca cuenta como pulsada desde la mitad), avisos `actionpressed(action)` y `actionreleased(action)` para el juego y la escena (primero los que se sueltan), conectados en `core.py`; `_hints.py` y `__init__.py`. **Creado:** `tests/test_input.py` (8 pruebas).
- **Comandos y resultados (Linux, Python 3.12.3):** pruebas de `px.input`: 8 pasan. Batería completa: ver el resultado en la respuesta de esta sesión.
- **Pendiente:** documentarlo (contrato, referencia, decisión D-079, CHANGELOG); pasar Luciérnaga y Polvareda a acciones; los detalles pequeños (raycast que ignore un grupo, cursores, vsync); publicar la 0.13. Nada de esto tiene commit todavía, tampoco las notas de la física en el navegador.

## 2026-12-20 · D-079, D-080 y D-081 · Preparación de 0.13 sin exportación web

- **Objetivo:** cerrar las acciones de entrada y los detalles de escritorio, y preparar la 0.13. El autor precisó que la exportación al navegador queda aplazada; D-081 sustituye a D-078.
- **Archivos creados:** `src/pypex/input.py`, `tests/test_input.py` (de la sesión anterior, ahora documentados y comprobados). **Modificados:** `src/pypex/__init__.py`, `_hints.py`, `core.py`, `mouse.py`, `physics.py`, `gamepad.py`, `cli.py`, `_export.py`; `games/pinball/main.py`, `games/motocross/main.py`; `tests/test_luciernaga.py`, `test_mouse.py`, `test_physics.py`; `pyproject.toml`, `README.md`, `PYPI.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/contrato-api.md`, `referencia-api.md`, `cambios-1.0.md`, `comparacion-love.md`, `compatibilidad.md`, `plan-1.0.md`, `publica-tu-juego.md`, `tutorial/luciernaga.md`, `tutorial/polvareda.md`, `decisiones/README.md` y esta bitácora. **Eliminados:** `tests/test_export_web.py`, `src/pypex/_licencias/LICENSE.pygbag-MIT.txt`.
- **Contrato:** D-079 acepta `px.input` y sus avisos; Luciérnaga y Polvareda lo usan. D-080 añade `raycast(..., ignore_group=)` y `px.mouse.set_cursor`; `vsync` sigue pendiente porque el controlador de vídeo ficticio se bloqueó al probarlo con `SCALED`. D-081 retira de 0.13 `pypex export --web`, el extra `[web]` y sus instrucciones de uso; la investigación histórica permanece anotada.
- **Comandos y resultados (Linux, Python 3.12.3, pygame-ce 2.5.8):** `python -m pytest -q`: primera pasada con 2 fallos y 16 errores (fixture y tutorial de Luciérnaga aún apuntaban a `pressed`; una prueba de audio detectó un corte aislado). Corregidos fixture y tutorial, la prueba de audio pasó al repetirla; segunda batería completa: 691 pasan y 4 se omiten (695 recogidas). `git diff --check`: sin errores. `python -m build --no-isolation`: wheel y sdist 0.13.0 construidos; `twine check --strict`: ambos pasan. Instalación del wheel en entorno temporal: importa `pypex` 0.13.0 y `pypex.input` desde el wheel, con pygame-ce reutilizado del entorno de desarrollo. `python web/build.py /tmp/pypex-013-site`: genera la documentación. `reuse lint`: los únicos nueve archivos sin licencia son `course_videogame/` y `course_videogame.zip`, previos y sin seguimiento; se dejan fuera de la versión.
- **Pendientes:** integración continua en Windows, jugar en Windows real, prueba de una persona externa, comprobar cursores en una ventana real, y publicar wheel y sdist en PyPI con las huellas verificadas. Sin commit ni etiqueta al escribir esta entrada.

## 2026-12-20 · Publicación 0.13 · GitHub terminado, PyPI pendiente de credenciales

- **Objetivo:** cerrar la publicación de 0.13 sin la exportación web, según D-081. Archivos modificados: `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md` y esta bitácora para reflejar el estado real; el código de la versión está en el commit `ae827e7` (con `Signed-off-by`) y la etiqueta anotada `v0.13.0`.
- **Verificación:** la integración continua del commit `ae827e7` terminó bien: «Pruebas» en Linux y Windows con Python 3.10 a 3.14, exportación en ambos sistemas, paquete y licencias; «Web» de documentación, también bien. `git archive v0.13.0` en una carpeta temporal, seguido de `python -m build --no-isolation` y `twine check --strict`: wheel y sdist construidos y válidos. Sus SHA-256 coinciden con la construcción anterior del árbol de trabajo: wheel `2639d4291d102f12cfa6dade9756a6e1f64aa8cf9328bba55ecde7c06ad25c2c`, sdist `ff2e082b3f52589c10fcea16077bf775c91ce1857bef53487327454bfa101d9e`.
- **Incidente:** `twine upload --non-interactive` no publicó nada: «Credential not found for API token». En el entorno aislado, el primer intento falló antes por DNS; al repetirlo con acceso a la red llegó a PyPI y confirmó la falta de credencial. No se leyó ni se pidió ningún token. Los artefactos exactos están en `/tmp/pypex-013-release-dist/` para que el autor los suba con su sesión de PyPI.
- **Pendiente:** subida a PyPI y comparación de SHA-256 publicados; jugar el exportado en Windows real, prueba externa y cursor del sistema en una ventana real. La exportación de los ocho juegos para GitHub se inició con la etiqueta y debe verificarse al terminar.

## 2026-12-20 · Publicación 0.13 · Juegos adjuntos y paquetes listos para PyPI

- **Objetivo y archivos:** verificar el resultado de la etiqueta `v0.13.0` y dejar los paquetes a mano del autor. Modificado solo `docs/bitacora.md`; wheel y sdist copiados a `dist/` (ignorada por Git), con las mismas huellas registradas arriba.
- **Comprobación:** la ejecución «Exportar juegos de una versión» de GitHub Actions terminó bien: exportación en Ubuntu y Windows y paso «Adjuntar a la versión» aprobados. `gh release view v0.13.0` confirmó 16 archivos zip, uno por cada uno de los ocho juegos en Linux y Windows. La página es `https://github.com/epimient/pypex/releases/tag/v0.13.0`.
- **Pendiente:** solo la subida de wheel y sdist a PyPI con el token del autor, y las pruebas manuales ya indicadas. No se incluyó la exportación web (D-081).

## 2026-12-20 · Publicación 0.13 · Verificación en PyPI

- **Objetivo:** comprobar la subida que hizo el autor. Archivos modificados: `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/compatibilidad.md`, `docs/plan-1.0.md` y esta entrada; sin cambio de código ni API. Se aplica D-081: la exportación web sigue fuera.
- **Comandos y resultado (Linux):** consulta de `https://pypi.org/pypi/pypex-engine/0.13.0/json` con `curl`; la respuesta informa versión `0.13.0` y dos archivos subidos el 20/12/2026 a las 23:58:57 y 23:59:00 UTC. Comparación con `sha256sum` de `dist/`: wheel `2639d4291d102f12cfa6dade9756a6e1f64aa8cf9328bba55ecde7c06ad25c2c` y sdist `ff2e082b3f52589c10fcea16077bf775c91ce1857bef53487327454bfa101d9e`; ambas huellas coinciden exactamente con PyPI y con la construcción de la etiqueta `v0.13.0`.
- **Incidente:** la consulta desde la red aislada falló por DNS; con acceso a la red respondió correctamente. No hubo que volver a subir archivos ni usar credenciales.
- **Pendientes:** jugar un exportado en Windows real, prueba con una persona ajena y cursor del sistema en ventana real. No se comprobó una instalación limpia desde el índice tras la subida; las huellas verifican los artefactos publicados.

## 2026-12-20 · Publicación 0.13 · Instalación limpia desde PyPI

- **Objetivo:** comprobar la instalación publicada, a petición del autor. Archivo modificado: solo esta bitácora. Sin cambios de API ni de código; se mantiene D-081 (sin exportación web).
- **Comandos y resultados (Linux, Python 3.12.3):** `python3 -m venv /tmp/pypex-013-pypi-clean`; desde `/tmp`, `python -m pip install --no-cache-dir --index-url https://pypi.org/simple pypex-engine==0.13.0` instaló el wheel publicado y `pygame-ce 2.5.8`. `import pypex` informó `0.13.0` y `pypex.__file__` dentro de ese entorno, no del repositorio; `pypex.input` también salió del paquete instalado. `pypex version` confirmó 0.13.0, pygame-ce 2.5.8 y SDL 2.32.10. `pypex new pypex-013-smoke` creó el juego; `pypex run pypex-013-smoke --headless --frames 120` terminó sin errores. Con `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy`, `pypex doctor pypex-013-smoke` arrancó y dibujó 60 fotogramas sin errores; los dos avisos fueron PATH sin activar y pantalla ficticia.
- **Incidentes:** la red aislada impidió resolver PyPI; el mismo comando con acceso a la red descargó las dependencias. El primer `doctor`, sin controladores SDL ficticios, se quedó esperando al audio del sistema y se interrumpió; al fijar ambos controladores terminó bien. No se modificó el entorno ni la entrega fuera de `/tmp`.
- **Pendientes:** prueba manual con ventana y sonido reales en Linux, jugar un exportado en Windows real y prueba externa para la 1.0.

## 2026-12-20 · Web pública · Portada al día con PyPex 0.13

- **Objetivo:** comprobar si la web mostraba las capacidades recientes y completar su portada. Archivos modificados: `web/inicio.html` y esta entrada. Sin cambios de API; se mantiene D-081: la exportación web sigue aplazada.
- **Verificación previa:** la portada pública ya mostraba `v0.13.0` y el comando de instalación de 0.13; la referencia y el contrato públicos contenían `px.input`, `set_cursor` y `raycast(..., ignore_group=)`. Faltaban `px.input` y `px.physics` en la lista de módulos de la portada, y los textos de ratón y audio no mencionaban cursores ni el tono de bucles.
- **Cambio:** se añadieron enlaces a la referencia de `px.input` y `px.physics`, y se actualizaron las descripciones de `px.mouse` y `px.audio`. No se añadió `pypex export --web`.
- **Comandos y resultados (Linux):** `python web/build.py /tmp/pypex-013-home-check` generó la web; `rg` en su `index.html` encontró los cuatro textos y sus enlaces, `pypex-engine-0.13.0` y ninguna mención a `--web` o pygbag. `git diff --check` pasó. La primera construcción local no pudo instalar las dependencias por el DNS del entorno aislado; con acceso a la red terminó correctamente.
- **Pendiente:** comprobar la portada pública después de que termine GitHub Pages con este cambio.

## 2026-12-20 · Web pública · Despliegue de la portada 0.13 comprobado

- **Objetivo:** cerrar la comprobación pendiente de la entrada anterior. Archivo modificado: solo esta bitácora; sin cambio de API ni del contenido de la portada.
- **Comandos y resultado:** commit `341b1d8` publicado en `main`; la ejecución «Web» de GitHub Actions terminó con éxito. Una consulta de `https://epimient.github.io/pypex/` después del despliegue confirmó en el HTML público `pypex-engine-0.13.0`, enlaces a `px.input` y `px.physics`, cursores del sistema, bucles que cambian de tono y rayos que ignoran un grupo. La portada no anuncia `pypex export --web` ni pygbag (D-081).
- **Pendiente:** ninguna comprobación adicional de contenido de la portada; la revisión visual manual en distintos tamaños no formó parte de esta corrección textual.

## 2026-12-20 · Curso · Lección 1 de Pong desde cero y pasos ejecutables

- **Objetivo:** reescribir `course_videogame/lecture_0_pong_pypex.md` como Lección 1 para principiantes («¿Qué es un videojuego? Haz Pong con PyPex») y separar el código en hitos ejecutables, manteniendo `pong/main.py` como único juego final.
- **Archivos creados:** `course_videogame/pasos/paso01_hola.py`, `paso02_paleta.py`, `paso03_dos_paletas.py`, `paso04_cancha.py`, `paso05_pelota.py`, `paso06_choques.py`, `paso07_puntos.py` y `paso08_sonido.py`. **Modificados:** `course_videogame/lecture_0_pong_pypex.md` y esta bitácora. **Sin tocar:** `course_videogame/pong/main.py`, `pong/sounds/`, `ej1.py`, `lecture_0_pong.md`, `src/pypex/` y la documentación del motor. Sin cambios de API ni decisiones.
- **Contenido de la lección:** 14 secciones más anexo para quien venga de LÖVE/Lua. Empieza explicando qué es un videojuego y el bucle leer → actualizar → dibujar, repasa en breve Python y avanza por hitos (Hola Pong, paleta con `dt`, dos jugadores, cancha y estados, pelota y saque, choques AABB, puntuación y victoria, sonido, acabado, depuración, ejercicios con solución y tarea de IA) hasta el mapa de módulos y tutoriales posteriores. Se actualizó la información de ventana: `px.window.set_scale` existe desde 0.8 y la ventana mantiene la resolución del juego; se corrigió el texto desactualizado que decía que PyPex no ampliaba la ventana. El guion original de Harvard queda como transcripción de referencia.
- **Comandos y resultados (Linux, Python 3.12.3, PyPex 0.13.0, pygame-ce 2.5.8, SDL 2.32.10):**
  - `python -m pypex run course_videogame/pasos/paso0N_*.py --headless --frames 60 --screenshot /tmp/pypex-curso/paso0N_*.png`: los 8 pasos terminaron con código 0; se revisaron visualmente las capturas de los pasos 1, 4 y 8 (texto centrado, cancha y marcador, FPS y pelota).
  - Comprobación de lógica con un módulo `pypex` simulado: límites de paletas, transiciones de estado, rebote en paletas y paredes, puntos, victoria, reinicio, llamadas de sonido y F11 alternando pantalla completa: «Lógica de los 8 pasos: OK».
  - `python -m pypex run course_videogame/pong --headless --frames 60 --screenshot /tmp/pypex-curso/pong_final.png`: código 0. `python -m pypex doctor course_videogame/pong`: «todo bien» (incluye arranque y dibujo de 60 fotogramas).
  - `py_compile` de los 8 pasos y `pong/main.py`: correcto. Los 35 nombres `px.*` citados en la lección existen en PyPex 0.13.0; los enlaces locales relativos de la lección apuntan a archivos existentes.
  - `python -m pytest -o addopts=""`: 691 pasan, 4 se omiten (el `-q` duplicado de `pyproject.toml` oculta el resumen, pero la ejecución por defecto también sale con código 0).
- **Incidentes:** ninguno en la ejecución de los pasos. Se corrigieron tres puntos de redacción tras revisar la lección: referencia al paso de Enter, restauración del color blanco antes de los FPS en una solución de ejercicio y la explicación de la pausa.
- **Pendientes:** probar el juego a mano con ventana y sonido reales, ejecutar la solución del ejercicio de pausa y la tarea de IA, y comprobar Windows/HiDPI. `course_videogame/` sigue sin seguimiento en Git y fuera de REUSE, como el resto del curso; no se incluyó en el repositorio. Sin commits.

## 2026-12-20 · Curso · Guía completa y detallada de Pong con PyPex

- **Objetivo:** pedido del autor: crear un markdown completo donde estén todas las explicaciones de la clase, «detallado, explicado para dummies sin restar profundidad».
- **Archivos creados:** `course_videogame/guia_completa_pong_pypex.md` (3832 líneas, 16 secciones más anexo de LÖVE/Lua e índice con enlaces). **Modificados:** `course_videogame/lecture_0_pong_pypex.md` (solo un enlace en la introducción a la guía) y esta bitácora. **Sin tocar:** `pong/main.py`, `pasos/`, `pong/sounds/`, `ej1.py`, `lecture_0_pong.md`, `src/pypex/` ni la documentación del motor. Sin cambios de API ni decisiones.
- **Contenido:** qué es un videojuego; instalación, comandos y forma de trabajo; repaso de Python para leer el Pong (incluida la regla de `global` frente a claves de diccionario); ventana y «Hola Pong»; bucle y `dt`; entrada con `is_down`/`keypressed`, dos paletas y función reutilizable; cancha, fuentes, marcador y máquina de estados; pelota, saque y azar con semilla; colisiones AABB y recolocación; puntos, victoria y reinicio; sonido, FPS, ventana (`set_scale`, pantalla completa) y pruebas sin ventana; código final bloque a bloque; depuración (traceback, errores típicos, receta); ejercicios con soluciones (incluida pausa con `P` y tarea de IA para la paleta derecha); glosario; comprobación final, qué viene después; anexo de equivalencias con LÖVE/Lua.
- **Verificación (Linux, Python 3.12.3, PyPex 0.13.0):** los 22 enlaces relativos locales de la guía y el nuevo enlace de la lección apuntan a archivos existentes; bloques de código con vallas equilibrados en ambos documentos; `python -m pypex run course_videogame/pong --headless --frames 60 --screenshot /tmp/opencode/guia_pong.png` terminó con código 0; `python -m pypex doctor course_videogame/pong`: «todo bien». Las soluciones de pausa y de IA de la tarea se ejecutaron con un `pypex` simulado (sin ventana): la pausa congela pelota y paletas solo en `"play"` y se reanuda, la IA calcula el objetivo vertical con zona muerta, respeta `AI_SPEED * dt`, no se sale de `[0, 660]` y sostiene una partida; «pause solution OK» / «AI solution OK». `git diff --check` sin errores.
- **Incidentes:** ninguno en la verificación. La guía se redactó por secciones para no superar el límite de salida; los fragmentos del código final se comprobaron contra `pong/main.py`.
- **Pendientes:** leer la guía entera con ventana y sonido reales, probar a mano las soluciones de pausa/IA y la pantalla completa, y comprobar Windows. `course_videogame/` sigue sin seguimiento en Git y fuera de REUSE, como el resto del curso; no se incluyó en el repositorio. Sin commits.

## 2026-12-20 · Curso · Diagramas Mermaid en la guía de Pong

- **Objetivo:** a petición del autor («¿usaste gráficos mermaid? sería bueno por si son necesarios»), sustituir los diagramas ASCII de la guía por diagramas Mermaid donde aportan claridad.
- **Archivos modificados:** `course_videogame/guia_completa_pong_pypex.md` y esta bitácora. Sin cambios de código, API ni decisiones.
- **Cambios:** cuatro diagramas `mermaid`: (1) bucle de juego en la sección 1 (sustituye el diagrama ASCII del bucle); (2) máquina de estados `start`/`serve`/`play`/`done` en la sección 10 (sustituye el ASCII de transiciones); (3) orden de `update(dt)` en un fotograma de `play` en la sección 10; (4) mapa de llamadas y servicios de `pong/main.py` en la sección 12. Se usan etiquetas entre comillas, `&lt;=`/`&gt;=` en lugar de `<`/`>` dentro de etiquetas y nodos con identificadores sin palabras reservadas.
- **Verificación:** la guía tiene 4 bloques `mermaid` y 216 vallas equilibradas (3888 líneas); los 22 enlaces locales siguen existiendo; `git diff --check` sin errores. No se renderizaron con `mmdc` (no está instalado en el entorno).
- **Pendientes:** revisar el renderizado visual de los cuatro diagramas en GitHub o un visor con Mermaid; el resto de pendientes de la guía no cambia. `course_videogame/` sigue sin seguimiento en Git. Sin commits.

## 2026-12-20 · Documentación · Sugerencias de mejora sobre POO

- **Objetivo:** pedido del autor: dejar en `docs/` un documento de sugerencias sobre el uso de POO en PyPex, sin tocar código ni decisiones todavía.
- **Archivos creados:** `docs/sugerencias-poo.md`. **Modificados:** solo esta bitácora. **Sin tocar:** `src/pypex/`, pruebas, ejemplos, contrato, decisiones ni el curso.
- **Contenido:** punto de partida (Python admite POO; el motor no impone clases, D-022); qué se puede usar hoy y ejemplo de juego y escena como instancia; hallazgos H1–H5 (falta de guía y ejemplo, raíz de recursos con `game=instancia`, escenas recordadas por `id()`, `pypex doctor` con métodos de clase y herencia sobre clases del motor); propuestas priorizadas (guía y ejemplo, raíz de recursos, identidad de escenas, doctor y lección opcional del curso); descartado añadir `Entity`/`Scene` obligatorias.
- **Contrato y decisiones:** sin cambios. El documento es solo de propuestas y lo indica en su encabezado.
- **Comandos y resultado:** `git diff --check` sin errores; no se ejecutaron pruebas porque no se modificó código. No se comprobó el renderizado en la web.
- **Pendientes:** decidir ubicación de la guía, ejemplo y qué propuestas se implementan; crear la guía, los arreglos y sus pruebas cuando el autor lo apruebe. Sin commits.

## 2026-12-20 · Herramientas · Mermaid CLI instalado y diagramas renderizados

- **Objetivo:** a petición del autor («instálalo», y después «globalmente»), instalar `mmdc` (Mermaid CLI) para validar los diagramas de la guía.
- **Instalación:** `npm install -g @mermaid-js/mermaid-cli` (Node v24.20.0, `mmdc` 12.2.0 en `/home/eddy/.nvm/versions/node/v24.20.0/bin/mmdc`). También quedó una instalación previa en `/tmp/opencode/mermaid`. No se modificó el repositorio ni sus dependencias; solo esta bitácora.
- **Comandos y resultado:** se extrajeron los 4 bloques `mermaid` de `course_videogame/guia_completa_pong_pypex.md` y se renderizaron con `mmdc -i dN.mmd -o dN.svg` y `-o dN.png -b white -s 2`: los 4 salieron con código 0; se revisaron las 4 imágenes (bucle de juego, máquina de estados, orden de `update(dt)` y mapa de llamadas) y se ven completas y legibles. `git diff --check` sin errores.
- **Pendientes:** ninguno de renderizado de estos diagramas; siguen los pendientes manuales de la guía (ventana y sonido reales, Windows). Sin commits.

## 2026-12-21 · Curso · Revisión y correcciones de la lección 1 de Pong

- **Objetivo:** revisar la lección 1 a petición del autor y corregir lo encontrado. **Veredicto de la revisión:** aceptada con observaciones, corregidas en esta entrada.
- **Archivos modificados:** en `course_videogame/lesson_1/`, `lecture_0_pong_pypex.md`, `guia_completa_pong_pypex.md`, `pong/main.py` y `pasos/paso01_hola.py`, `paso05_pelota.py`, `paso06_choques.py`, `paso07_puntos.py` y `paso08_sonido.py`; y esta bitácora. Sin cambios en el motor, la API ni las decisiones.
- **Rutas:** al mover el curso a `lesson_1/` habían quedado rotos los enlaces a `docs/` y viejas las rutas de los comandos. También el enlace de la guía a su anexo.
- **Juego:** `MAX_BALL_SPEED = 1200` limita `dx` (desde el paso 6), porque con un 3 % más por golpe la pelota acababa atravesando la paleta. El punto por la izquierda se anota al salir la pelota entera (`x < -BALL_SIZE`), igual que por la derecha.
- **Textos:** efecto de no usar `dt` (el doble, no 60 veces), paso en que aparece `"done"` (7), caja de la pelota, número de cambios de la solución de pausa, sentido del rebote en la paleta izquierda, límite de atravesar objetos y mención a `px.MAX_DT`, que no es pública.
- **Comprobaciones (Linux):** los 8 pasos y el juego final terminan con código 0 en 60 fotogramas sin ventana; `pypex doctor` sin errores; ningún enlace local roto; el listado de la guía coincide con `pong/main.py`; el diagrama modificado se genera con `mmdc`. Simulación de 200 peloteos a 60 FPS: antes la pelota atravesaba la paleta tras unos 72 golpes; ahora ninguno falla en 400. A 30 y 20 FPS todavía puede ocurrir (desde 32 y 20 golpes), y la guía lo advierte.
- **Pendientes:** partida a mano con ventana y sonido; licencia de la transcripción `lecture_0_pong.md` y origen de los WAV antes de publicar el curso; H2, H3 y H4 de `docs/sugerencias-poo.md`, reproducidos pero sin corregir. Sin commits.

## 2026-12-21 · Motor · Juegos y escenas hechos con clases (H2, H3 y H4)

- **Objetivo:** corregir, a petición del autor, los tres fallos de `docs/sugerencias-poo.md`. Sin firmas nuevas; el contrato precisa dónde se buscan los recursos y que se conservan las escenas usadas.
- **Archivos modificados:** `src/pypex/scene.py`, `core.py` y `_doctor.py`; `tests/test_scene.py`, `test_run.py` y `test_cli.py`; `docs/contrato-api.md`, `docs/referencia-api.md`, `docs/sugerencias-poo.md`, `CHANGELOG.md` y esta bitácora.
- **H3:** `px.scene` guarda la escena junto a su `id()`, así Python no puede dar ese número a otra. Coste: cada escena usada sigue en memoria hasta que termina `run`.
- **H2:** con `game=objeto`, los recursos se buscan en la carpeta del archivo de su clase. `root=` sigue mandando; diccionarios y `SimpleNamespace` no cambian.
- **H4:** con `game=`, `pypex doctor` dice «las del objeto indicado en game=». No analiza los métodos: la prueba de arranque ya detecta parámetros incorrectos.
- **Comprobaciones (Linux, Python 3.12.3):** las tres pruebas de los fallos no pasaban antes del arreglo y ahora sí; una cuarta protege `SimpleNamespace`. Suite completa: 695 pasan y 4 se omiten. El juego menú → partida → menú, que se caía, termina con código 0; 20 escenas creadas, 20 `load()`. `pyflakes` solo señala tres importaciones sin usar en pruebas que no se han tocado.
- **Pendientes:** Windows (integración continua) y decidir la versión; el contrato y el registro suponen 0.13.1. Sin commits.

## 2026-12-21 · Juegos · Interfaz de los ocho juegos de ejemplo

- **Objetivo:** mejorar, a petición del autor, las interfaces de `games/` con la guía `pypex-ux-ui`, sin tocar reglas, equilibrio, guardado ni API pública.
- **Método:** capturas de cada pantalla de los ocho juegos antes y después, llevando cada uno a portada, partida, pausa y resultado sin ventana.
- **Hallazgos principales:** en Invasores, Brinco, Derribo y Luciérnaga `Escape` cerraba el juego en plena partida, y en Polvareda abandonaba la carrera; The Blood Hunt no mostraba sus controles en ninguna pantalla y escribía avisos en un rojo casi ilegible (contraste 2,3:1); el marcador de Polvareda tenía 1,6:1 sobre el cielo; los menús de Fortín no se podían usar con teclado; las ayudas de los menús de Noche de titanes se solapaban.
- **Cambios comunes:** pausa con `Escape` o `Start` en los cinco juegos que no tenían (seguir, empezar de nuevo o volver al inicio); `Escape` solo cierra el juego en la portada; tabla de controles de teclado y mando en la portada y en la pausa; marcadores con fondo propio.
- **The Blood Hunt:** controles al elegir mapa y en la pausa; Opciones desde la pausa sin perder la cacería; pregunta con «No» marcado antes de reiniciar o abandonar; salud crítica con texto y borde (sin latido si se quitan los destellos); marca de lo que cuesta esquivar; `RT`/`LT` al apuntar con mando; Salón con columnas alineadas y pestañas; color `EMBER` para los textos (6,6:1).
- **Los demás:** Polvareda, puesto grande, meta en la línea de progreso y tu moto con borde blanco; Luciérnaga, barra de fuerza e indicación al lanzar, y cifras con separador de miles; Fortín, borde dorado en la torre elegida, alcance y precio de venta al pasar por una torre propia, y `Escape` en el resultado vuelve al inicio en vez de cerrar; Derribo, piedras dibujadas y `R` a la vista; Invasores y Brinco, vidas dibujadas; Noche de titanes, paneles a la medida e indicaciones según sean uno o dos jugadores.
- **Archivos:** `games/*/` (código y README), `docs/tutorial/README.md`, `docs/tutorial/brinco.md`, `docs/diseno-space-invaders.md`, `docs/diseno-plataformas.md`, `docs/diseno-defensa.md`, `CHANGELOG.md`, `web/img/*.png`, `tests/test_blood.py`, `tests/test_pausa_juegos.py` (nuevo) y esta bitácora.
- **Comprobaciones (Linux, Python 3.12.3, sin ventana):** suite completa, 702 pasan y 4 se omiten; las pruebas nuevas verifican que la pausa congela y sigue en los cinco juegos, que `Escape` solo cierra desde la portada, la confirmación de The Blood Hunt y los menús de Fortín con teclado. `pypex doctor` sin errores en los ocho. `pyflakes` solo señala las tres importaciones ya conocidas. `reuse lint` solo señala archivos del autor sin seguimiento. Los tutoriales siguen coincidiendo con el código.
- **Pendientes:** jugar a mano con ventana, sonido y mando reales (las capturas no son una prueba de juego); Windows, en la integración continua. La integración continua del commit anterior, `550fa92`, pasó en Linux y Windows. Sin commits.

## 2026-12-21 · Motor y web · PyPex para agentes de IA (D-082)

- **Objetivo:** a petición del autor, un apartado de IA en la web con todo lo que el motor ofrece a un agente, las skills publicadas y un servidor MCP.
- **Creado:** `src/pypex/_mcp.py` (`pypex mcp`), `src/pypex/plantilla/AGENTS.md`, `docs/ia.md`, `skills/pypex/`, `skills/pypex-ux-ui/` (contenido del zip del autor, sin cambios), `tests/test_mcp.py`, `tests/test_skills.py`.
- **Modificado:** `src/pypex/cli.py`, README de la plantilla, `web/build.py` (grupo IA, `llms.txt`, `llms-full.txt`, páginas en Markdown y skills en `.zip`), `web/inicio.html`, `web/plantilla.html`, `web/estilos.css`, `REUSE.toml`, `README.md`, `CHANGELOG.md`, contrato, referencia, inicio rápido, licencia, decisiones y `tests/test_cli.py`.
- **Contrato:** D-082. Orden nueva y un archivo más en `pypex new`, desde 0.14. La API del juego no cambia.
- **Incidentes:** la versión 2026-07-28 de MCP eliminó el saludo `initialize`; el servidor atiende esa versión y las anteriores. `api` no mostraba los objetos de `px.physics` ni las funciones del juego: corregido y con prueba. El sexto botón de la barra web desbordaba por debajo de 380 px y entre 860 y 1000 px: corregido.
- **Comprobaciones (Linux, Python 3.12.3):** suite completa, 719 pasan y 4 se omiten. El SDK oficial de MCP para Python (2.4.0) conecta y usa `new`, `doctor`, `run` con captura y `api`, y recibe el rechazo de una carpeta exterior. Web construida sin enlaces rotos y revisada en capturas de escritorio y móvil. `reuse lint` y `pyflakes` sin avisos nuevos. El paquete construido incluye `_mcp.py` y `AGENTS.md`.
- **Pendientes:** usarlo desde Claude Code, Codex, OpenCode, Cline y Antigravity (las órdenes se comprobaron solo con su ayuda, y Antigravity con su archivo de configuración); el SDK conectó con `initialize`, y la versión 2026-07-28 se probó solo con mensajes propios; Windows, en la integración continua; confirmar la licencia de las skills. Al publicar la 0.14: versión, `PYPI.md` y la salida de `pypex new` en `web/inicio.html`, y quitar los avisos de «en preparación» de la portada y de `docs/ia.md`.

## 2026-12-21 · Motor · Teclas simuladas en `pypex run` (D-083) y skill de auditoría

- **Objetivo:** a petición del autor, que una prueba o un agente puedan jugar sin ventana pulsando teclas, y una guía repetible para auditar el motor.
- **Publicación anterior:** los commits `6256ebd` y `60ac36c` se subieron a `main`. La web se desplegó y la página de IA, `llms.txt`, `llms-full.txt` y los dos `.zip` responden 200. La integración continua pasó en Linux y Windows, incluido `tests/test_mcp.py`. En Windows, `test_audio_pitch_live.py` falló una vez por tiempo y pasó al repetirse. El autor aceptó las licencias de las skills al pedir la subida.
- **Modificado:** `src/pypex/cli.py` (`--press`, también con `--watch`), `core.py` (añade los eventos al principio del fotograma), `_mcp.py` (`keys` en `run`, hasta 200, pasadas como `--press=…` para que no se lean como opciones), `tests/test_cli.py`, `tests/test_mcp.py`, contrato, referencia, `docs/ia.md`, `skills/pypex/SKILL.md`, `src/pypex/plantilla/AGENTS.md`, decisiones, `CHANGELOG.md` y `REUSE.toml`.
- **Creado:** `.agents/skills/auditar-pypex/SKILL.md` y el enlace `.claude/skills/auditar-pypex` (para Claude Code); no va en `skills/` porque la web publica todo lo que hay allí. Licencia CC BY 4.0, como `docs/`.
- **Contrato:** D-083; opción nueva de la orden desde 0.14. La API del juego no cambia.
- **Comprobaciones (Linux, Python 3.12.3):** suite completa, 729 pasan y 4 se omiten. Las pruebas nuevas comprueban el orden exacto de pulsar, mantener y soltar por fotograma, los cinco errores de formato y, en el MCP, que una tecla «--version» llega como tecla y no como opción. Noche de titanes con `--press return@5 --press right@40+100` llega a la selección de titán y elige el segundo. `pyflakes` muestra solo las tres importaciones conocidas, `reuse lint` solo señala archivos del autor sin seguimiento y la web se construye sin enlaces rotos.
- **Pendientes:** el enlace simbólico de `.claude/skills` puede llegar como archivo de texto en Windows sin modo desarrollador; Windows, en la integración continua. Sin commits.

## 2026-12-21 · Revisión · Primera auditoría del motor

- **Objetivo:** a petición del autor, auditar el motor con la skill nueva `auditar-pypex`. Informe completo en `docs/auditorias/2026-12-21.md`.
- **Creado:** `docs/auditorias/2026-12-21.md` y esta entrada. No se corrigió nada: la skill deja los arreglos para tareas aparte.
- **Comprobaciones (Linux, Python 3.12.3):** 729 pruebas pasan y 4 se omiten. `pypex doctor` no da errores ni avisos en 8 juegos y 16 ejemplos. Casos mínimos para cada sospecha. `pypex export` con PyInstaller 6.22.3 para reproducir A-1.
- **Hallazgos:**
  - A-1, crítico por pérdida de datos aunque poco probable: `pypex export` borra una carpeta ajena con el nombre de la exportación.
  - A-2, medio: las coordenadas de dibujo no se comprueban.
  - A-3, bajo: una errata en un objeto de PyPex no dice qué métodos tiene.
  - A-4, bajo: `TileMap.get` acepta `True` y da errores en inglés.
  - A-5, medio y sin probar: nombres reservados de Windows en guardados y exportaciones.
  - A-6, bajo: una prueba de audio falla a veces en Windows.
- **Pendientes:** decidir qué hallazgos se corrigen; Windows y macOS a mano; `audio.py` y `_doctor.py` línea por línea. Sin commits.

## 2026-12-22 · Motor · Corrección de los hallazgos A-1 a A-6 de la auditoría

- **Objetivo:** a petición del autor, corregir los seis hallazgos de `docs/auditorias/2026-12-21.md`, empezando por el que borra archivos.
- **A-1:** `_export.py` comprueba antes de empezar que lo que va a sustituir es una exportación (`AVISOS.txt` y `_internal/`, o un `.zip` con `NOMBRE-linux/AVISOS.txt`); si no, sale con 1 sin tocar nada. La reproducción de la auditoría ahora conserva `tesis.txt`.
- **A-2:** `graphics.py` solo comprueba los números cuando el dibujo ya ha fallado, para decir en español qué argumento está mal. Comprobarlos siempre costaba un 20–40 % más con 5000 rectángulos por fotograma; así, la diferencia queda dentro del ruido de la medida. `ellipse`, `arc` y `printf` los comprueban de entrada, una vez por figura. `printf` rechaza también un `width` infinito.
- **A-3:** `_hints.members_notice`: con una errata en un objeto de PyPex se añade una nota con lo que tiene y, si el nombre es una función del módulo, cómo llamarla. Ejemplo: `world.new_body` → `px.physics.new_body(world, …)`.
- **A-4:** `TileMap.get`, `set`, `inside` y `cell_rect` exigen enteros; `cell_at` y `move` exigen números finitos. `find_path` mira la cuadrícula directamente: tarda 15 ms en lugar de 27 ms en un mapa de 150×150.
- **A-5:** `px.save` rechaza los nombres reservados de Windows y los que terminan en punto o espacio. `safe_name` quita los caracteres de control y pone `_` delante de un nombre reservado. Ningún juego usaba esos nombres.
- **A-6:** `test_audio_pitch_live.py` solo exige cero huecos si ningún fotograma pasó de un trozo de sonido (0,07 s).
- **Contrato:** D-063 aplicada; cambios de comportamiento desde 0.14 anotados en el contrato y en `CHANGELOG.md`. Las firmas no cambian.
- **Archivos:** `src/pypex/_export.py`, `graphics.py`, `_hints.py`, `tilemap.py` y `save.py`; `tests/test_export.py`, `test_graphics_0_10.py`, `test_hints.py`, `test_tilemap.py`, `test_save_system.py` y `test_audio_pitch_live.py`; `docs/contrato-api.md`, `docs/referencia-api.md`, `CHANGELOG.md` y esta bitácora.
- **Comprobaciones (Linux, Python 3.12.3):** suite completa, 733 pasan y 4 se omiten. `pypex doctor` sin errores ni avisos en 8 juegos y 16 ejemplos. `pyflakes` solo muestra las tres importaciones conocidas, `reuse lint` solo señala archivos del autor sin seguimiento y la web se construye bien.
- **Pendientes:** A-5 y A-6 se confirman en Windows con la integración continua. Sin commits.

## 2026-12-22 · Motor · A-6 era un fallo de `is_playing()`, no de la prueba

- **Objetivo:** corregir el diagnóstico de A-6 de la entrada anterior. Tras subir `757a973`, la integración continua falló en Linux con Python 3.14: un hueco con fotogramas de 17,6 ms como máximo. La tolerancia añadida a la prueba no se ajustaba a la causa.
- **Causa:** en un bucle con tono, al pasar de un trozo al siguiente, el hilo de sonido de SDL deja el canal libre un instante. `Source.is_playing()` preguntaba al canal y podía dar `False` sin que el sonido se cortara. Lo reproduje leyendo `is_playing()` sin parar durante 3 s: 31 falsos de 276 200 lecturas; con el arreglo, 0 de 275 200. Un juego que use `if not s.is_playing(): s.play()` reiniciaba el bucle.
- **Arreglo:** `src/pypex/audio.py`: un bucle con tono está sonando mientras no se pare ni se pause; `_feed` ya lo rearranca si se queda sin trozo, y lo para si otro sonido le quita el canal.
- **Prueba:** `tests/test_audio_pitch_live.py` lee `is_playing()` 2000 veces por fotograma y cuenta los rearranques reales del canal. Se quita la tolerancia anterior por fotogramas lentos; solo se admite un rearranque si un fotograma pasó de 0,07 s. Sin el arreglo, la prueba falló en 2 de 3 ejecuciones; con él pasa siempre.
- **Archivos:** `src/pypex/audio.py`, `tests/test_audio_pitch_live.py`, `CHANGELOG.md` y esta bitácora.
- **Comprobaciones (Linux, Python 3.12.3):** suite completa, 733 pasan y 4 se omiten; `pyflakes` sin avisos nuevos. **Pendiente:** integración continua en Linux y Windows tras la subida.

## 2026-12-22 · Web · La portada y la página de IA cuentan las teclas simuladas

- **Objetivo:** a petición del autor, actualizar la documentación y la web con `--press` y con el cambio de A-4.
- **Modificado:** `web/inicio.html` (sección 05: el agente juega con teclas), `docs/ia.md` (paso «Juega y mira») y `docs/referencia-api.md` (las casillas de `TileMap` son enteras). Commit `8593298`.
- **Integración continua:** la de `8593298` pasó en Linux y Windows con Python 3.10 a 3.14, incluida la prueba de tono que había fallado en `757a973`. La web se desplegó, y los textos nuevos están en la portada, en la página de IA y en la referencia publicadas (comprobado con `curl`).
- **Incidente:** las capturas de Chrome sin ventana salían vacías con el ancla `#ia-titulo`, en local y en la web publicada; sin el ancla, la portada sí se captura. Como solo cambiaron textos dentro de bloques que ya existían, se comprobó el texto publicado en lugar de la imagen. Un servidor `http.server` que lancé quedó abierto porque su PID se guardó en otra carpeta; lo detuve por su número.

## 2026-12-22 · Publicación · Preparar PyPex 0.14.0

- **Objetivo:** a petición del autor, preparar la 0.14.0: servidor MCP (D-082), `--press` (D-083) y los arreglos de la auditoría.
- **Modificado:** `pyproject.toml` y `src/pypex/__init__.py` (0.14.0), `CHANGELOG.md` (sección 0.14.0 del 22/12/2026, con una sola sección «Corregido»), `README.md`, `PYPI.md` (versión y `AGENTS.md` en `pypex new`), `CONTRIBUTING.md`, `docs/cambios-1.0.md` (punto 8: casillas enteras y nombres de guardado; MCP y `--press` en lo nuevo), `docs/compatibilidad.md` (0.14.0), `docs/plan-1.0.md`, `docs/ia.md` y `web/inicio.html` (sin los avisos de «en preparación»).
- **Comprobaciones (Linux, Python 3.12.3):** 733 pruebas pasan y 4 se omiten. `uv build` y `twine check` pasan para el wheel y el sdist. El wheel tiene 75 archivos de `pypex/`, incluidos `_mcp.py` y `plantilla/AGENTS.md`. En un entorno limpio con Python 3.14.7, `pypex version` da 0.14.0, `pypex new` crea `AGENTS.md`, `pypex run --headless --press` termina bien y `pypex mcp` responde a `server/discover`.
- **SHA-256:** wheel `11d5e45518ea3025306eeb95f11b7bf02f87caeb29d3968278b87fce2902c970`; sdist `31b6cfd28f622fdfb58532ba354efd374ee095228b039383e4360b06d1320604`.
- **Pendiente:** que el autor suba el paquete a PyPI; después, subir este commit (la web lee la versión del paquete), comprobar los archivos de PyPI y crear la etiqueta `v0.14.0`.

## 2026-12-22 · Publicación · PyPex 0.14.0 en PyPI y en GitHub

- **Objetivo:** cerrar la publicación de 0.14.0 después de que el autor subiera el paquete a PyPI.
- **PyPI:** wheel `11d5e455…c970` y sdist `31b6cfd2…0604`; sus SHA-256 coinciden con los construidos en `68d718a` (ver la entrada de preparación).
- **GitHub:** `68d718a` subido a `main` y etiqueta anotada `v0.14.0`. `exportar.yml` creó la página de la versión con los ocho juegos exportados para Linux y Windows (16 zip). La integración continua del commit pasó en Linux y Windows con Python 3.10 a 3.14. La web desplegada muestra 0.14.0.
- **Pendientes:** Windows a mano y el servidor MCP desde clientes reales (Claude Code, Codex, OpenCode, Cline, Antigravity).

## 2026-12-22 · Juegos · Documento de diseño de Guardianes del Reino Antiguo

- **Objetivo:** a petición del autor, un juego de ejemplo que enseñe POO, a partir del ejercicio «Guardians of the Ancient Kingdom». El autor eligió un combate de equipos por turnos frente a un duelo, un táctico en cuadrícula o peleas en tiempo real.
- **Creado:** `games/guardianes/DISENO.md` (0BSD por `REUSE.toml`), con las reglas y las cifras del primer equilibrio (tabla de daño entre los tres personajes, habilidades con recarga, no repetir personaje, la máquina por puntuación) y la POO. Incluye seis diagramas Mermaid: pantallas, personajes, jugadores, combate, la secuencia de un turno y escenas. Explica qué concepto de POO se ve en cada clase y qué cambia respecto al enunciado.
- **Comprobaciones:** los seis diagramas se generan sin errores con `mmdc`, y revisé el de personajes en imagen. Las cifras de la tabla de daño se recalcularon con la fórmula del documento. Todavía no hay código.
- **Pendientes:** que el autor revise el documento; después, construir el juego en el orden de la sección 4.6. Sin commits.

## 2026-12-23 · Juegos · Guardianes: POO solo con lo necesario

- **Objetivo:** el autor pidió una estructura con solo lo necesario, sin métodos abstractos que no hagan falta. Sustituye la sección 4 de la entrada anterior del diseño.
- **Cambiado:** `games/guardianes/DISENO.md`, sección 4 reescrita. Desaparecen `ABC` y `@abstractmethod`. `Personaje` pasa a ser una clase normal con la regla general de daño, y Guerrera y Arquera la amplían con `super().daño_contra()`. `Jugador` es una clase normal con métodos por defecto. Se quitan la propiedad `ataque`, `defender()`, `puede_usar_habilidad()`, `Golpe.nota`, `Combate.registro` y la clase `Menu`. Un solo diagrama de clases completo, con relaciones y multiplicidades, sustituye a los cuatro parciales. Hay una tabla de por qué existe cada clase y una lista de lo que no se pone y por qué.
- **Comprobaciones:** los tres diagramas (pantallas, clases y secuencia) se generan con `mmdc`, y revisé el de clases en imagen. La tabla de daño 2.2 sale igual con la fórmula del esbozo. Sin código ni commits.

## 2026-12-23 · Juegos · Guardianes: `habilidad` vuelve a ser abstracta

- **Objetivo:** el autor aclaró que la clase abstracta se queda si hace falta. Corrige la entrada anterior.
- **Cambiado:** `games/guardianes/DISENO.md`. `Personaje(ABC)` con `habilidad` como `@abstractmethod`: todos los personajes la necesitan y no hay una versión general. `daño_contra` sigue siendo concreto y `Jugador` también. Añadidos al documento: la marca en el diagrama, una fila «Clase abstracta» en la tabla de conceptos, una tabla de qué es abstracto y por qué, el esbozo con `ABC` y la prueba de que `Personaje` no se instancia.
- **Comprobaciones:** el diagrama de clases se genera con `mmdc` y lo revisé en imagen. Ejecuté el esbozo de código del documento: `Personaje(...)` lanza `TypeError`, y Guerrera contra Guerrera hace 7, como dice la tabla 2.2.

## 2026-12-23 · Juegos · Guardianes, paso 1: reglas, jugadores y pruebas

- **Objetivo:** programar las reglas del juego de `games/guardianes/DISENO.md` sin gráficos (paso 1 del plan).
- **Creado:**
  - `games/guardianes/personajes.py`: `Golpe`; `Personaje(ABC)`, con `habilidad` abstracta; `Guerrera`, `Mago` y `Arquera`.
  - `games/guardianes/combate.py`: `Accion`, `Equipo` y `Combate`.
  - `games/guardianes/jugadores.py`: `Jugador`, `Humano` (menú de tres pasos) y `Maquina` (puntúa cada acción en una copia del combate con `copy.deepcopy`).
  - `tests/test_guardianes.py`, con 14 pruebas: la tabla de daño 2.2, la vida y la defensa acotadas, que no se puede crear un personaje genérico, un cuarto personaje que funciona sin tocar `Combate`, Defender, no repetir personaje, Guardia, Tormenta, Flecha certera, recarga de 2 turnos, fin del combate, el menú de `Humano`, la máquina (remata y no toca el combate real) y que dos máquinas juegan igual siempre en menos de 80 turnos.
- **Ajustes al diseño:** el código necesitó `Personaje.golpear` (la Tormenta no pasa por `daño_contra`), `Combate.rival`, `objetivos()`, `pueden_actuar()` y los atributos de clase `HABILIDAD`, `APUNTA` y `Maquina.ESPERA`. Se añadieron al diagrama y a las tablas del documento. Las recargas del bando bajan al aplicar su acción, y la Guardia y Defender se anulan cuando vuelve a jugar su bando.
- **Comprobaciones:** `pytest tests/test_guardianes.py`: 14 pasan. La suite completa en 7 partes paralelas: 747 pasan y 4 se omiten. `pyflakes` sin avisos en el juego ni en la prueba; `reuse lint` sin avisos fuera de `course_videogame`. El diagrama se genera con `mmdc`. Una partida máquina contra máquina termina en 51 turnos y gana el bando que empieza.
- **Observado para equilibrar:** el final Guerrera contra Guerrera es lento (7 de daño por turno, y la máquina se defiende cuando está por debajo del 30 %).
- **Pendientes:** escenas, arte y sonido, `main.py` y README. Sin commits.

## 2026-12-23 · Juegos · Guardianes, pasos 2 a 6: pantallas, arte, sonido y publicación

- **Objetivo:** dejar Guardianes jugable y publicado como juego de ejemplo de 0.15. Usé las skills `pypex-ux-ui` (pantallas y menú), `create-game-assets` (sistema visual y hoja de contacto) y `game-feel` (efectos por niveles).
- **Creado:**
  - `games/guardianes/escenas.py`: `Portada`, `EscenaCombate`, `Pausa` y `Resultado`.
  - `games/guardianes/main.py`.
  - `games/guardianes/assets/hacer_arte.py` y las 6 tiras de 128×32 que genera.
  - `games/guardianes/sounds/hacer_sonidos.py` y los 11 wav que genera.
  - Un `README.md` en la carpeta del juego, otro en `assets/` y otro en `sounds/`.
- **Modificado:**
  - `combate.py`: nuevo `Combate.prever`, que la máquina y la vista previa de daño comparten.
  - `jugadores.py`: usa `prever`.
  - `DISENO.md`: estado del documento, `prever` en el diagrama y en las tablas.
  - `tests/test_guardianes.py`: dos pruebas de pantallas (desde la portada, el teclado juega un turno; un combate entero entre máquinas llega al resultado, y `Esc` pausa y sigue).
  - `web/inicio.html` (tarjeta nueva; «nuevo» pasa de Polvareda a Guardianes), `web/build.py` (página `docs/guardianes/`), `web/capturas.py` y `web/img/guardianes.png`.
  - `.github/workflows/exportar.yml` (exporta `guardianes`), `README.md` y `CHANGELOG.md` (en «Sin publicar»).
- **Decisiones de UX:**
  - Menú del turno en tres pasos, con flecha, franja y color. Quien descansa se ve oscurecido.
  - Daño previsto sobre cada objetivo, y «KO» si lo derribaría.
  - Reloj de recarga junto a la barra; aura y rótulo de Guardia; escudo para quien se defiende.
  - Barra de vida que baja tras el impacto, con un tramo rojo que se queda atrás.
  - La barra superior y el panel muestran al bando que actúa mientras dura su animación.
  - Con dos mandos, cada uno lleva su bando.
  - Temblor desactivable en la pausa; la pausa recuerda las reglas.
- **Efectos:** congelación de 0,05 s en un golpe y de 0,12 s en un derribo. El temblor se calcula con el tiempo real y se suma, no se reinicia. Hay destello por suma de luz, chispas y números que crecen y se asientan.
- **Comprobaciones:**
  - Capturas con `pypex run --headless --press …` de portada, elección, objetivo con daño previsto, Tormenta, pausa y resultado, revisadas una a una.
  - Corregido por las capturas: la franja negra bajo el suelo, el banner del bando equivocado durante la animación, los números de daño encima del nombre y los derribados solapados.
  - Corregido por las pruebas: «ataca a La Guerrera» pasa a «a la Guerrera» y «al Mago».
  - `pypex doctor games/guardianes` sin avisos ni errores.
  - Suite completa en 7 partes: 749 pasan y 4 se omiten.
  - `pyflakes`: solo los 3 avisos conocidos de `tests/`. `reuse lint` sin avisos.
  - `web/build.py` genera `docs/guardianes/` y la tarjeta.
- **Pendientes:** probar con un mando real y en una ventana real (solo se probó sin pantalla); `pypex export games/guardianes`, que se comprobará en la integración continua al etiquetar; la palanca del mando no mueve los menús (solo la cruceta). Equilibrio: gana el bando que empieza cuando juegan dos máquinas iguales, y el final entre Guerreras es lento. Sin commits.

## 2026-12-23 · Juegos · Tutorial de Guardianes (POO) y web

- **Objetivo:** el autor probó Guardianes («funciona bien») y pidió un tutorial y actualizar la web.
- **Creado:**
  - `docs/tutorial/guardianes.md`: 8 pasos. Clase y objeto; encapsulamiento y `@property`; herencia, `super()` y polimorfismo; composición y `@dataclass`; clase abstracta y atributos de clase; la misma interfaz en `Humano` y `Maquina`; del tutorial al juego (escenas como objetos, `prever`); repartir.
  - `examples/tutorial_guardianes/`: `paso1_clases.py` a `paso6_jugadores.py`, cada uno un programa completo; `README.md` y `assets/` (copia de las 6 tiras del juego).
  - `tests/test_tutorial_guardianes.py`, con 9 pruebas: cada paso hace lo que dice el texto (en el paso 1 la vida llega a −10, en el 2 se queda en 0, la tabla de daño del 3, la regla de no repetir del 4, `TypeError` y Tormenta en el 5, persona y máquina en el 6), cada línea de código del tutorial existe en un paso o en el juego y los enlaces apuntan a archivos reales.
- **Modificado:**
  - `web/build.py` (página `docs/tutorial-guardianes/`) y `web/inicio.html` (la tarjeta lleva al tutorial, como las demás).
  - `games/guardianes/README.md`, que enlaza el tutorial.
  - `README.md`: tutorial 12 y juego 38 en las listas, renumeradas.
  - `CHANGELOG.md`.
- **Incidentes:** el primer texto decía que en el paso 1 el Mago llegaba a −2 y que en el paso 3 se veía «24 al Mago»; recalculado (−10, y en el paso 3 todos atacan primero a la Guerrera: 7, 22 y 5) antes de escribir las pruebas.
- **Comprobaciones:**
  - Capturas sin pantalla de los pasos 5 y 6, revisadas.
  - Suite completa en 7 partes: 758 pasan y 4 se omiten.
  - `pyflakes`: solo los 3 avisos conocidos. `reuse lint` sin avisos.
  - `web/build.py` genera el tutorial con su código resaltado.
- **Pendientes:** los pasos solo se probaron sin ventana. Sin commits.

## 2026-12-24 · Web · Recuentos y versiones de la web al día

- **Objetivo:** el autor vio que la portada decía «Ocho juegos» con nueve tarjetas; revisar que la web y la documentación publicada concuerden con 0.14 y con Guardianes.
- **Modificados:** `web/inicio.html` (título «Nueve juegos completos»), `README.md` («Hay nueve juegos»), `docs/comparacion-love.md` (nueve, con Guardianes en la lista), `docs/ia.md` (sin número fijo), `docs/licencia-preguntas.md` («Todos los juegos de ejemplo» usan la fuente por defecto, comprobado con `new_font(size=…)` en los nueve; procedencia de los recursos, incluida The Blood Hunt), `PYPI.md` (nueve juegos y Guardianes «desde 0.15»; se verá en PyPI con la próxima versión), `docs/referencia-api.md` («de 0.1 a 0.14» y un párrafo «Novedades de 0.14» con `pypex mcp`, `--press` y `AGENTS.md`).
- **Sin tocar a propósito:** `CHANGELOG.md`, `docs/compatibilidad.md` y esta bitácora, porque sus «ocho», «siete» o «tres juegos» describen versiones ya publicadas.
- **Comandos:** `web/build.py` genera la web, la portada dice «Nueve juegos» y existen los anclajes `#pypex-mcp` y `#pypex-run`; la suite completa en 7 partes en paralelo da 758 pasan y 4 se omiten.
- **Pendiente:** la descripción de PyPI solo cambia al publicar 0.15. Sin commit al cerrar esta entrada.

## 2026-12-24 · Revisión · Segunda auditoría del motor

- **Objetivo:** a petición del autor, revisar el motor sobre el commit `638f36a` (PyPex 0.14.0, con el contenido de 0.15 sin publicar), comprobar los arreglos de la primera auditoría y actualizar los huecos frente a LÖVE. Informe completo en `docs/auditorias/2026-12-24.md`.
- **Creado:** `docs/auditorias/2026-12-24.md` y esta entrada. No se corrigió ningún hallazgo: los arreglos quedan para tareas aparte.
- **Comprobaciones (Linux, Python 3.12.3):** `pytest`: 758 pasan, 4 omitidas y 0 fallan (111,46 s); `pyflakes`: solo los 3 imports sin usar conocidos en `tests/`; `reuse lint` sin avisos fuera de `course_videogame/`; `git diff --check -- src tests docs` limpio; `web/build.py` correcto en `/tmp/web-auditoria`; `pypex doctor` sin errores ni avisos en todos los `games/*/` y `examples/*/`. Reproducciones con scripts en `/tmp` y eventos o mandos simulados.
- **Cerrados:** A-1 a A-6 de `docs/auditorias/2026-12-21.md`, verificados en `git diff 60ac36c..HEAD -- src/pypex` y con la suite actual.
- **Hallazgos nuevos:**
  - A-7, medio: las partículas no validan de forma homogénea tipos y finitud; aceptan `nan`/`inf` y dejan escapar errores en inglés o `OverflowError`.
  - A-8, medio: `px.gamepad.vibrate` con `duration` `nan`/`inf` y un mando conectado da errores internos en vez de `ValueError` en español.
  - A-9, medio: los alias de tecla en `px.input` (`enter`, `esc`, signos) no se normalizan; si la tecla se pulsa y suelta en el mismo fotograma se pierden `actionpressed` y `actionreleased`.
  - A-10, bajo: `docs/comparacion-love.md` sigue en 0.12.0 y no recoge 0.13/0.14; el contrato de `emit` dice `ValueError` para `count` no entero, pero D-063 y el código usan `TypeError`.
- **Comparación con LÖVE 11.5:** actualizada en el informe; los huecos son de alcance (shaders/Mesh, audio y efectos, entrada, ventana/sistema, eventos/hilos, física y ecosistema), no fallos de implementación.
- **Pendientes:** corregir los hallazgos si el autor lo pide; Windows y macOS a mano; mando, sonido y ventana reales; revisión visual de las capturas de los nueve juegos; rendimiento con `--stats`/`--profile`. Sin commits.

## 2026-12-24 · Motor · Arreglos de la segunda auditoría (A-7 a A-10)

- **Objetivo:** corregir los cuatro hallazgos de `docs/auditorias/2026-12-24.md`. **Veredicto sobre la auditoría:** aceptada; los cuatro hallazgos se reprodujeron en el código antes de tocarlo.
- **Modificados:**
  - `src/pypex/input.py` (A-9): `_parse` guarda la tecla con su nombre canónico (`keyboard.name(keyboard._code(...))`), el mismo que llega en `keypressed`. `get_bindings` sigue devolviendo lo que escribió el juego. Las 97 teclas con nombre vuelven a su código.
  - `src/pypex/particles.py` (A-7): `_finite` nuevo, igual que el de `tilemap.py`. Los rangos rechazan `nan` e infinitos; un canal de color no numérico da `TypeError`; `gravity`, `emit(x, y)` y `update(dt)` validan tipo y finitud, y `dt` negativo da `ValueError`.
  - `src/pypex/gamepad.py` (A-8): `vibrate` rechaza una duración negativa, infinita o `nan` antes de buscar el mando.
  - `docs/contrato-api.md` (A-10): filas de `emit`, `update`, los rangos y `vibrate`, con «desde 0.15» en lo nuevo.
  - `docs/comparacion-love.md` (A-10): puesta al día a 0.14 (17 nombres públicos, `px.input`, cursores, `--press`, `pypex mcp`, nueve juegos con mando) y los huecos que encontró la auditoría.
  - `CHANGELOG.md`: «Corregido» en «Sin publicar».
  - Pruebas: `tests/test_input.py` (alias que se pulsa y suelta en un fotograma; falla sin el arreglo), `tests/test_particles.py` (6 casos más de ajustes y `test_bad_emit_and_update`) y `tests/test_gamepad.py` (`nan` e `inf` sin mando).
- **API pública:** ninguna firma nueva. Cambia qué se rechaza: valores que antes se aceptaban en silencio o rompían con un error en inglés (`nan`, `inf`, `dt` negativo) ahora dan `ValueError` o `TypeError` en español, como manda D-063. Un juego que pasara `update(-dt)` a propósito dejará de funcionar; no hay ninguno en el repositorio.
- **Comandos:** suite completa en 7 partes: 765 pasan y 4 se omiten (Linux, Python 3.12.3). `pyflakes`: solo los 3 avisos conocidos. `reuse lint` sin avisos fuera de `course_videogame/`. `web/build.py` correcto. `git diff --check` limpio.
- **Incidente:** la primera versión de la prueba de alias leía `get_bindings` después de `px.run()`, que borra las acciones; se lee ahora fuera de la partida.
- **Pendientes:** `vibrate` con un mando real; Windows a mano (P10-08). Sin commit al cerrar esta entrada.

## 2026-12-24 · Documentación · Corrección: `licencia-preguntas.md` es histórico

- **Qué pasó:** en `638f36a` («Poner al día los recuentos…») cambié en `docs/licencia-preguntas.md` «Los tres juegos de ejemplo» por «Todos» y la frase de los recursos. Es un documento del 13/12/2026, anterior a 0.5: entonces la fuente por defecto era `freesansbold.ttf` (hoy es Noto Sans Bold, D-042) y había tres juegos. La frase original era cierta para su fecha y la nueva era falsa.
- **Arreglo:** `docs/licencia-preguntas.md` vuelve a su texto de `638f36a^` (`git show 638f36a^:docs/licencia-preguntas.md`). La entrada «Web · Recuentos y versiones de la web al día» queda corregida por esta.
- **También:** `docs/comparacion-love.md` recoge las filas de la tabla de la auditoría que faltaban, comprobadas en `src/pypex`: sin stencil, líneas suavizadas ni uniones de línea; uniones de física que faltan y filtros de choque solo con `group`; `open_url` limitado a `http`/`https` a propósito.

## 2026-12-24 · Motor · Repetición de teclas, puntero, cursor con imagen y partículas (D-084 a D-086)

- **Objetivo:** las mejoras de la comparación con LÖVE que el agente recomendó para 0.15 y el autor aprobó («hagamos lo que recomiendas para la 0.15»). Física (más uniones y filtros) quedó para después, como se propuso.
- **Decisiones:** D-084 (repetición de teclas), D-085 (`set_position` y cursor con imagen), D-086 (partículas). Todas «desde 0.15»; ninguna firma anterior cambia de comportamiento.
- **Modificados:**
  - `src/pypex/keyboard.py`: `set_key_repeat(enabled)` y `has_key_repeat()` con `pygame.key.set_repeat(400, 40)`; `_reset` la apaga al abrir y cerrar cada partida.
  - `src/pypex/mouse.py`: `set_position(x, y)` (multiplica por `_window_scale`, actualiza `get_position` en seguida); `set_cursor(cursor, x=0, y=0)` admite un `Sprite`, lo amplía con `pygame.transform.scale` y guarda `_image` para rehacerlo; `_rescale()`.
  - `src/pypex/window.py`: `set_scale` y `set_size` llaman a `mouse._rescale()` cuando cambia la escala.
  - `src/pypex/particles.py`: `end_size`, `end_color`, `spin`, `damping`, `rate`; `set_position`, `get_position`, `set_rate`, `get_rate`; `_spawn` compartido por `emit` y `rate`. El color final va por los 16 niveles de transparencia y el giro por pasos de 15° módulo 90, para que la caché de cuadrados tenga límite. Sin `spin`, el ángulo es 0 y se dibuja por el camino de antes.
  - `src/pypex/graphics.py`: docstring de `new_particle_system`.
  - Documentación: `docs/decisiones/README.md`, `docs/contrato-api.md` (filas nuevas de teclado, ratón y partículas), `docs/referencia-api.md` (secciones y «Novedades de 0.15»), `CHANGELOG.md`.
  - Pruebas: `tests/test_keyboard.py` (repetición y reinicio), `tests/test_input.py` (un `KEYDOWN` repetido no repite la acción), `tests/test_mouse.py` (puntero con escala 2, cursor de imagen con punta y escala, errores; mensaje de tipo con «texto» para la prueba de 0.13), `tests/test_particles.py` (tamaño y color en la vida, giro, freno, `rate` con fracciones, ajustes inválidos).
- **Comandos:** suite completa en 7 partes: 778 pasan y 4 se omiten (Linux, Python 3.12.3, pygame-ce 2.5.8). `pyflakes src tests`: solo los 3 avisos conocidos. `reuse lint` sin avisos fuera de `course_videogame/`. `web/build.py` genera los anclajes nuevos de la referencia. Captura sin pantalla de una demo de humo, fuego y chispas (borrada después), revisada a ojo.
- **Incidentes:** un script de edición se cortó a medias (un texto aparecía varias veces en `mouse.py`) y se terminó con otro; una coordenada de la prueba de tamaño estaba un píxel fuera.
- **Pendientes:** la repetición real del sistema, `set_position` y el cursor de imagen solo se probaron con `pygame.key.set_repeat`, `pygame.mouse.set_pos` y `set_cursor` sustituidos en las pruebas; falta verlos con ventana en Linux y en Windows. `set_position` en pantalla completa (`SCALED`) sin comprobar. Sin commit al cerrar esta entrada.

## 2026-12-24 · Juegos · Palanca y revancha en Guardianes, puntero en Fortín, efectos en Invasores y Polvareda

- **Objetivo:** pasos 2 y 3 de la propuesta aprobada por el autor («sigamos el orden que recomiendas 1, 2, 3»), usando D-085 y D-086. El paso 1 fue el commit `3ead3f6`.
- **Guardianes:** `main.py` asocia la palanca de cada mando a acciones de `px.input` (`"1:up"`… `"2:right"`) y `actionpressed` las pasa a `gamepadpressed` de la escena activa como la cruceta; DISENO.md 2.7 ya decía «cruceta o palanca». `Combate(izquierda, derecha, empieza=0)`; `EscenaCombate.enter(modo, empieza=0)` y `Resultado` hace que la revancha la empiece el bando que perdió (DISENO.md 2.3 actualizado). `main.py` lleva ahora `if __name__ == "__main__":` como los demás juegos, para poder probar sus funciones.
- **Fortín:** `interfaz.use_mouse()` lleva el puntero a la flecha del mando con `px.mouse.set_position`; `main.update` guarda la posición del ratón después de llamarla. README actualizado.
- **Invasores:** un sistema `sparks` (`end_color`, `damping`, `spin`, `end_size`) que emite 24 al destruir un invasor y 40 al perder una vida; se vacía en `new_game`. Sin cambiar las líneas que ya existían.
- **Polvareda:** el polvo gana `end_size`, `end_color`, `spin` y `damping`; `smoke` nuevo sale con `rate=140` desde la llama mientras el turbo empuja y se corta con él.
- **Pruebas nuevas:** `tests/test_guardianes.py` (palanca en la portada; revancha que empieza el perdedor, en los dos sentidos), `tests/test_gamepad_juegos.py` (Fortín: el ratón retoma desde la flecha; las dos pruebas de Fortín vacían antes el cursor de otra prueba), `tests/test_invaders.py` (chispas y que se apagan), `tests/test_polvareda.py` (humo solo con turbo). Las de la palanca y de Fortín fallan sin el arreglo y pasan con él.
- **Comandos:** suite completa en 7 partes: 783 pasan y 4 se omiten (Linux, Python 3.12.3). `pyflakes`: solo los 3 avisos conocidos. `reuse lint` limpio. `pypex doctor` sin avisos en guardianes, invaders, motocross y defense. Capturas sin pantalla de Invasores (chispas) y de Polvareda (polvo y humo, con una copia temporal del juego con el turbo lleno, borrada); el primer humo parecía una línea de puntos y se ensanchó y densificó.
- **Pendientes:** jugar a mano Guardianes con un mando real y Fortín cambiando entre mando y ratón; estos cuatro juegos necesitan PyPex 0.15. Commit local, sin subir.

## 2026-12-24 · Publicación · Preparar PyPex 0.15.0

- **Objetivo:** dejar lista la 0.15.0 a petición del autor («hagamos lo de pypi»), con los mismos pasos que 0.14.0 (`68d718a`).
- **Modificados:** `pyproject.toml` y `src/pypex/__init__.py` (0.15.0); `CHANGELOG.md` («[0.15.0] - 2026-12-24» con resumen y enlace a PyPI); `README.md`, `CONTRIBUTING.md` y `PYPI.md` (versión); `docs/contrato-api.md` y `docs/referencia-api.md` («de 0.1 a 0.15»); `docs/cambios-1.0.md` (hasta 0.15.0, punto 9 sobre partículas y `vibrate` con `nan`, infinitos o `dt` negativo, y fila de novedades); `docs/compatibilidad.md` (sección 0.15.0); `docs/plan-1.0.md` (0.14.0 publicada, 0.15.0 preparada).
- **Comandos:** `uv build`: `dist/pypex_engine-0.15.0-py3-none-any.whl` (SHA-256 `c10efded031f967ba9b00a6734f29efd8491a452292a500b364bcdfd41acb9af`) y `dist/pypex_engine-0.15.0.tar.gz` (`cce45e12aa2f843845d02aaea9037f7fe9092c1431cfbf07f0d49dedf415cb9e`); `twine check` aprobado. Instalación limpia del wheel con `uv venv` (Python 3.12.3): `pypex version` 0.15.0 con pygame-ce 2.5.9; `pypex doctor` sin avisos en guardianes, invaders y defense; Guardianes 120 fotogramas `--headless`. Suite completa: 783 pasan y 4 se omiten. `web/build.py` muestra 0.15.0. `reuse lint` limpio.
- **Pendientes:** subir `main` y la etiqueta `v0.15.0` (la integración continua exporta los nueve juegos, ya con Guardianes, y los adjunta a la versión de GitHub); la subida a PyPI la hace el autor con su token; después, comprobar que los SHA-256 de PyPI coinciden con estos.

## 2026-12-24 · Publicación · PyPex 0.15.0 publicada

- **PyPI:** el autor subió el wheel y el sdist. Los SHA-256 de https://pypi.org/pypi/pypex-engine/0.15.0/json coinciden con los de la entrada «Preparar PyPex 0.15.0» (`c10efded…41acb9af` y `cce45e12…dedf415cb9e`).
- **GitHub:** subidos `3ead3f6`, `9b7acb7` y `fc137e5` a `main`, y la etiqueta anotada `v0.15.0` sobre `fc137e5`. «Pruebas» (51534836295), «Web» (51534836420) y «Exportar juegos de una versión» (51534839028) terminaron bien. La versión de GitHub lleva 18 zip: los nueve juegos para Linux y Windows, con Guardianes por primera vez.
- **Comprobado:** la web publicada muestra `pypex-engine-0.15.0`; el zip de Guardianes para Linux se descargó, se descomprimió (con `AVISOS.txt` y `LICENCIAS/`) y el ejecutable seguía vivo a los 5 s con `env -i` y vídeo ficticio.
- **Pendientes:** abrir un exportado en un Windows real (P10-08); probar con ventana y mando real lo indicado en `docs/compatibilidad.md` para 0.15.0. Esta entrada queda sin commit.
