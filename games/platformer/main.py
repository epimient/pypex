"""Brinco, el juego de plataformas de referencia de PyPex 0.2.

EN CONSTRUCCIÓN. Ya tiene el nivel 1 (P02-03), la cámara (P02-04), las
animaciones (P02-05) y el movimiento con saltos y choques (P02-06). Faltan
monedas, enemigos, vidas y pantallas (P02-07). El diseño completo está en
docs/diseno-plataformas.md.

Uso::

    python games/platformer/main.py
"""

import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
SOLID = "#B"  # caracteres que no se pueden atravesar

# Movimiento (sección 4 del diseño).
PLAYER_SPEED = 160   # px/s, sin inercia
GRAVITY = 1500       # px/s²
JUMP_SPEED = 520     # px/s hacia arriba
MAX_FALL = 600       # px/s
JUMP_CUT = 0.5       # al soltar el salto mientras sube, la velocidad se reduce
COYOTE_TIME = 0.1    # s para saltar después de dejar el suelo
JUMP_BUFFER = 0.1    # s que se recuerda una pulsación antes de aterrizar
JUMP_KEYS = ("space", "up", "w")

# La caja de choque es algo más estrecha que el dibujo de 24×32.
BOX_WIDTH, BOX_HEIGHT = 16, 30
SPRITE_DX, SPRITE_DY = -4, -2  # dónde se dibuja la imagen respecto a la caja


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

    time = 0.0  # segundos desde el inicio, para las animaciones
    player = new_player()


def new_player():
    """El personaje en la casilla P, apoyado en su fondo y centrado."""
    cell = level.cell_rect(*level.find("P")[0])
    box = px.Rect(cell.x + (TILE - BOX_WIDTH) / 2, cell.bottom - BOX_HEIGHT, BOX_WIDTH, BOX_HEIGHT)
    return {
        "box": box,
        "vy": 0.0,
        "facing": 1,
        "moving": False,
        "on_ground": False,
        "since_ground": 0.0,          # tiempo desde que pisó suelo por última vez
        "since_jump_press": 99.0,     # tiempo desde la última pulsación de salto
    }


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key in JUMP_KEYS:
        player["since_jump_press"] = 0.0


def keyreleased(key):
    # Salto de altura variable: soltar pronto corta la subida.
    if key in JUMP_KEYS and player["vy"] < 0 and not px.keyboard.is_down(*JUMP_KEYS):
        player["vy"] *= JUMP_CUT


def update(dt):
    global time, player
    time += dt
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    player["moving"] = axis != 0
    if axis:
        player["facing"] = axis

    # Saltar si hay una pulsación reciente y se pisa suelo (o se pisaba hace poco).
    player["since_ground"] += dt
    player["since_jump_press"] += dt
    if player["since_jump_press"] <= JUMP_BUFFER and player["since_ground"] <= COYOTE_TIME:
        player["vy"] = -JUMP_SPEED
        player["since_jump_press"] = player["since_ground"] = 99.0

    # Se avanza con la velocidad media del fotograma (la de antes y la de
    # después de la gravedad): así el salto sube lo mismo a 60 que a 10 FPS.
    old_vy = player["vy"]
    player["vy"] = min(old_vy + GRAVITY * dt, MAX_FALL)
    dy = (old_vy + player["vy"]) / 2 * dt
    box = player["box"]
    hit = level.move(box, axis * PLAYER_SPEED * dt, dy, solid=SOLID)
    if hit.bottom or hit.top:
        player["vy"] = 0.0
    player["on_ground"] = hit.bottom
    if hit.bottom:
        player["since_ground"] = 0.0
    # Bordes del nivel: no se sale por los lados.
    box.x = min(max(box.x, 0), level.pixel_width - box.width)
    # Caer por debajo del nivel: por ahora reaparece al principio (las vidas
    # llegan en P02-07).
    if box.top > level.pixel_height:
        player = new_player()


def animation_frame(count, fps, offset=0.0):
    """Índice del fotograma que toca ahora en una animación que se repite."""
    return int((time + offset) * fps) % count


def hero_quad():
    if not player["on_ground"]:
        return frames["hero"][5]  # en el aire
    if player["moving"]:
        return frames["hero"][1 + animation_frame(4, 10)]  # correr: fotogramas 1-4
    return frames["hero"][0]


def camera_x():
    """Izquierda de la vista: centrada en el personaje, sin salir del nivel."""
    center = player["box"].x + BOX_WIDTH / 2
    return min(max(center - WIDTH / 2, 0), level.pixel_width - WIDTH)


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
    box = player["box"]
    px.graphics.draw(sheets["hero"], box.x + SPRITE_DX, box.y + SPRITE_DY, quad=hero_quad(),
                     flip_x=player["facing"] < 0)
    px.graphics.pop()
    # ...y el marcador, después del pop, queda fijo en la pantalla.
    px.graphics.set_color(0.1, 0.1, 0.2)
    px.graphics.print("BRINCO - nivel 1 (en construccion) - flechas y espacio", 12, 10)


if __name__ == "__main__":
    px.run("Brinco", WIDTH, HEIGHT)
