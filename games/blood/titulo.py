"""Menú principal, nombre del cazador y elección de escenario (§16.1).

«Continuar» no existe: lo que se guarda son las cacerías del Salón, no
partidas a medias.
"""

import pypex as px

import archivo
import caceria
import estado
import interfaz
import opciones
import recursos
import salon
from datos import ABYSS, BLOOD, EMBER, GOLD, HEIGHT, IVORY, SCENARIOS, SILVER, WIDTH

OPTIONS = ["Nueva cacería", "Salón de los Cazadores", "Bestiario y arsenal", "Opciones", "Créditos", "Salir"]
CREDITS = [
    "Diseño y dirección: Eduardo Pimienta León",
    "Programado con PyPex, el motor 2D en Python",
    "Ilustraciones: láminas de arte del proyecto, reducidas al juego",
    "Sonidos y música: generados por programa",
    "",
    "Juego de ejemplo de PyPex · Linux y Windows",
]
NAME_LIMIT = 16
SCENARIO_IDS = list(SCENARIOS)

menu = None
mode = "menu"  # "menu", "name", "map" o "credits"
name = ""
map_index = 0
time = 0.0


def enter():
    global menu, mode, name, time
    menu = interfaz.new_menu(OPTIONS, 45, 214, 180, 21, 14)
    mode, time = "menu", 0.0
    name = estado.settings["name"]
    if not recursos.music.is_playing():
        recursos.music.play()


def update(dt):
    global time
    time += dt


def pick(i):
    global mode
    if i == 0:
        mode = "name"
    elif i == 1:
        px.scene.switch(salon)
    elif i == 2:
        px.scene.switch(archivo)
    elif i == 3:
        px.scene.switch(opciones)
    elif i == 4:
        mode = "credits"
    else:
        px.quit()


def start():
    estado.settings["name"] = name.strip() or "Cazador"
    estado.save_settings()
    px.scene.switch(caceria, SCENARIO_IDS[map_index], estado.settings["name"])


def move_map(step):
    global map_index
    map_index = (map_index + step) % len(SCENARIO_IDS)


def keypressed(key):
    global mode, name
    if mode == "menu":
        chosen = interfaz.menu_key(menu, key)
        if chosen is not None:
            pick(chosen)
        elif key == "escape":
            px.quit()
    elif mode == "name":
        if key == "backspace":
            name = name[:-1]
        elif key in ("return", "enter"):
            mode = "map"
        elif key == "escape":
            mode = "menu"
    elif mode == "map":
        if key in ("left", "a"):
            move_map(-1)
        elif key in ("right", "d"):
            move_map(1)
        elif key in ("return", "enter", "space") and SCENARIOS[SCENARIO_IDS[map_index]]["ready"]:
            start()
        elif key == "escape":
            mode = "name"
    elif key in ("escape", "return", "space"):
        mode = "menu"


def textinput(text):
    global name
    if mode == "name":
        name = (name + text)[:NAME_LIMIT]


def gamepadpressed(gamepad, button):
    global mode
    if mode == "menu":
        chosen = interfaz.menu_pad(menu, button)
        if chosen is not None:
            pick(chosen)
    elif mode == "name" and button in ("a", "start"):
        mode = "map"  # con mando se usa el último nombre o «Cazador»
    elif mode == "map":
        if button == "dpleft":
            move_map(-1)
        elif button == "dpright":
            move_map(1)
        elif button == "a" and SCENARIOS[SCENARIO_IDS[map_index]]["ready"]:
            start()
        elif button == "b":
            mode = "name"
    elif button == "b":
        mode = "menu"


def mousemoved(x, y, dx, dy):
    if mode == "menu":
        i = interfaz.menu_at(menu, x, y)
        if i is not None:
            menu["selected"] = i


def map_card(i):
    return 70 + i * 172, 64, 156, 118


