"""Opciones de sonido y accesibilidad (§12.4): se guardan y duran entre partidas."""

import pypex as px

import estado
import interfaz
import recursos
import titulo
from datos import HEIGHT, IVORY, SILVER, WIDTH

ITEMS = [("fullscreen", "Pantalla completa"), ("music", "Música"), ("effects", "Efectos"), ("shake", "Temblor de cámara"), ("flashes", "Destellos"),
         ("messages", "Frases secundarias del narrador"), (None, "Volver")]
selected = 0
paused = False  # abiertas desde la pausa: al volver sigue la misma cacería


def enter(from_pause=False):
    global selected, paused
    selected, paused = 0, from_pause


def close():
    px.scene.pop() if paused else px.scene.switch(titulo)


def change(step):
    key = ITEMS[selected][0]
    if key is None:
        return
    value = estado.settings[key]
    if key == "fullscreen":
        estado.set_fullscreen(not value)
    elif isinstance(value, bool):
        estado.settings[key] = not value
    else:
        estado.settings[key] = round(max(0.0, min(1.0, value + step * 0.1)), 1)
    recursos.apply_volume()
    estado.save_settings()
    if key == "effects":
        recursos.play("gem")


def keypressed(key):
    global selected
    if key in ("up", "w"):
        selected = (selected - 1) % len(ITEMS)
    elif key in ("down", "s"):
        selected = (selected + 1) % len(ITEMS)
    elif key in ("left", "a"):
        change(-1)
    elif key in ("right", "d"):
        change(1)
    elif key in ("return", "space", "enter"):
        if ITEMS[selected][0] is None:
            close()
        else:
            change(1)
    elif key == "escape":
        close()


def gamepadpressed(gamepad, button):
    mapping = {"dpup": "up", "dpdown": "down", "dpleft": "left", "dpright": "right", "a": "return", "b": "escape"}
    if button in mapping:
        keypressed(mapping[button])


def row_at(y):
    i = int((y - 110) // 26)
    return i if 0 <= i < len(ITEMS) else None


def mousemoved(x, y, dx, dy):
    global selected
    if row_at(y) is not None:
        selected = row_at(y)


def mousepressed(x, y, button):
    if row_at(y) is not None:
        keypressed("return" if button == 1 else "left")


def draw():
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(recursos.images["title"])
    interfaz.veil(0.72)
    interfaz.panel(WIDTH / 2 - 200, 60, 400, 250)
    interfaz.text("OPCIONES", 0, 74, 22, IVORY, "center")
    for i, (key, label) in enumerate(ITEMS):
        y = 114 + i * 26
        if i == selected:
            interfaz.color((0.58, 0.1, 0.137), 0.85)
            px.graphics.rectangle("fill", WIDTH / 2 - 180, y - 4, 360, 22)
        interfaz.text(label, WIDTH / 2 - 170, y, 12, IVORY)
        if key is not None:
            value = estado.settings[key]
            shown = ("Sí" if value else "No") if isinstance(value, bool) else f"{round(value * 100)} %"
            interfaz.text(f"‹ {shown} ›", WIDTH / 2 + 60, y, 12, IVORY, "center", 110)
    interfaz.text("Arriba y abajo: elegir · Izquierda y derecha: cambiar · Esc o B: volver", 0, HEIGHT - 40, 12, SILVER, "center")
