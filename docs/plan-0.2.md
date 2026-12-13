# Plan de trabajo para PyPex 0.2 — Mecánicas de juego

**Estado:** iniciado el 12 de diciembre de 2026. P02-01 a P02-08 cerradas en Linux;
P02-02 aprobada; el resto pendiente. La 0.1 sigue abierta solo por Windows (P01-05) y la licencia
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

## Segundo juego: Brinco (P02-02, D-024)

Un **juego de plataformas corto**: un personaje que corre y salta por dos o tres
niveles, recoge monedas y llega a la meta, con enemigos sencillos que patrullan.
Encaja porque necesita exactamente las cinco piezas de 0.2: mosaicos (el
nivel), cámara (niveles más anchos que la ventana), animaciones (correr y
saltar), colisiones contra el suelo y las paredes, y sonido (saltar, moneda,
golpe). Igual que Invasores, usaría nombre, arte y sonidos originales.

El usuario aprobó el tipo de juego (A-008 resuelta en D-024). El diseño completo
está en [`diseno-plataformas.md`](diseno-plataformas.md); su sección 9 enumera
lo que el motor debe ofrecer en P02-03 a P02-06.

## Estado a 12 de diciembre de 2026

| ID | Estado | Evidencia |
| --- | --- | --- |
| P02-01 | Cerrada en Linux; escucha real y Windows pendientes | `src/pypex/audio.py`; D-023; `tests/test_audio.py` (7 pruebas, incluido el modo silencioso); Invasores con tres efectos originales (`games/invaders/sounds/`); paso 9 del tutorial; sección `px.audio` en el contrato y la referencia. |
| P02-02 | Cerrada: diseño aprobado por el usuario el 12/12/2026 | `docs/diseno-plataformas.md`: pantallas, controles, física comprobada (salto de 2,8 mosaicos, alcance de 3,5), reglas, puntuación, formato de niveles, animaciones, necesidades del motor, recursos y pruebas. D-024. |
| P02-03 | Cerrada en Linux; Windows pendiente | `src/pypex/tilemap.py`, D-025, `tests/test_tilemap.py` (13 pruebas, con validación de los niveles de Brinco según el diseño); nivel 1 en `games/platformer/levels/1.txt`; cuatro mosaicos originales; `games/platformer/main.py` dibuja la primera pantalla. |
| P02-04 | Cerrada en Linux; Windows pendiente | `translate`, `push`, `pop` y `origin` en `px.graphics` (D-026); `tests/test_camera.py` (9 pruebas); Brinco recorre el nivel 1 con la cámara y el marcador fijo. La cámara sigue un punto provisional movido con las flechas hasta que exista el personaje (P02-06). |
| P02-05 | Cerrada en Linux; Windows pendiente | `new_quad` y `draw(..., quad=, flip_x=)` (D-027); `tests/test_animation.py` (15 pruebas); hojas originales del personaje (6 fotogramas), enemigo (2), moneda (4) y banderín (2); en Brinco giran las monedas, ondea la meta, camina el enemigo y el personaje corre, se gira y se queda quieto. |
| P02-06 | Cerrada en Linux; Windows pendiente | `TileMap.move` y `Hit` (D-028); `tests/test_tile_collision.py` (17 pruebas, varias con `dt` de 1/60 y 0,1). Brinco corre, salta con altura variable, margen al borde y salto anticipado; el salto sube 90 px con cualquier `dt`. Un bot cruzó el nivel 1 hasta la bandera sin caer, en 10,9 s, con `dt` de 1/60, 0,05 y 0,1. |
| P02-07 | Cerrada en Linux; Windows y prueba con teclado real pendientes | Brinco completo en `games/platformer/`: tres niveles (60, 80 y 100 columnas), monedas, escarabajos que patrullan y se pisan, pinchos, 3 vidas con parpadeo, pantallas de inicio, nivel superado, victoria y derrota, y cinco sonidos originales. `tests/test_brinco.py` (16 pruebas) cubre reglas e integración; un bot completa los tres niveles sin perder vidas con `dt` de 1/60 y 0,1. Corrige en el motor la transparencia de `rectangle` y los sonidos usados tras cerrar el juego. |
| P02-08 | Cerrada en Linux; Windows pendiente | `docs/tutorial/brinco.md` (8 pasos) y `examples/tutorial_brinco/` (pasos 1–6 ejecutables con sus imágenes, sonidos y nivel); los pasos 7–8 muestran las partes de `games/platformer/main.py`. `tests/test_tutorial_brinco.py` (10 pruebas) ejecuta cada paso, comprueba que cada línea de código del tutorial existe en los programas reales y que los enlaces apuntan a archivos existentes. Referencia con resumen de novedades de 0.2. |

**Estado de 0.2:** todas las tareas cerradas en Linux. Para dar 0.2 por
terminada faltan, como en 0.1, la verificación en Windows y una prueba manual
de Brinco con teclado real y sonido.
