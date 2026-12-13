# Plan de trabajo para PyPex 0.0 y 0.1

**Estado:** listo para asignar tareas de planificación y prototipo. Las tareas de 0.1 dependen de validar el contrato en 0.0. Cada tarea tiene un identificador para que varios agentes puedan coordinarse sin duplicar trabajo.

## Reglas de ejecución

- Una tarea se considera terminada cuando cumple su criterio de aceptación y actualiza documentación y pruebas relacionadas.
- Los agentes pueden trabajar en paralelo solo cuando las dependencias están resueltas y no editan el mismo contrato público sin coordinación.
- Registrar evidencia de Linux y Windows. Si un agente solo dispone de uno, deja la otra verificación como pendiente explícito para el hito.
- Los nombres y firmas del contrato (`contrato-api.md`, antes `contratos-api-0.1.md`) fueron provisionales durante 0.0. Una modificación se registra antes de integrar una tarea dependiente.

## Fase 0.0 — Diseño ejecutable

| ID | Tarea y entrega | Depende de | Criterio de aceptación |
| --- | --- | --- | --- |
| P00-01 | Elegir versión mínima de Python y distribución Pygame; registrar matriz de compatibilidad y motivos. | Ninguna | Instalación y ventana mínima comprobadas en Linux y Windows, o evidencia clara de la plataforma aún pendiente. |
| P00-02 | Crear paquete instalable, estructura mínima y comandos reales de ejecutar y probar. | P00-01 | Un entorno limpio instala el paquete; `CONTRIBUTING.md` contiene comandos verificados. |
| P00-03 | Implementar prototipo del bucle y ciclo `Game`/`Scene`. | P00-02 | Abre, actualiza, dibuja, cambia de escena y cierra; prueba orden y limpieza tras error. |
| P00-04 | Probar modelo de `Entity` y mutaciones durante un fotograma. | P00-03 | Altas, bajas y orden se comportan como el contrato; si cambia, se actualizan contrato y decisión. |
| P00-05 | Probar entrada por acciones y acceso avanzado a Pygame. | P00-03 | Movimiento y disparo se consultan mediante acciones; se define qué operaciones avanzadas son seguras. |
| P00-06 | Probar sprite, ruta de recursos y dibujo de texto. | P00-03 | Imagen y texto visibles; un archivo ausente produce error con ruta y raíz. |
| P00-07 | Resolver licencia GPL-3.0-only y permiso para juegos con licencia propia. | Ninguna | Textos de licencia y alcance revisados; se documenta su aplicación a motor, ejemplos y posibles complementos antes de publicación. |
| P00-08 | Integrar ejemplo mínimo y cerrar contrato de 0.1. | P00-04, P00-05, P00-06 | Ejemplo ejecutable; firmas, unidades, orden y errores coinciden con implementación y pruebas. |

P00-07 puede avanzar en paralelo con el prototipo, pero bloquea la publicación del paquete. No se debe presentar una comprobación en un solo sistema como validación de ambos.

## Estado a 12 de diciembre de 2026

