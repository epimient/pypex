"""Escena de victoria o derrota, encima de la partida terminada."""

import estado
import interfaz
import pypex as px
import titulo
from datos import RESULT_DELAY


def load():
    global buttons
    buttons = [
        interfaz.new_button("Volver al inicio", 240, 300, 160, 44, lambda: px.scene.switch(titulo),
                            enabled=lambda: time >= RESULT_DELAY),
    ]


def enter(won):
    """``won`` llega de ``px.scene.push(resultado, won=...)``."""
    global victory, time
    victory, time = won, 0.0   # durante RESULT_DELAY el botón no responde


def update(dt):
    global time
    time += dt


def keypressed(key):
    interfaz.keypressed(buttons, "return" if key == "escape" else key)


def mousepressed(x, y, button):
    if button == 1:
        interfaz.mousepressed(buttons, x, y)


def mousereleased(x, y, button):
    if button == 1:
        interfaz.mousereleased(x, y)


def draw():
    title = "¡VICTORIA!" if victory else "DERROTA"
    interfaz.screen(title, [f"Enemigos derrotados: {estado.defeated}", f"Puntos: {estado.score}"])
    interfaz.draw_buttons(buttons)
