"""Piezas de interfaz góticas: marcos, textos con sombra y menús de opciones.

Los menús se manejan igual con el teclado (flechas y Enter), con el ratón
(pasar por encima y hacer clic) y con el mando (cruceta y A).
"""

import math

import pypex as px

import recursos
from datos import ABYSS, BLOOD, GOLD, HEIGHT, IVORY, SILVER, WIDTH


def color(rgb, a=1.0):
    px.graphics.set_color(rgb[0], rgb[1], rgb[2], a)


def text(words, x, y, size=12, rgb=IVORY, align="left", width=None, a=1.0):
    """Texto con sombra, para que se lea sobre cualquier fondo."""
    recursos.font(size)
    if align != "left":
        width = width if width is not None else WIDTH
        px.graphics.set_color(0, 0, 0, 0.75 * a)
        px.graphics.printf(words, x + 1, y + 1, width, align)
        color(rgb, a)
        px.graphics.printf(words, x, y, width, align)
    else:
        px.graphics.set_color(0, 0, 0, 0.75 * a)
        px.graphics.print(words, x + 1, y + 1)
        color(rgb, a)
        px.graphics.print(words, x, y)


def panel(x, y, w, h, alpha=0.86):
    """Un marco de hierro: fondo oscuro, borde de plata vieja y esquinas carmesí."""
    color(ABYSS, alpha)
    px.graphics.rectangle("fill", x, y, w, h)
    color(IVORY, 0.35)
    px.graphics.rectangle("line", x, y, w, h)
    color(BLOOD)
    for cx, cy in ((x, y), (x + w - 4, y), (x, y + h - 4), (x + w - 4, y + h - 4)):
        px.graphics.rectangle("fill", cx, cy, 4, 4)


def veil(alpha=0.6):
    px.graphics.set_color(0, 0, 0, alpha)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)


def new_menu(options, x, y, width, spacing=22, size=14):
    """Un menú: ``options`` es una lista de textos (o ``(texto, activo)``)."""
    items = [(o, True) if isinstance(o, str) else o for o in options]
    return {"items": items, "x": x, "y": y, "width": width, "spacing": spacing, "size": size,
            "selected": next((i for i, (_, on) in enumerate(items) if on), 0)}


def menu_move(menu, step):
    count = len(menu["items"])
    for _ in range(count):
        menu["selected"] = (menu["selected"] + step) % count
        if menu["items"][menu["selected"]][1]:
            break


def menu_at(menu, x, y):
    """La opción bajo el ratón, o ``None``."""
    for i, (_, on) in enumerate(menu["items"]):
        top = menu["y"] + i * menu["spacing"] - 3
        if on and menu["x"] <= x <= menu["x"] + menu["width"] and top <= y < top + menu["spacing"]:
            return i
    return None


def menu_key(menu, key):
    """Flechas mueven; Enter o espacio eligen. Devuelve la opción elegida o ``None``."""
    if key in ("up", "w"):
        menu_move(menu, -1)
    elif key in ("down", "s"):
        menu_move(menu, 1)
    elif key in ("return", "space", "enter"):
        return menu["selected"]
    return None


def menu_pad(menu, button):
    if button == "dpup":
        menu_move(menu, -1)
    elif button == "dpdown":
        menu_move(menu, 1)
    elif button == "a":
        return menu["selected"]
    return None


CONTROLS = [("Moverse", "WASD o flechas", "Palanca izq."), ("Apuntar", "Ratón", "Palanca der."),
            ("Espada", "Clic izquierdo", "RT"), ("Ballesta", "Clic derecho", "LT"), ("Recargar", "R", "X"),
            ("Esquivar", "Espacio", "A"), ("Pausa", "Esc", "Start")]


def draw_controls(y):
    """La tabla de controles: se ve antes de empezar y en la pausa."""
    panel(WIDTH / 2 - 190, y, 380, 124)
    for i, row in enumerate([("CONTROLES", "Teclado y ratón", "Mando"), *CONTROLS]):
        for words, x in zip(row, (-176, -50, 90)):
            text(words, WIDTH / 2 + x, y + 7 + i * 14, 12, GOLD if i == 0 else SILVER if x == -176 else IVORY)


def draw_menu(menu, time=0.0):
    for i, (label, on) in enumerate(menu["items"]):
        y = menu["y"] + i * menu["spacing"]
        if i == menu["selected"]:
            pulse = 0.85 + 0.15 * math.sin(time * 4)
            color(BLOOD, 0.9 * pulse)
            px.graphics.rectangle("fill", menu["x"], y - 3, menu["width"], menu["spacing"] - 2)
            color(GOLD, 0.8)
            px.graphics.polygon("fill", [(menu["x"] - 8, y + 2), (menu["x"] - 3, y + 6), (menu["x"] - 8, y + 10)])
        text(label, menu["x"], y, menu["size"], IVORY if on else (0.55, 0.52, 0.49), "center", menu["width"])


def bar(x, y, w, h, fraction, rgb, back=(0.08, 0.06, 0.07)):
    color(back, 0.9)
    px.graphics.rectangle("fill", x, y, w, h)
    color(rgb)
    px.graphics.rectangle("fill", x, y, max(0, min(1, fraction)) * w, h)
    color(IVORY, 0.4)
    px.graphics.rectangle("line", x, y, w, h)


def clock(seconds):
    seconds = int(seconds)
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def number(value):
    """32480 → «32.480», como en el documento."""
    return f"{value:,}".replace(",", ".")
