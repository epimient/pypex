"""Pausa: la cacería se congela; su reloj y su racha no avanzan (§11.3, §16.3).

Reiniciar o abandonar piden confirmación y guardan la cacería como
abandonada: queda en el historial, pero no en las clasificaciones.
"""

import pypex as px

import caceria
import interfaz
import titulo
from datos import BLOOD, HEIGHT, IVORY, WIDTH

OPTIONS = ["Reanudar", "Reiniciar cacería", "Abandonar y volver al menú"]
menu = None
confirm = None
time = 0.0


def enter():
    global menu, confirm, time
    menu = interfaz.new_menu(OPTIONS, WIDTH / 2 - 110, 160, 220)
    confirm, time = None, 0.0


def update(dt):
    global time
    time += dt


def pick(i):
    global confirm
    if i == 0:
        px.scene.pop()
    elif confirm != i:  # la primera vez solo pregunta
        confirm = i
    else:
        caceria.finish("abandoned")
        if i == 1:
            px.scene.switch(caceria, caceria.run["scenario"], caceria.run["name"])
        else:
            px.scene.switch(titulo)


def keypressed(key):
    if key == "escape":
        px.scene.pop()
        return
    chosen = interfaz.menu_key(menu, key)
    if chosen is not None:
        pick(chosen)


def gamepadpressed(gamepad, button):
    if button in ("start", "b"):
        px.scene.pop()
        return
    chosen = interfaz.menu_pad(menu, button)
    if chosen is not None:
        pick(chosen)


def mousemoved(x, y, dx, dy):
    i = interfaz.menu_at(menu, x, y)
    if i is not None:
        menu["selected"] = i


def mousepressed(x, y, button):
    i = interfaz.menu_at(menu, x, y)
    if button == 1 and i is not None:
        pick(i)


def draw():
    interfaz.veil(0.65)
    interfaz.panel(WIDTH / 2 - 140, 96, 280, 150)
    interfaz.text("PAUSA", 0, 112, 26, IVORY, "center")
    interfaz.draw_menu(menu, time)
    if confirm is not None:
        interfaz.text("¿Seguro? Se pierde esta cacería. Elige otra vez para confirmar.", 0, HEIGHT - 80, 12,
                      BLOOD, "center")
