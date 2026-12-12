# Recursos del ejemplo mínimo

## `player.png`

- **Qué es:** nave de 32×32 píxeles con fondo transparente.
- **Origen:** generada por `generate_player.py` con primitivas de Pygame
  (`polygon`, `circle`, `rect`). No contiene material de terceros.
- **Cómo se regenera:** `python examples/minimal/assets/generate_player.py`.
- **Uso:** `graphics.new_sprite("assets/player.png")` desde
  `examples/minimal/main.py`, con la raíz en el directorio del script.
- **Licencia:** la del repositorio, pendiente de cerrar en P00-07. No se
  declara una licencia distinta para este recurso.
