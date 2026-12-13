# Paso 1: cargar un nivel escrito como texto y dibujarlo.
import pypex as px

TILE = 32
SOLID = "#dB"  # caracteres que no se pueden atravesar


def load():
    global level, tiles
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
        "B": px.graphics.new_sprite("assets/stone.png"),
    }
    px.graphics.set_background_color(0.45, 0.7, 0.95)


def draw():
    level.draw(tiles)


px.run("Paso 1: el nivel", 640, 480)
