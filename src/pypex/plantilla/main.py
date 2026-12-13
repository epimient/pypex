"""Mi juego, hecho con PyPex.

Ejecútalo con «pypex run» dentro de esta carpeta o con «python main.py».
Flechas o WASD para moverse; Escape para salir.
"""

import pypex as px

WIDTH, HEIGHT = 640, 480
SPEED = 200  # píxeles por segundo


def load():
    """Se llama una vez, con la ventana ya abierta: carga aquí imágenes y sonidos."""
    global player, x, y
    px.graphics.set_background_color(0.12, 0.14, 0.2)
    player = px.graphics.new_sprite("assets/player.png")
    x = (WIDTH - player.width) / 2
    y = (HEIGHT - player.height) / 2


def update(dt):
    """Se llama en cada fotograma; dt son los segundos desde el anterior."""
    global x, y
    if px.keyboard.is_down("left", "a"):
        x -= SPEED * dt
    if px.keyboard.is_down("right", "d"):
        x += SPEED * dt
    if px.keyboard.is_down("up", "w"):
        y -= SPEED * dt
    if px.keyboard.is_down("down", "s"):
        y += SPEED * dt
    # Que no salga de la ventana.
    x = min(max(x, 0), WIDTH - player.width)
    y = min(max(y, 0), HEIGHT - player.height)


def draw():
    """Se llama en cada fotograma, con la pantalla ya limpia."""
    px.graphics.print("Muévete con las flechas. Escape para salir.", 16, 12)
    px.graphics.draw(player, x, y)


def keypressed(key):
    """Se llama una vez al pulsar una tecla."""
    if key == "escape":
        px.quit()


px.run("Mi juego", WIDTH, HEIGHT)
