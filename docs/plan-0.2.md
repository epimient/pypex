# Plan de trabajo para PyPex 0.2 — Mecánicas de juego

**Estado:** iniciado el 12 de diciembre de 2026. P02-01 cerrada en Linux; el
resto pendiente. La 0.1 sigue abierta solo por Windows (P01-05) y la licencia
(P00-07), que no bloquean el diseño de 0.2 pero sí cualquier publicación.

## Objetivo

Según el [plan maestro](../PLAN_MAESTRO_PYPEX.md), 0.2 añade las herramientas
frecuentes de un juego 2D: **audio, mapas de mosaicos, cámara, animaciones y
colisiones más amplias**. Criterio de salida: un **segundo juego de referencia**
usa todas ellas sin rehacer el bucle ni recurrir a Pygame para tareas comunes.

Se repite el método que funcionó en 0.1: primero se diseña el juego, y el juego
decide qué API hace falta. Todas las piezas siguen la filosofía de LÖVE de
D-022: módulos y funciones, sin clases obligatorias.

## Tareas

| ID | Tarea y entrega | Depende de | Criterio de aceptación |
| --- | --- | --- | --- |
| P02-01 | Audio: `px.audio` al estilo de `love.audio`. | P01-06 | Cargar, reproducir, pausar, repetir y ajustar volumen; modo silencioso sin salida de audio; Invasores con efectos; tutorial y referencia. |
| P02-02 | Diseñar el segundo juego de referencia. | P02-01 | Una página con pantallas, controles, reglas, niveles y recursos, aprobada por el usuario. |
| P02-03 | Mapas de mosaicos: cargar y dibujar un nivel. | P02-02 | Un nivel descrito como texto o datos simples se dibuja con imágenes de mosaico; se consulta qué mosaico hay en una posición. |
| P02-04 | Cámara: desplazar la vista. | P02-03 | Un nivel más grande que la ventana se recorre siguiendo al jugador; el texto del marcador no se desplaza. |
| P02-05 | Animaciones a partir de una hoja de imágenes. | P02-02 | Un personaje cambia de fotograma según el tiempo y su estado (quieto, correr, saltar). |
| P02-06 | Colisiones ampliadas: moverse contra mosaicos sólidos. | P02-03 | El jugador se apoya en el suelo y choca con paredes sin atravesarlas, con cualquier `dt` permitido. |
| P02-07 | Implementar el segundo juego. | P02-03 a P02-06 | Se puede empezar, jugar, ganar, perder y reiniciar usando solo la API pública. |
| P02-08 | Tutorial y referencia de 0.2. | P02-07 | Una persona puede reconstruir el segundo juego siguiendo solo la documentación. |

## Propuesta para P02-02 (pendiente de aprobación)

Un **juego de plataformas corto**: un personaje que corre y salta por dos o tres
niveles, recoge monedas y llega a la meta, con enemigos sencillos que patrullan.
Encaja porque necesita exactamente las cinco piezas de 0.2: mosaicos (el
nivel), cámara (niveles más anchos que la ventana), animaciones (correr y
saltar), colisiones contra el suelo y las paredes, y sonido (saltar, moneda,
golpe). Igual que Invasores, usaría nombre, arte y sonidos originales.

Esta propuesta es una pregunta abierta (A-008) hasta que el usuario la apruebe.

## Estado a 12 de diciembre de 2026

| ID | Estado | Evidencia |
| --- | --- | --- |
| P02-01 | Cerrada en Linux; escucha real y Windows pendientes | `src/pypex/audio.py`; D-023; `tests/test_audio.py` (7 pruebas, incluido el modo silencioso); Invasores con tres efectos originales (`games/invaders/sounds/`); paso 9 del tutorial; sección `px.audio` en el contrato y la referencia. |
| P02-02 | Propuesta escrita; esperando aprobación (A-008) | Sección anterior. |
| P02-03 a P02-08 | Pendientes | — |
