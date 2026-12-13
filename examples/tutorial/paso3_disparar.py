# Paso 3: disparar. Solo puede haber una bala propia en pantalla.
import pypex as px

WIDTH, HEIGHT = 640, 480
PLAYER_SPEED = 220
PLAYER_BULLET_SPEED = 330

player = {"x": 304, "y": 424}
bullet = None  # None significa "no hay bala"


def update(dt):
    global bullet  # necesario porque a veces sustituimos la bala entera
    if px.keyboard.is_down("left", "a"):
        player["x"] -= PLAYER_SPEED * dt
    if px.keyboard.is_down("right", "d"):
        player["x"] += PLAYER_SPEED * dt
    player["x"] = min(max(player["x"], 0), WIDTH - 32)

    # Disparar mientras se mantiene Espacio, si no hay otra bala.
    if bullet is None and px.keyboard.is_down("space"):
        bullet = {"x": player["x"] + 14, "y": player["y"] - 12}

    if bullet is not None:
        bullet["y"] -= PLAYER_BULLET_SPEED * dt
        if bullet["y"] < -12:  # salió por arriba
            bullet = None


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    px.graphics.set_color(0.2, 0.8, 1)
    px.graphics.rectangle("fill", player["x"], player["y"], 32, 32)
    if bullet is not None:
        px.graphics.set_color(1, 1, 0.4)
        px.graphics.rectangle("fill", bullet["x"], bullet["y"], 4, 12)


px.run("Paso 3: disparar", WIDTH, HEIGHT)
