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
| `pypex.window` | Desde 0.6 (D-050): pantalla completa, título y tamaño con el juego en marcha; pide a `_pygame.Media` la superficie nueva y se la pasa a `graphics`. | Abrir o cerrar la ventana: eso es de `px.run`. |
| `pypex.timer` | Desde 0.6 (D-052): suma los `dt` que el bucle le pasa y mide los FPS del último segundo. | Medir el tiempo real por su cuenta: con `--headless` todo es repetible. |
| `pypex.scene` | Desde 0.5 (D-039): pila de escenas; reparte `update`, la entrada y `draw` entre las funciones del juego y las de las escenas. | Imponer escenas: un juego sin ellas no cambia. Guardar datos del juego. |
| `pypex.keyboard` | Teclas sostenidas (`is_down`) y nombres de tecla para `keypressed` / `keyreleased`. | Leer la cola de eventos por su cuenta. |
| `pypex.rect` | `Rect` para colisión rectangular. | Depender de Pygame. |
| `pypex._pygame` | Adaptador interno: inicializa Pygame, lee eventos, mide el tiempo (o da un `dt` fijo con `--headless`), presenta y cierra. | Conocer el juego. |
| `pypex._hints` | Interno, desde 0.4 (D-037): nombres parecidos, parámetros de las funciones del juego, «¿Quisiste decir…?» y la nota con la línea del juego. | Silenciar o sustituir una excepción. |
| `pypex._stats` | Interno, desde 0.4: la caja de `--stats`, dibujada encima del juego sin tocar el estado de `graphics`. | Cambiar lo que dibuja el juego. |
| `pypex.cli`, `pypex._doctor`, `pypex.__main__` | Desde 0.4 (D-036): el comando `pypex` (`new`, `run`, `doctor`, `version`) y `python -m pypex`. Ejecuta el `main.py` del juego como `python main.py`, con opciones que pasa a `core` por `core._options`. Solo biblioteca estándar. | Ser necesario: `python main.py` sigue funcionando. Formar parte de la API del juego. |
| `pypex/plantilla/` | Desde 0.4: `main.py` y `README.md` que copia `pypex new`; la imagen se dibuja al crear el proyecto. | Contener código importable. |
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
4. `update(dt)` del juego y, desde 0.5, de la escena de arriba (los avisos del paso 2 también van a ella).
5. Se anula el desplazamiento de la cámara (`translate`), se limpia la pantalla con el color de fondo y se llama a `draw()` del juego y, desde 0.5, al de cada escena de la pila, de abajo arriba, anulando el desplazamiento antes de cada una.
6. Con `--stats`, se dibuja la caja de rendimiento encima de todo.
7. Se presenta el fotograma. Con `--frames N`, el bucle termina tras `N` fotogramas.

`px.quit()` termina el bucle al acabar el fotograma en curso. Al salir o ante un error, `run` cierra Pygame y deja `graphics` sin ventana; el error del juego se propaga sin cambios (desde 0.4, con una nota que señala la línea del juego si el error salió del motor, D-037). Antes de abrir la ventana, `run` comprueba los parámetros de las funciones del juego y avisa de nombres mal escritos.

## Estado global

`graphics`, `keyboard` y `audio` guardan estado de módulo (ventana, color, fuente, teclas, volumen), igual que `love.graphics` y `love.keyboard`. Por eso solo hay una ventana por proceso y `run` no puede anidarse. Es una elección deliberada: elimina `self.game.graphics` y las referencias opcionales que había que comprobar en cada método.

## Fuera del núcleo 0.1

Escenas, entidades, física, ratón, mando, serialización, CLI, editor y exportación (el ratón llegó en 0.3 y el comando `pypex` en 0.4). Un juego que necesite escenas puede hacerlas con una variable de estado o con sus propias clases; el motor no las impone. Toda dependencia nueva debe justificar qué aporta y en qué versión.

## Pendiente

- Verificación en Windows y comprobación visual con pantalla real.
- Política de compatibilidad de `get_surface()` antes de cerrar 0.1.
