"""Brinco, el juego de plataformas de referencia de PyPex 0.2.

EN CONSTRUCCIÓN. Ya tiene el nivel 1 (P02-03), la cámara (P02-04) y las
animaciones (P02-05). El personaje aún no salta ni choca: camina sobre su
fila con las flechas hasta que llegue la física (P02-06). El diseño completo
está en docs/diseno-plataformas.md.

Uso::

    python games/platformer/main.py
"""

import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
SOLID = "#B"  # caracteres que serán sólidos en P02-06
PLAYER_SPEED = 160  # px/s, como en el diseño


def strip(sprite, width, height):
    """Recortes de una hoja con los fotogramas en fila, de izquierda a derecha."""
    return [px.graphics.new_quad(i * width, 0, width, height) for i in range(sprite.width // width)]


def load():
    global level, tiles, sheets, frames, font, player, time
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
        "^": px.graphics.new_sprite("assets/spikes.png"),
    }
    # Hojas de animación y sus fotogramas (sección 8 del diseño).
    sheets = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in ("hero", "enemy", "coin", "flag")}
    frames = {
        "hero": strip(sheets["hero"], 24, 32),   # 0 quieto, 1-4 correr, 5 saltar
        "enemy": strip(sheets["enemy"], 32, 32),
        "coin": strip(sheets["coin"], 16, 16),
        "flag": strip(sheets["flag"], 32, 64),
    }
    font = px.graphics.new_font(size=22)
    px.graphics.set_font(font)
    px.graphics.set_background_color(0.45, 0.7, 0.95)

    start = level.cell_rect(*level.find("P")[0])
    player = {"x": start.x + 4, "y": start.y, "facing": 1, "moving": False}
    time = 0.0  # segundos desde el inicio, para las animaciones


def update(dt):
    global time
    time += dt
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    player["moving"] = axis != 0
    if axis:
        player["facing"] = axis
    max_x = level.pixel_width - frames["hero"][0].width
    player["x"] = min(max(player["x"] + axis * PLAYER_SPEED * dt, 0), max_x)


def animation_frame(count, fps, offset=0.0):
    """Índice del fotograma que toca ahora en una animación que se repite."""
    return int((time + offset) * fps) % count


def hero_quad():
    if player["moving"]:
        return frames["hero"][1 + animation_frame(4, 10)]  # correr: fotogramas 1-4
    return frames["hero"][0]


def camera_x():
    """Izquierda de la vista: centrada en el personaje, sin salir del nivel."""
    center = player["x"] + frames["hero"][0].width / 2
    return min(max(center - WIDTH / 2, 0), level.pixel_width - WIDTH)


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    # Todo lo del nivel se dibuja desplazado por la cámara...
    px.graphics.push()
    px.graphics.translate(-round(camera_x()), 0)
    level.draw(tiles)
    for col, row in level.find("o"):
        cell = level.cell_rect(col, row)
        # Cada moneda empieza su giro en un momento distinto.
        quad = frames["coin"][animation_frame(4, 8, offset=col * 0.13)]
        px.graphics.draw(sheets["coin"], cell.x + 8, cell.y + 8, quad=quad)
    for col, row in level.find("e"):
        cell = level.cell_rect(col, row)
        px.graphics.draw(sheets["enemy"], cell.x, cell.y,
                         quad=frames["enemy"][animation_frame(2, 4)], flip_x=True)
    for col, row in level.find("F"):
        cell = level.cell_rect(col, row)
        px.graphics.draw(sheets["flag"], cell.x, cell.y - TILE, quad=frames["flag"][animation_frame(2, 3)])
    # Volteado cuando mira a la izquierda: no hacen falta imágenes extra.
    px.graphics.draw(sheets["hero"], player["x"], player["y"], quad=hero_quad(),
                     flip_x=player["facing"] < 0)
    px.graphics.pop()
    # ...y el marcador, después del pop, queda fijo en la pantalla.
    px.graphics.set_color(0.1, 0.1, 0.2)
    px.graphics.print("BRINCO - nivel 1 (en construccion) - flechas: caminar", 12, 10)


if __name__ == "__main__":
    px.run("Brinco", WIDTH, HEIGHT)
