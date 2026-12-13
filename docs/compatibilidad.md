# Compatibilidad verificada

Registro de sistemas, versiones y comprobaciones reales del prototipo 0.0 y del juego de referencia 0.1.
Una casilla solo se marca cuando existe una ejecución reproducible; el resto
queda como pendiente explícito.

## Matriz

| Componente | Valor |
| --- | --- |
| Sistema operativo | Linux · Ubuntu 24.04 · kernel `7.0.0-44-generic` · `x86_64` |
| Python | 3.12.3 |
| Pygame | `pygame-ce 2.5.8` (SDL 2.32.10), wheel `cp312 manylinux_x86_64` |
| Paquete | `pypex 0.0.0` instalado en modo editable y wheel |
| Fecha de la evidencia | 12 de diciembre de 2026 |

Dependencia declarada: `pygame-ce>=2.5.8,<2.6` y `requires-python>=3.10`
(decisión D-010). `pygame-ce` es LGPL-2.1, compatible con la licencia objetivo
GPL-3.0-only del motor.

## Comprobaciones automáticas

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

- *Registro anterior a D-022 (API de clases, ya retirada):* 79 pruebas superadas en `pytest 8.4.2`, sin pantalla real
  (`SDL_VIDEODRIVER=dummy`).
- La suite cubre la cancelación de una transición pendiente al volver a pedir
  la escena activa, la desvinculación tras fallos en `start`, `update` y `stop`,
  y la conservación del error original cuando también falla el cierre (D-019).
- Cuatro pruebas de `tests/test_invaders.py` cubren reglas de puntuación,
  transición de inicio a partida, victoria y reinicio, movimiento, disparo
  único e invulnerabilidad. La ejecución
  `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m games.invaders.main --frames 3`
  terminó con código 0 en Linux.
- Construcción e instalación del wheel `pypex-0.0.0-py3-none-any.whl` en un
  entorno virtual limpio; importación y ejecución de un `Game` con sprite y
  texto cargados desde el ejemplo, correctas.

## Comprobaciones manuales

| Comprobación | Linux | Windows |
| --- | --- | --- |
| Instalación del paquete en entorno limpio | Hecha | Pendiente |
| Ejemplo `examples/minimal/main.py` abre y cierra sin error | Hecha (ejecución de 5 fotogramas) | Pendiente |
| Juego `games/invaders/main.py` inicia y cierra (antes con `--frames 3`; desde D-022, con `tests/test_invaders.py`) | Hecha sin pantalla real | Pendiente |
| Juego: inicio, victoria, resultado y reinicio | Verificado por prueba automatizada; el usuario confirmó que el juego funciona en su equipo (12/12/2026) | Pendiente |
| Confirmación visual de la ventana, la nave con sprite y la puntuación | Hecha: confirmada por el usuario con `.venv` (12/12/2026) | Pendiente |
| Sprite, texto y transparencia | Verificado por píxeles en pruebas automáticas; revisión humana pendiente | Pendiente |
| Movimiento con flechas o `A`/`D` y cierre con `Escape` (entrada física) | Hecha: el usuario jugó con teclado real (12/12/2026); además, teclas simuladas sobre la pantalla real | Pendiente |
| Cierre con el botón de la ventana | Pendiente (la ruta `QUIT` tiene prueba automática) | Pendiente |
| Audio (0.2): carga, reproducción y modo silencioso | Verificado por pruebas con `SDL_AUDIODRIVER=dummy`; escucha real pendiente | Pendiente |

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
