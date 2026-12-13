"""Brinco, el juego de plataformas de referencia de PyPex 0.2.

EN CONSTRUCCIÓN. Por ahora (P02-03) solo carga el nivel 1 y dibuja su
primera pantalla; el diseño completo está en docs/diseno-plataformas.md.

Uso::

    python games/platformer/main.py
"""

import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
SOLID = "#B"  # caracteres que serán sólidos en P02-06


def load():
    global level, tiles, font
    level = px.tilemap.load("levels/1.txt", tile_size=TILE)
    # Un "#" con otro sólido encima se dibuja como tierra ("d"); si no, hierba.
    # Primero se decide y después se cambia: si se cambiara mientras se recorre,
    # la fila de abajo vería una "d" encima en lugar de un "#".
    covered = [(col, row) for col, row in level.find("#") if level.get(col, row - 1) in SOLID]
    for col, row in covered:
        level.set(col, row, "d")
    tiles = {
        "#": px.graphics.new_sprite("assets/grass.png"),
        "d": px.graphics.new_sprite("assets/dirt.png"),
        "B": px.graphics.new_sprite("assets/brick.png"),
        "^": px.graphics.new_sprite("assets/spikes.png"),
    }
    font = px.graphics.new_font(size=22)
    px.graphics.set_font(font)
    px.graphics.set_background_color(0.45, 0.7, 0.95)


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    level.draw(tiles)
    # Marcadores provisionales para lo que aún no tiene imagen (P02-05).
    for char, color in (("o", (1, 0.85, 0.2)), ("e", (0.8, 0.2, 0.3)),
                        ("P", (0.2, 0.4, 1)), ("F", (1, 1, 1))):
        px.graphics.set_color(*color)
        for col, row in level.find(char):
            rect = level.cell_rect(col, row)
            px.graphics.rectangle("fill", rect.x + 8, rect.y + 8, 16, 16)
    px.graphics.set_color(0.1, 0.1, 0.2)
    px.graphics.print("BRINCO - nivel 1 (en construccion)", 12, 10)


if __name__ == "__main__":
    px.run("Brinco", WIDTH, HEIGHT)
