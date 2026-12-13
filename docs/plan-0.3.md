# Plan de trabajo para PyPex 0.3 — Sistemas avanzados

**Estado:** propuesto el 12 de diciembre de 2026 (P03-01). El tercer juego,
Fortín, está diseñado en [`diseno-defensa.md`](diseno-defensa.md) y espera la
aprobación del usuario (A-009). No se ha escrito código de 0.3.

**Antes de empezar a programar** conviene cerrar la verificación en Windows de
0.1 y 0.2 (P01-05): cada versión que se añade encima encarece descubrir un
fallo de plataforma. El diseño (P03-01 y P03-02) es solo documentación y puede
avanzar en paralelo. La licencia (P00-07) sigue bloqueando cualquier
publicación.

## Objetivo

Según el [plan maestro](../PLAN_MAESTRO_PYPEX.md), 0.3 añade «componentes
reutilizables si hacen falta, físicas opcionales, partículas, UI y
navegación». Criterio de salida: **cada sistema tiene un caso de uso real,
límites claros y prueba de integración**.

Se repite el método de 0.1 y 0.2: un **tercer juego de referencia** decide qué
API hace falta. Lo que el juego no necesite no entra en 0.3, aunque figure en
el plan maestro; se registra como decisión y queda para más adelante. Todas
las piezas siguen la filosofía de LÖVE de D-022: módulos y funciones, sin
clases obligatorias ni registros.

## Lo que se espera añadir

| Sistema | Por qué lo pide Fortín | Forma prevista (al estilo de LÖVE) |
| --- | --- | --- |
| Ratón | Colocar torres en casillas, pulsar botones | `px.mouse.get_position()`, `px.mouse.is_down(button)` y las funciones del juego `mousepressed(x, y, button)` y `mousereleased(x, y, button)`, como `love.mouse` y `love.mousepressed` |
| Formas | Círculo de alcance de cada torre, barras de vida | `px.graphics.circle(mode, x, y, radius)` y `px.graphics.line(x1, y1, x2, y2)`, como en LÖVE |
| Búsqueda de caminos | Los enemigos rodean las torres que coloca el jugador | `level.find_path(start, goal, solid)` sobre el `TileMap` que ya existe |
| Partículas | Explosiones, polvo al morir, chispas en el castillo | Un emisor sencillo: crear, emitir, actualizar y dibujar |
| Interfaz | Botones, menú de pausa, panel de torres | Lo **mínimo** en el motor (texto alineado, como `love.graphics.printf`); los botones se hacen en el juego con `Rect` y el ratón, y los enseña el tutorial |
| Física | Fortín no la necesita | Ver P03-07: se propone **no** incluirla en 0.3 |

«Componentes reutilizables» tampoco aparece en Fortín: con funciones,
diccionarios y listas basta, como en los dos juegos anteriores. No se crea
ningún sistema de componentes (D-022).

## Tareas

| ID | Tarea y entrega | Depende de | Criterio de aceptación |
| --- | --- | --- | --- |
| P03-01 | Plan de 0.3. | P02-08 | Este documento, enlazado desde el README y el plan maestro. |
| P03-02 | Diseñar el tercer juego de referencia. | P03-01 | Una página con pantallas, controles, reglas, mapas, oleadas, recursos y lo que el motor debe ofrecer, aprobada por el usuario. |
| P03-03 | Ratón y formas: `px.mouse`, `mousepressed`, `mousereleased`, `circle` y `line`. | P03-02 | Se sabe qué casilla está bajo el puntero y se reacciona a un clic; se dibujan círculos y líneas con transparencia; teclas y ratón conviven; el ratón se suelta al perder el foco, igual que el teclado. |
| P03-04 | Búsqueda de caminos en mosaicos. | P03-02 | `find_path` devuelve el camino más corto en 4 direcciones o `None`; el resultado es siempre el mismo para el mismo mapa; un mapa de 30×20 se resuelve muy por debajo de un fotograma. |
| P03-05 | Partículas. | P03-02 | Un emisor lanza partículas con velocidad, vida y color que se desvanecen; muchas a la vez no bajan de 60 FPS en el equipo de pruebas; funcionan con la cámara. |
| P03-06 | Ayudas de interfaz. | P03-03 | Solo lo que Fortín demuestre necesario (previsto: texto alineado en un ancho). El juego tiene botones, panel y menú de pausa hechos con la API pública. |
| P03-07 | Decisión sobre la física. | P03-02 | Decisión registrada: no incluirla en 0.3 (propuesta) o, si el usuario la pide, un alcance concreto con su caso de uso. |
| P03-08 | Implementar el tercer juego. | P03-03 a P03-06 | Se puede empezar, jugar los dos mapas, ganar, perder, pausar y reiniciar usando solo la API pública; un bot completa los dos mapas. |
| P03-09 | Tutorial y referencia de 0.3. | P03-08 | Una persona puede reconstruir Fortín siguiendo solo la documentación; prueba de que el código del tutorial existe en los programas reales. |

## Tercer juego: Fortín (P03-02, propuesto)

Un **juego de defensa de torres** con vista desde arriba. Los enemigos salen por
un lado del mapa y buscan el camino más corto hasta el castillo. El jugador
coloca torres con el ratón, y esas torres **cambian el camino**: los enemigos
lo recalculan y las rodean. Encaja porque necesita búsqueda de caminos, ratón,
interfaz y partículas, y no necesita física, lo que también es una respuesta
útil para 0.3. Nombre, arte y sonidos serán originales.

El diseño completo está en [`diseno-defensa.md`](diseno-defensa.md); su
sección 10 enumera lo que el motor debe ofrecer.

## Fuera de alcance en 0.3

Física general (salvo que el usuario la pida en P03-07), sistema de componentes
o entidades, mando, pantalla táctil, red, guardado de partidas, editor de
mapas, rotación de imágenes (Fortín no la necesita) y herramientas de 0.4.

## Estado a 12 de diciembre de 2026

| ID | Estado | Evidencia |
| --- | --- | --- |
| P03-01 | Escrito; revisión del usuario pendiente | Este documento. |
| P03-02 | Diseño escrito; aprobación del usuario pendiente (A-009) | [`diseno-defensa.md`](diseno-defensa.md) |
| P03-03 a P03-09 | Pendientes | Se empieza tras aprobar el diseño; se recomienda cerrar antes Windows (P01-05). |
