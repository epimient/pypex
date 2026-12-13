"""Ejemplo mínimo de PyPex: mueve la nave con las flechas o A/D; Escape sale.

Uso::

    python examples/minimal/main.py
"""

import pypex as px

SPEED = 220


def load():
    global ship, font, x
    ship = px.graphics.new_sprite("assets/player.png")
    font = px.graphics.new_font(size=20)
    x = 120


def update(dt):
    global x
    if px.keyboard.is_down("left", "a"):
        x -= SPEED * dt
    if px.keyboard.is_down("right", "d"):
        x += SPEED * dt
    x = min(max(x, 0), px.graphics.get_width() - ship.width)


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    px.graphics.set_color(0.35, 0.35, 0.45)
    px.graphics.rectangle("line", 40, 40, 560, 400)
    px.graphics.set_color(1, 1, 1)
    px.graphics.set_font(font)
    px.graphics.print("Puntos: 0", 16, 12)
    px.graphics.draw(ship, x, 140)


if __name__ == "__main__":
    px.run("PyPex — ejemplo mínimo", 640, 480)