def mousepressed(x, y, button):
    global mode, map_index
    if button != 1:
        return
    if mode == "menu":
        i = interfaz.menu_at(menu, x, y)
        if i is not None:
            pick(i)
    elif mode == "name":
        mode = "map"
    elif mode == "map":
        for i in range(len(SCENARIO_IDS)):
            cx, cy, w, h = map_card(i)
            if cx <= x <= cx + w and cy <= y <= cy + h:
                if map_index == i and SCENARIOS[SCENARIO_IDS[i]]["ready"]:
                    start()
                map_index = i
    else:
        mode = "menu"


def draw():
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(recursos.images["title"])
    if mode == "menu":
        interfaz.draw_menu(menu, time)
        interfaz.text("F11: pantalla completa", 45, HEIGHT - 18, 10, SILVER, "center", 180)
    elif mode == "name":
        interfaz.veil(0.55)
        interfaz.panel(WIDTH / 2 - 150, 120, 300, 110)
        interfaz.text("¿Cuál es tu nombre, cazador?", 0, 134, 14, IVORY, "center")
        interfaz.color(ABYSS)
        px.graphics.rectangle("fill", WIDTH / 2 - 110, 164, 220, 24)
        interfaz.color(BLOOD)
        px.graphics.rectangle("line", WIDTH / 2 - 110, 164, 220, 24)
        cursor = "_" if int(time * 2) % 2 else " "
        if name:
            interfaz.text(name + cursor, 0, 168, 14, GOLD, "center")
        else:  # el nombre que se usa si no se escribe ninguno
            interfaz.text("Cazador", 0, 168, 14, (0.55, 0.52, 0.49), "center")
        interfaz.text("Escribe tu nombre · Enter o A: seguir · Esc: volver", 0, 202, 12, SILVER, "center")
    elif mode == "map":
        interfaz.veil(0.7)
        interfaz.text("ELIGE TU CAZADERO", 0, 14, 22, IVORY, "center")
        interfaz.text(f"Cazador: {name.strip() or 'Cazador'}", 0, 42, 12, SILVER, "center")
        for i, key in enumerate(SCENARIO_IDS):
            info = SCENARIOS[key]
            x, y, w, h = map_card(i)
            interfaz.panel(x, y, w, h, 0.92)
            if i == map_index:
                interfaz.color(BLOOD if info["ready"] else SILVER)
                px.graphics.set_line_width(2)
                px.graphics.rectangle("line", x - 2, y - 2, w + 4, h + 4)
                px.graphics.set_line_width(1)
            interfaz.text(f"NIVEL {'I' * (i + 1)}", x, y + 8, 10, SILVER, "center", w)
            interfaz.text(info["name"], x + 6, y + 22, 14, GOLD if info["ready"] else (0.62, 0.59, 0.55), "center", w - 12)
            recursos.font(12)
            interfaz.color(IVORY if info["ready"] else (0.55, 0.52, 0.49))
            px.graphics.printf(info["subtitle"], x + 10, y + 42, w - 20, "center")
            interfaz.text("Dificultad: " + ("baja", "media", "alta")[i], x, y + 82, 10, SILVER, "center", w)
            if not info["ready"]:
                interfaz.text("EN PREPARACIÓN", x, y + 98, 12, EMBER, "center", w)
        interfaz.draw_controls(194)
        interfaz.text("Izquierda y derecha: elegir · Enter o A: empezar · Esc o B: volver", 0, HEIGHT - 28, 12, SILVER, "center")
    else:
        interfaz.veil(0.75)
        interfaz.panel(WIDTH / 2 - 190, 80, 380, 190)
        interfaz.text("CRÉDITOS", 0, 94, 18, GOLD, "center")
        for i, line in enumerate(CREDITS):
            interfaz.text(line, 0, 128 + i * 18, 12, IVORY, "center")
        interfaz.text("Enter, Esc o B: volver", 0, 246, 12, SILVER, "center")
