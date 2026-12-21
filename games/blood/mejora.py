"""Subida de nivel: la cacería se congela debajo y se elige una de tres mejoras (§14.1).

Clic, 1-2-3, flechas y Enter, o el mando. Si se subieron varios niveles a la
vez, se elige una mejora por cada uno, en orden.
"""

import pypex as px

import caceria
import interfaz
import recursos
import reglas
from datos import BLOOD, GOLD, IVORY, SILVER, WIDTH

choices = []
selected = 0
time = 0.0
CARD_W, CARD_H, CARD_Y = 170, 120, 130


def enter():
    global choices, selected, time
    choices = reglas.upgrade_choices(caceria.hunter["upgrades"], caceria.rng)
    selected, time = 0, 0.0
    recursos.play("levelup")


def card_x(i):
    total = len(choices) * CARD_W + (len(choices) - 1) * 14
    return WIDTH / 2 - total / 2 + i * (CARD_W + 14)


def choose(i):
    caceria.apply_upgrade(choices[i])
    caceria.hunter["pending"] -= 1
    px.scene.pop()


def update(dt):
    global time
    time += dt


def keypressed(key):
    global selected
    if key in ("left", "a"):
        selected = (selected - 1) % len(choices)
    elif key in ("right", "d"):
        selected = (selected + 1) % len(choices)
    elif key in ("return", "space", "enter"):
        choose(selected)
    elif key in ("1", "2", "3") and int(key) <= len(choices):
        choose(int(key) - 1)


def gamepadpressed(gamepad, button):
    global selected
    if button == "dpleft":
        selected = (selected - 1) % len(choices)
    elif button == "dpright":
        selected = (selected + 1) % len(choices)
    elif button == "a":
        choose(selected)


def card_at(x, y):
    for i in range(len(choices)):
        if card_x(i) <= x <= card_x(i) + CARD_W and CARD_Y <= y <= CARD_Y + CARD_H:
            return i
    return None


def mousemoved(x, y, dx, dy):
    global selected
    i = card_at(x, y)
    if i is not None:
        selected = i


def mousepressed(x, y, button):
    if time > 0.3 and button == 1 and card_at(x, y) is not None:  # sin elegir por un clic de ataque
        choose(card_at(x, y))


def draw():
    interfaz.veil(0.75)
    interfaz.text(f"NIVEL {caceria.hunter['level'] - caceria.hunter['pending'] + 1}", 0, 74, 26, GOLD, "center")
    interfaz.text("La Orden te concede un don. Elige uno.", 0, 108, 12, IVORY, "center")
    for i, key in enumerate(choices):
        info = reglas.upgrade_info(key)
        x = card_x(i)
        interfaz.panel(x, CARD_Y, CARD_W, CARD_H, 0.92)
        if i == selected:
            interfaz.color(BLOOD)
            px.graphics.set_line_width(2)
            px.graphics.rectangle("line", x - 2, CARD_Y - 2, CARD_W + 4, CARD_H + 4)
            px.graphics.set_line_width(1)
        level = caceria.hunter["upgrades"].get(key, 0)
        interfaz.text(str(i + 1), x + 8, CARD_Y + 6, 12, SILVER)
        interfaz.text(info["name"], x + 6, CARD_Y + 26, 14, GOLD if i == selected else IVORY, "center", CARD_W - 12)
        recursos.font(12)
        px.graphics.set_color(*IVORY)
        px.graphics.printf(info["text"], x + 12, CARD_Y + 52, CARD_W - 24, "center")
        if "max" in info:
            interfaz.text(f"{level} / {info['max']}", x, CARD_Y + CARD_H - 20, 10, SILVER, "center", CARD_W)
    interfaz.text("1, 2, 3 o clic: elegir · Flechas y Enter · Mando: cruceta y A", 0, CARD_Y + CARD_H + 14, 12, SILVER, "center")
