"""Brinco, el juego de plataformas de referencia de PyPex 0.2.

EN CONSTRUCCIÓN. Por ahora carga el nivel 1 (P02-03) y lo recorre con la
cámara (P02-04): las flechas mueven el punto que sigue la cámara, que más
adelante será el personaje. El diseño completo está en
docs/diseno-plataformas.md.

Uso::

    python games/platformer/main.py
"""

import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
SOLID = "#B"  # caracteres que serán sólidos en P02-06
FOCUS_SPEED = 300  # px/s del punto provisional que sigue la cámara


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
    # Punto que sigue la cámara; empieza en el inicio del jugador.
    global focus_x
    focus_x = level.cell_rect(*level.find("P")[0]).x


def update(dt):
    global focus_x
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    focus_x = min(max(focus_x + axis * FOCUS_SPEED * dt, 0), level.pixel_width)


def camera_x():
    """Izquierda de la vista: centrada en el punto seguido, sin salir del nivel."""
    return min(max(focus_x - WIDTH / 2, 0), level.pixel_width - WIDTH)


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    # Todo lo del nivel se dibuja desplazado por la cámara...
    px.graphics.push()
    px.graphics.translate(-round(camera_x()), 0)
    level.draw(tiles)
    # Marcadores provisionales para lo que aún no tiene imagen (P02-05).
    for char, color in (("o", (1, 0.85, 0.2)), ("e", (0.8, 0.2, 0.3)),
                        ("P", (0.2, 0.4, 1)), ("F", (1, 1, 1))):
        px.graphics.set_color(*color)
        for col, row in level.find(char):
            rect = level.cell_rect(col, row)
            px.graphics.rectangle("fill", rect.x + 8, rect.y + 8, 16, 16)
    px.graphics.set_color(1, 1, 1)
    px.graphics.rectangle("line", focus_x - 4, 200, 8, 8)  # punto seguido
    px.graphics.pop()
    # ...y el marcador, después del pop, queda fijo en la pantalla.
    px.graphics.set_color(0.1, 0.1, 0.2)
    px.graphics.print("BRINCO - nivel 1 (en construccion) - flechas: mover", 12, 10)


if __name__ == "__main__":
    px.run("Brinco", WIDTH, HEIGHT)
