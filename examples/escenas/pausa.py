"""Escena de pausa, encima de la partida."""

import pypex as px


def keypressed(key):
    if key == "escape":
        px.scene.pop()         # la partida sigue justo donde estaba


def draw():
    px.graphics.set_color(0, 0, 0, 0.6)
    px.graphics.rectangle("fill", 0, 0, 640, 480)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf("PAUSA", 0, 220, 640, "center")
