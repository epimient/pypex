# Paso 2: una nave (de momento, un rectángulo) que se mueve con el teclado.
import pypex as px

WIDTH, HEIGHT = 640, 480
PLAYER_SPEED = 220  # píxeles por segundo

# Un diccionario guarda los datos de la nave. Como solo cambiamos su contenido,
# las funciones pueden modificarlo sin escribir "global".
player = {"x": 304, "y": 424}


def update(dt):
    # dt son los segundos desde el fotograma anterior: así la velocidad es la
    # misma en un ordenador rápido y en uno lento.
    if px.keyboard.is_down("left", "a"):
        player["x"] -= PLAYER_SPEED * dt
    if px.keyboard.is_down("right", "d"):
        player["x"] += PLAYER_SPEED * dt
    # No dejar que salga de la pantalla.
    player["x"] = min(max(player["x"], 0), WIDTH - 32)


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    px.graphics.set_color(0.2, 0.8, 1)
    px.graphics.rectangle("fill", player["x"], player["y"], 32, 32)


px.run("Paso 2: mover la nave", WIDTH, HEIGHT)
