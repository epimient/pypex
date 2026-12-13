"""Escena del resultado."""

import estado
import pypex as px
import titulo


def enter(points):
    global final
    final = points
    estado.record = max(estado.record, points)


def draw():
    px.graphics.printf(f"¡Tiempo! Monedas: {final}", 0, 200, 640, "center")
    px.graphics.printf("Pulsa Intro para volver al título", 0, 240, 640, "center")


def keypressed(key):
    if key == "return":
        px.scene.switch(titulo)
