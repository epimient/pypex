"""Pausa: la cacería se congela; su reloj y su racha no avanzan (§11.3, §16.3).

Reiniciar o abandonar piden confirmación y guardan la cacería como
abandonada: queda en el historial, pero no en las clasificaciones.
"""

import pypex as px

import caceria
import interfaz
import opciones
import titulo
from datos import EMBER, HEIGHT, IVORY, SILVER, WIDTH

OPTIONS = ["Reanudar", "Opciones", "Reiniciar cacería", "Abandonar y volver al menú"]
CONFIRM = {2: "Sí, reiniciar", 3: "Sí, abandonar"}
menu = None
confirm = None  # la opción de OPTIONS que espera confirmación
time = 0.0


def enter():
    global time
    time = 0.0
    show(None)


def show(option):
    """El menú de pausa o, si ``option`` pierde la cacería, su pregunta (empieza en «No»)."""
    global menu, confirm
    confirm = option
    menu = interfaz.new_menu(OPTIONS if option is None else ["No, seguir en pausa", CONFIRM[option]],
                             WIDTH / 2 - 110, 78, 220)


def update(dt):
    global time
    time += dt


def pick(i):
    if confirm is None:
        if i == 0:
            px.scene.pop()
        elif i == 1:
            px.scene.push(opciones, from_pause=True)
        else:
            show(i)
    elif i == 0:
        show(None)
    else:
        caceria.finish("abandoned")
        if confirm == 2:
            px.scene.switch(caceria, caceria.run["scenario"], caceria.run["name"])
        else:
            px.scene.switch(titulo)


def back():
    """Un paso atrás: de la pregunta a la pausa y de la pausa a la cacería."""
    if confirm is None:
        px.scene.pop()
    else:
        show(None)


def keypressed(key):
    if key == "escape":
        back()
        return
    chosen = interfaz.menu_key(menu, key)
    if chosen is not None:
        pick(chosen)


def gamepadpressed(gamepad, button):
    if button in ("start", "b"):
        back()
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
    interfaz.panel(WIDTH / 2 - 190, 30, 380, 144)
    interfaz.text("PAUSA" if confirm is None else "¿SEGURO?", 0, 38, 26, IVORY, "center")
    interfaz.draw_menu(menu, time)
    if confirm is not None:
        interfaz.text("Esta cacería termina y no contará en las clasificaciones.", 0, 136, 12, EMBER, "center")
    interfaz.draw_controls(182)
    interfaz.text("Flechas: elegir · Enter o A: aceptar · Esc o B: volver", 0, HEIGHT - 48, 12, SILVER, "center")
