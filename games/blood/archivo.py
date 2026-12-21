"""Bestiario y arsenal: las criaturas y las armas, contadas por la Orden (§16.4).

← → cambian de ficha, Esc vuelve al menú. No hace falta verlo para jugar.
"""

import pypex as px

import interfaz
import recursos
import titulo
from datos import ENEMIES, GOLD, HEIGHT, IVORY, LORE, SILVER, WEAPONS, WIDTH

PAGES = [("enemy", key) for key in ENEMIES] + [("weapon", "sword"), ("weapon", "crossbow")]
WEAPON_TEXT = {
    "sword": ("hunter_sword", "Cortes rápidos en arco delante del cazador. Clic izquierdo; mantenlo pulsado "
              "para seguir cortando."),
    "crossbow": ("hunter_crossbow", "Virotes de plata en línea recta, con cargador y recarga. Clic derecho "
                 "dispara; R recarga antes de vaciarla."),
}
index = 0


def enter():
    global index
    index = 0


def keypressed(key):
    global index
    if key in ("right", "d", "down", "s"):
        index = (index + 1) % len(PAGES)
    elif key in ("left", "a", "up", "w"):
        index = (index - 1) % len(PAGES)
    elif key in ("escape", "backspace", "return"):
        px.scene.switch(titulo)


def gamepadpressed(gamepad, button):
    mapping = {"dpleft": "left", "dpright": "right", "b": "escape"}
    if button in mapping:
        keypressed(mapping[button])


def mousepressed(x, y, button):
    keypressed("escape" if button == 2 else ("right" if x > WIDTH / 2 else "left"))


def draw():
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(recursos.images["title"])
    interfaz.veil(0.75)
    interfaz.panel(60, 30, WIDTH - 120, HEIGHT - 60)
    kind, key = PAGES[index]
    if kind == "enemy":
        data = ENEMIES[key]
        sprite, title, lines = data["sprite"], data["name"], [LORE[key]]
        facts = [f"Puntos: {data['points']}", f"Vida: {data['health']}", f"Velocidad: {data['speed']}",
                 f"Daño: {data['damage']}"]
        header = "BESTIARIO"
    else:
        data = WEAPONS[key]
        sprite, text = WEAPON_TEXT[key]
        title, lines = data["name"], [text]
        facts = [f"Daño: {data['damage']}", f"Cadencia: {1 / data['interval']:.1f} por segundo"]
        if key == "crossbow":
            facts.append(f"Cargador: {data['magazine']} · recarga {data['reload']} s")
        header = "ARSENAL"
    interfaz.text(header, 0, 40, 12, SILVER, "center")
    interfaz.text(title, 0, 58, 22, GOLD, "center")
    image = recursos.images[sprite]
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(image, 170, 230, scale_x=4, origin_x=image.width / 2, origin_y=image.height)
    recursos.font(14)
    interfaz.color(IVORY)
    for i, line in enumerate(lines):
        px.graphics.printf(line, 270, 104 + i * 40, 280, "left")
    for i, fact in enumerate(facts):
        interfaz.text(fact, 270, 186 + i * 20, 14, SILVER)
    interfaz.text(f"{index + 1} / {len(PAGES)}  ·  Izquierda y derecha: otra ficha  ·  Esc o B: volver", 0, HEIGHT - 52, 12,
                  SILVER, "center")
