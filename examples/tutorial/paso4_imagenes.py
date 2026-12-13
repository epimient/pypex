# Paso 4: cambiar los rectángulos por imágenes cargadas en load().
import pypex as px

WIDTH, HEIGHT = 640, 480
PLAYER_SPEED = 220
PLAYER_BULLET_SPEED = 330

player = {"x": 304, "y": 424}
bullet = None


def load():
    # load() se llama una vez, con la ventana abierta. Las rutas son relativas
    # a la carpeta de este archivo.
    global images
    images = {
        "player": px.graphics.new_sprite("assets/player.png"),
        "bullet_player": px.graphics.new_sprite("assets/bullet_player.png"),
    }


def update(dt):
    global bullet
    if px.keyboard.is_down("left", "a"):
        player["x"] -= PLAYER_SPEED * dt
    if px.keyboard.is_down("right", "d"):
        player["x"] += PLAYER_SPEED * dt
    # Ahora usamos el ancho real de la imagen en lugar de escribir 32.
    player["x"] = min(max(player["x"], 0), WIDTH - images["player"].width)

    if bullet is None and px.keyboard.is_down("space"):
        bullet = {"x": player["x"] + 14, "y": player["y"] - images["bullet_player"].height}

    if bullet is not None:
        bullet["y"] -= PLAYER_BULLET_SPEED * dt
        if bullet["y"] < -images["bullet_player"].height:
            bullet = None


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    px.graphics.draw(images["player"], player["x"], player["y"])
    if bullet is not None:
        px.graphics.draw(images["bullet_player"], bullet["x"], bullet["y"])


px.run("Paso 4: imágenes", WIDTH, HEIGHT)
