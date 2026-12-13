# Arquitectura de PyPex

**Estado:** vigente desde D-022 (API al estilo de LÖVE). Sustituye a la arquitectura de `Game`, `Scene` y `Entity`.

## Principio

El motor es pequeño y el juego manda. PyPex abre la ventana, mueve el bucle y ofrece módulos para dibujar y leer el teclado. Cómo se organiza el juego (pantallas, enemigos, puntuación) es decisión de quien lo escribe, como en LÖVE.

## Piezas

| Módulo | Responsabilidad | No debe |
| --- | --- | --- |
| `pypex.core` | `run()` y `quit()`: busca las funciones del juego, abre la ventana, repite el fotograma y cierra Pygame siempre. | Conocer reglas del juego. |
| `pypex.graphics` | Colores, formas, sprites, fuentes y texto sobre la ventana. Resuelve rutas desde la carpeta del juego. | Presentar el fotograma ni abrir la ventana. |
| `pypex.audio` | Carga y reproducción de sonidos; modo silencioso sin salida de audio (D-023, desde 0.2). | Fallar si no hay tarjeta de sonido. |
| `pypex.particles` | Sistemas de partículas: emitir, mover, desvanecer; se dibujan con `px.graphics.draw` (D-034, desde 0.3). | Choques o física de partículas. |
| `pypex.tilemap` | Mapas de mosaicos como texto: consulta, cambio y dibujo de lo visible (D-025, desde 0.2). | Decidir qué es sólido o qué significa cada carácter. |
| `pypex.mouse` | Posición del puntero, botones sostenidos y avisos `mousepressed` / `mousereleased` (D-032, desde 0.3). | Leer la cola de eventos por su cuenta. |
| `pypex.keyboard` | Teclas sostenidas (`is_down`) y nombres de tecla para `keypressed` / `keyreleased`. | Leer la cola de eventos por su cuenta. |
| `pypex.rect` | `Rect` para colisión rectangular. | Depender de Pygame. |
| `pypex._pygame` | Adaptador interno: inicializa Pygame, lee eventos, mide el tiempo, presenta y cierra. | Conocer el juego. |
| Juego | Funciones `load`, `update`, `draw`, `keypressed`, `keyreleased` y su propio estado. | Controlar el bucle ni presentar. |
| Studio futuro | Edición visual. | Ser necesario para ejecutar un juego. |

```mermaid
flowchart LR
  Juego[Juego: load / update / draw] --> Run[px.run]
  Juego --> G[px.graphics]
  Juego --> K[px.keyboard]
  Juego --> MO[px.mouse]
  Juego --> AU[px.audio]
  Juego --> TM[px.tilemap]
  TM --> G
  TM --> R
  AU --> PG
  Juego --> R[px.Rect]
  Run --> G
  Run --> K
  Run --> A[Adaptador Pygame]
  G --> PG[Pygame]
  K --> PG
  A --> PG
```

## Flujo de un fotograma

1. El adaptador lee los eventos. Si se cerró la ventana, el bucle termina.
2. `keyboard` y `mouse` actualizan teclas y botones sostenidos, y el motor llama a `keypressed` / `keyreleased` / `mousepressed` / `mousereleased` en el orden en que llegaron los eventos.
3. Se calcula `dt`, limitado a 0,1 s.
4. `update(dt)`.
5. Se anula el desplazamiento de la cámara (`translate`), se limpia la pantalla con el color de fondo y se llama a `draw()`.
6. Se presenta el fotograma.

`px.quit()` termina el bucle al acabar el fotograma en curso. Al salir o ante un error, `run` cierra Pygame y deja `graphics` sin ventana; el error del juego se propaga sin cambios.

## Estado global

`graphics`, `keyboard` y `audio` guardan estado de módulo (ventana, color, fuente, teclas, volumen), igual que `love.graphics` y `love.keyboard`. Por eso solo hay una ventana por proceso y `run` no puede anidarse. Es una elección deliberada: elimina `self.game.graphics` y las referencias opcionales que había que comprobar en cada método.

## Fuera del núcleo 0.1

Escenas, entidades, física, ratón, mando, serialización, CLI, editor y exportación. Un juego que necesite escenas puede hacerlas con una variable de estado o con sus propias clases; el motor no las impone. Toda dependencia nueva debe justificar qué aporta y en qué versión.

## Pendiente

- Verificación en Windows y comprobación visual con pantalla real.
- Política de compatibilidad de `get_surface()` antes de cerrar 0.1.
