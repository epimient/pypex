"""Escena de pausa: se pone encima de la partida, que queda congelada debajo.

``px.scene.pop()`` la quita y la partida sigue justo donde estaba.
"""

import estado
import interfaz
import partida
import pypex as px
import titulo
from datos import WIDTH


def load():
    global buttons
    buttons = [
        interfaz.new_button("Continuar", 240, 200, 160, 44, px.scene.pop),
        interfaz.new_button("Reiniciar mapa", 240, 256, 160, 44, restart_map),
        interfaz.new_button("Volver al inicio", 240, 312, 160, 44, lambda: px.scene.switch(titulo)),
    ]


def restart_map():
    """El mapa vuelve a empezar y se pierden los puntos ganados en él."""
    estado.score, estado.defeated = estado.score_at_start, estado.defeated_at_start
    px.scene.switch(partida, estado.map_number)


def keypressed(key):
    if key == "escape":
        px.scene.pop()
    else:
        interfaz.keypressed(buttons, key)


def gamepadpressed(gamepad, button):
    if button == "start":
        px.scene.pop()


def mousepressed(x, y, button):
    if button == 1:
        interfaz.mousepressed(buttons, x, y)


def mousereleased(x, y, button):
    if button == 1:
        interfaz.mousereleased(x, y)


def draw():
    interfaz.screen("PAUSA", [])
    px.graphics.printf("Reiniciar pierde los puntos de este mapa; volver al inicio, toda la partida.",
                       0, 372, WIDTH, "center")
    interfaz.draw_buttons(buttons)
