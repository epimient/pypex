# Invasores de PyPex

Juego de referencia de PyPex 0.1. La partida usa 4 filas de 8 enemigos, 3 vidas
y una bala propia activa. No necesita audio, barreras ni archivos de
puntuación. Las reglas completas están en [el diseño](../../docs/diseno-space-invaders.md).

## Ejecutar

Primero, una sola vez, crea el entorno e instala PyPex (trae `pygame-ce`):

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"   # desde la raíz del repositorio
```

Después, en cada terminal nueva, activa el entorno y ejecuta:

```bash
source .venv/bin/activate
python games/invaders/main.py
```

Sin activar el entorno también funciona `.venv/bin/python games/invaders/main.py`.
Si ves `ModuleNotFoundError: No module named 'pypex'` o `'pygame'`, estás usando
el Python del sistema en lugar del de `.venv`.

Flechas o `A`/`D` mueven la nave; Espacio dispara y empieza o reinicia la
partida (en el resultado, tras 1 s para que no se salte sin querer); Escape cierra el juego. Una victoria exige destruir los 32 enemigos.
Se pierde al agotar las vidas o cuando un enemigo alcanza la línea de defensa.

## Cómo está hecho

Todo el juego está en `main.py`, al estilo de un `main.lua` de LÖVE:

- Constantes y reglas puras arriba (`points_for_row`, `formation_speed`, `fire_interval`).
- `state` indica la pantalla: `"start"`, `"play"` o `"result"`. No hay clases de escena.
- La nave, los enemigos y las balas son diccionarios (`{"x": ..., "y": ...}`) en listas.
- `load()` carga imágenes y fuente, `keypressed(key)` empieza o sale, `update(dt)` mueve y comprueba choques con `px.Rect`, y `draw()` pinta según `state`.
- `assets/` contiene los gráficos originales y su generador reproducible.
- `sounds/` contiene tres efectos originales (disparo, explosión, impacto) y su generador; se añadieron en 0.2 con `px.audio` (D-023). Sin salida de audio el juego funciona en silencio.

El juego solo usa `pypex` (`px.run`, `px.graphics`, `px.keyboard`, `px.audio`, `px.Rect`);
no maneja la ventana, los eventos ni la presentación de fotogramas.