| ID | Estado | Evidencia |
| --- | --- | --- |
| P00-01 | Cerrada en Linux; Windows pendiente | D-010; `docs/compatibilidad.md` |
| P00-02 | Cerrada en Linux | `pyproject.toml`, `.venv`, wheel instalado en entorno limpio y comandos verificados en `CONTRIBUTING.md` |
| P00-03 | Sustituida por D-022 (P01-06) | `Game`, `Scene`, `Entity` y `Graphics` en `src/pypex/`; orden, transición, cancelación de cambio y cierre tras errores probados en `tests/test_lifecycle.py` y `tests/test_scenes.py` (D-019) Código y pruebas sustituidos por D-022 (P01-06). |
| P00-04 | Cerrada en Linux | Altas, bajas, orden y reutilización probados en `tests/test_entities.py` y `tests/test_scenes.py`; reglas añadidas al contrato y D-015 Código y pruebas sustituidos por D-022 (P01-06). |
| P00-05 | Cerrada en Linux | Entrada por acciones probada en `tests/test_input.py`; `game.surface` y `game.pygame` fijados por D-018 y probados en `tests/test_advanced_access.py` Código y pruebas sustituidos por D-022 (P01-06). |
| P00-06 | Cerrada en Linux | `Sprite`, `Font`, rutas, texto y dibujo probados en `tests/test_assets.py`; D-016 y D-017 añadidas al contrato Código y pruebas sustituidos por D-022 (P01-06). |
| P00-07 | Cerrada | D-040: MPL-2.0 para el motor y licencias por carpeta (`REUSE.toml`, `reuse lint` conforme); metadatos en wheel y sdist; publicar en PyPI espera A-015 (nombre) |
| P00-08 | Cerrada en Linux; Windows pendiente | Ejemplo con sprite y texto en `examples/minimal`, reescrito con funciones por D-022; recurso propio documentado en `examples/minimal/assets/README.md`. Revisión visual en Linux del 12/12/2026: ejecutado en la pantalla real, con captura revisada por el agente (marco, texto y nave con transparencia; la nave se mueve y `Escape` cierra con código 0). Sin confirmación humana de este ejemplo concreto. |
| P01-01 | Cerrada | Diseño sencillo de Invasores de PyPex en `docs/diseno-space-invaders.md`; alcance de D-020 confirmado. |
| P01-02 | Cerrada en Linux | `Rect` con colisión AABB en `src/pypex/rect.py`, contrato actualizado y 12 pruebas aprobadas en `tests/test_rect.py`; D-021. |
| P01-03 | Cerrada en Linux; Windows pendiente | `games/invaders/` contiene portada, partida, resultado y reinicio conforme a D-020, con sonido desde P02-01. `tests/test_invaders.py` verifica reglas y transiciones. Revisión visual y con teclado real hecha por el usuario el 12/12/2026 (bitácora, «Revisión manual en Linux»). |
| P01-06 | Cerrada en Linux; Windows pendiente | API al estilo de LÖVE (D-022): `px.run`, `px.graphics`, `px.keyboard`; `Game`, `Scene`, `Entity`, `Input` y `Vec2` eliminados; ejemplo mínimo e Invasores reescritos con funciones; 48 pruebas aprobadas al cerrarla (153 tras 0.2). Sustituye la parte de clases de P00-03, P00-04 y P00-06. Revisión visual: la de P01-03 y P00-08. |
| P01-04 | Cerrada en Linux; Windows pendiente | Tutorial en 8 pasos (`docs/tutorial/README.md`) con programas ejecutables en `examples/tutorial/`, y referencia en `docs/referencia-api.md`. `tests/test_tutorial.py` ejecuta cada paso y comprueba que todo el código del tutorial existe en los programas reales. Seguido en un entorno limpio fuera del repositorio: los 7 pasos y el juego final arrancan sin errores. |

Las pruebas se ejecutan sin ventana real. La comprobación manual en Linux y la
pendiente de Windows se registran en `docs/compatibilidad.md`.

## Fase 0.1 — Juego de referencia y núcleo

| ID | Tarea y entrega | Depende de | Criterio de aceptación |
| --- | --- | --- | --- |
| P01-01 | Definir diseño mínimo del juego inspirado en Space Invaders y sus recursos. | P00-08 | Pantallas, controles, reglas de victoria/derrota, puntuación y lista de recursos quedan cerrados en una página. |
| P01-02 | Completar la API de colisión rectangular necesaria para el juego. | P01-01 | Proyectil, enemigo y nave pueden detectar impactos con la API pública; el texto de puntuación ya está cubierto por P00-06. |
| P01-03 | Implementar escena inicial, partida y final/reinicio. | P01-01, P01-02 | Juego puede iniciarse, jugarse, terminar y reiniciarse mediante la API pública, conforme al alcance aprobado. |
| P01-04 | Escribir tutorial progresivo y referencia de API. | P01-03 | Una persona puede reconstruir el juego desde un entorno limpio siguiendo solo la documentación. |
| P01-05 | Verificar distribución y matriz de plataformas. | P01-03, P01-04, P00-07 | Paquete y ejemplo instalables; pruebas automáticas y revisión manual documentadas en Linux y Windows. |

## Alcance mínimo del juego

El jugador mueve una nave horizontalmente y dispara. Enemigos avanzan en una formación simple. Los impactos retiran proyectiles y enemigos, modifican la puntuación y pueden terminar la partida. Hay una pantalla de inicio y una de resultado o reinicio. Esto ejercita el bucle, las pantallas con una variable de estado, el teclado, los sprites, el texto, el tiempo y la colisión rectangular sin requerir física avanzada. Los recursos serán originales o tendrán permisos de distribución claros.

El diseño exacto de velocidades, puntuación, número de vidas y condición de victoria se fija en P01-01; esas reglas pertenecen al juego, no al motor.

## Dependencias para paralelizar

```mermaid
flowchart LR
  A[P00-01] --> B[P00-02] --> C[P00-03]
  C --> D[P00-04]
  C --> E[P00-05]
  C --> F[P00-06]
  D --> G[P00-08]
  E --> G
  F --> G
  G --> H[P01-01] --> I[P01-02] --> J[P01-03] --> K[P01-04] --> L[P01-05]
  Z[P00-07 Licencia] --> L
```

P00-04, P00-05 y P00-06 pueden ejecutarse en paralelo con responsables separados. P00-07 también puede avanzar en paralelo. La integración P00-08 resuelve cualquier cambio de API antes de iniciar el juego.

## Entrega de una tarea por un agente

El informe de cierre debe incluir: ID de tarea, archivos cambiados, contrato aplicado, comandos y sistemas probados, resultado observable, pendientes y decisiones que cambiaron. Si el criterio de aceptación aún no se cumple, la tarea sigue abierta con un siguiente paso concreto.
