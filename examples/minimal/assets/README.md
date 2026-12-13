# Recursos del ejemplo mínimo

## `player.png`

- **Qué es:** nave de 32×32 píxeles con fondo transparente.
- **Origen:** generada por `generate_player.py` con primitivas de Pygame
  (`polygon`, `circle`, `rect`). No contiene material de terceros.
- **Cómo se regenera:** `python examples/minimal/assets/generate_player.py`.
- **Uso:** `graphics.new_sprite("assets/player.png")` desde
  `examples/minimal/main.py`, con la raíz en el directorio del script.
- **Licencia:** CC0 1.0 para la imagen y 0BSD para el script que la genera
  (D-040, `docs/licencia.md`).
