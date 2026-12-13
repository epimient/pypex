"""Escena del título."""

import juego
import pypex as px
import estado


def draw():
    px.graphics.printf("MONEDAS", 0, 160, 640, "center")
    px.graphics.printf("Pulsa Intro para jugar", 0, 220, 640, "center")
    px.graphics.printf(f"Récord: {estado.record}", 0, 260, 640, "center")


def keypressed(key):
    if key == "return":
        px.scene.switch(juego, segundos=20)
    elif key == "escape":
        px.quit()
