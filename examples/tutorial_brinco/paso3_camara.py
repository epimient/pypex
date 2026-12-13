# Paso 3: una cámara que sigue al personaje y un marcador fijo.
import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
SOLID = "#dB"  # caracteres que no se pueden atravesar
PLAYER_SPEED = 160   # px/s, sin inercia
GRAVITY = 1500       # px/s²
JUMP_SPEED = 520     # px/s hacia arriba
MAX_FALL = 600       # px/s


def load():
    global level, tiles, player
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
    player = new_player()


def new_player():
    """El personaje en la casilla P, apoyado en su fondo y centrado."""
    cell = level.cell_rect(*level.find("P")[0])
    return {"box": px.Rect(cell.x + 7, cell.bottom - 30, 18, 30), "vy": 0.0, "on_ground": False}


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "space" and player["on_ground"]:
        player["vy"] = -JUMP_SPEED


def update(dt):
    global player
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    # Se avanza con la velocidad media del fotograma (la de antes y la de
    # después de la gravedad): así el salto sube lo mismo a 60 que a 10 FPS.
    old_vy = player["vy"]
    player["vy"] = min(old_vy + GRAVITY * dt, MAX_FALL)
    dy = (old_vy + player["vy"]) / 2 * dt
    hit = level.move(player["box"], axis * PLAYER_SPEED * dt, dy, solid=SOLID)
    if hit.bottom or hit.top:
        player["vy"] = 0.0
    player["on_ground"] = hit.bottom
    box = player["box"]
    # Bordes del nivel: no se sale por los lados.
    box.x = min(max(box.x, 0), level.pixel_width - box.width)
    if box.top > level.pixel_height:
        player = new_player()  # cayó por un hueco: vuelve al principio


def camera_x():
    """Izquierda de la vista: centrada en el personaje, sin salir del nivel."""
    center = player["box"].x + player["box"].width / 2
    return min(max(center - WIDTH / 2, 0), level.pixel_width - WIDTH)


def draw():
    # Todo lo del nivel se dibuja desplazado por la cámara...
    px.graphics.push()
    px.graphics.translate(-round(camera_x()), 0)
    level.draw(tiles)
    box = player["box"]
    px.graphics.set_color(1, 0.6, 0.2)
    px.graphics.rectangle("fill", box.x, box.y, box.width, box.height)
    px.graphics.pop()
    # ...y el marcador, después del pop, queda fijo en la pantalla.
    px.graphics.set_color(0.1, 0.1, 0.2)
    px.graphics.print("BRINCO", 14, 10)


px.run("Paso 3: la cámara", WIDTH, HEIGHT)
