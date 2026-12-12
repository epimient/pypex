# Recursos del ejemplo mínimo

## `player.png`

- **Qué es:** nave de 32×32 píxeles con fondo transparente.
- **Origen:** generada por `generate_player.py` con primitivas de Pygame
  (`polygon`, `circle`, `rect`). No contiene material de terceros.
- **Cómo se regenera:** `python examples/minimal/assets/generate_player.py`.
- **Uso:** `graphics.new_sprite("assets/player.png")` desde
  `examples/minimal/main.py`, con la raíz en el directorio del script.
- **Licencia:** GPL-3.0-only con el permiso adicional de PyPex, igual que el
  motor y los ejemplos. El permiso adicional permite incorporar el recurso a un
  juego propio, pero no relicencia los recursos tal como se distribuyen aquí.
  Ver `docs/licencia.md`; el texto sigue pendiente de revisión legal (P00-07).
