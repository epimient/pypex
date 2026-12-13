"""Fortín, el juego de defensa de torres de referencia de PyPex 0.3.

EN CONSTRUCCIÓN (P03-06): menú de inicio, mapa, panel con botones, colocar y
vender torres sin cerrar el camino, y menú de pausa. Todavía sin enemigos,
disparos ni arte definitivo (P03-08). Diseño en docs/diseno-defensa.md.

Uso::

    python games/defense/main.py
"""

import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
PANEL_Y = 13 * TILE           # el mapa ocupa 20×13 casillas; debajo, el panel
BLOCKED = "#~T"               # no se pasa: roca, agua y torres
BUILDABLE = "."               # solo se construye sobre hierba
START_GOLD = 60

TOWERS = {
    "ballesta": {"name": "Ballesta", "cost": 20, "range": 96, "color": (0.85, 0.65, 0.3)},
    "bombarda": {"name": "Bombarda", "cost": 40, "range": 128, "color": (0.45, 0.45, 0.55)},
}

# Colores provisionales hasta tener imágenes (P03-08).
TILE_COLORS = {
    ".": (0.36, 0.62, 0.3),
    "#": (0.45, 0.42, 0.4),
    "~": (0.25, 0.45, 0.8),
    "S": (0.3, 0.22, 0.15),
    "C": (0.75, 0.7, 0.6),
}

state = "title"  # "title", "build" o "pause"


# --- Botones -----------------------------------------------------------------
# Un botón es un diccionario con su rectángulo, su texto y qué hace al pulsarlo.
# Se activa al SOLTAR el ratón dentro de él, como en casi todos los programas.


def new_button(label, x, y, width, height, action, enabled=lambda: True):
    return {"label": label, "rect": px.Rect(x, y, width, height), "action": action, "enabled": enabled}


def visible_buttons():
    """Botones de la pantalla actual."""
    return {"title": title_buttons, "build": panel_buttons, "pause": pause_buttons}[state]


def mousepressed(x, y, button):
    global pressed
    if button != 1:
        if state == "build" and button == 2:
            sell_tower(*level.cell_at(x, y))
        return
    pressed = next((b for b in visible_buttons() if b["rect"].contains(x, y) and b["enabled"]()), None)
    if pressed is None and state == "build" and y < PANEL_Y:
        place_tower(*level.cell_at(x, y))


def mousereleased(x, y, button):
    global pressed
    if button == 1 and pressed is not None:
        if pressed["rect"].contains(x, y):
            pressed["action"]()
        pressed = None


def draw_button(button):
    rect = button["rect"]
    x, y = px.mouse.get_position()
    if not button["enabled"]():
        fill, text = (0.25, 0.25, 0.3), (0.55, 0.55, 0.6)
    elif button is pressed:
        fill, text = (0.95, 0.75, 0.3), (0.1, 0.1, 0.15)
    elif rect.contains(x, y) or button.get("selected", lambda: False)():
        fill, text = (0.4, 0.45, 0.6), (1, 1, 1)
    else:
        fill, text = (0.28, 0.3, 0.4), (1, 1, 1)
    px.graphics.set_color(*fill)
    px.graphics.rectangle("fill", rect.x, rect.y, rect.width, rect.height)
    px.graphics.set_color(0.1, 0.1, 0.15)
    px.graphics.rectangle("line", rect.x, rect.y, rect.width, rect.height)
    px.graphics.set_color(*text)
    _, text_height = font.measure(button["label"])
    px.graphics.printf(button["label"], rect.x, rect.y + (rect.height - text_height) / 2, rect.width, "center")


# --- Carga y partida ------------------------------------------------------------


def load():
    global font, big_font, title_buttons, panel_buttons, pause_buttons, pressed
    font = px.graphics.new_font(size=16)
    big_font = px.graphics.new_font(size=64)
    px.graphics.set_background_color(0.1, 0.1, 0.14)
    pressed = None
    title_buttons = [
        new_button("Jugar", 240, 250, 160, 44, start_game),
        new_button("Salir", 240, 306, 160, 44, px.quit),
    ]
    panel_buttons = [
        tower_button("ballesta", 8),
        tower_button("bombarda", 126),
        new_button("Empezar oleada", 470, PANEL_Y + 10, 124, 44, lambda: say("Las oleadas llegan en P03-08.")),
        new_button("×2", 600, PANEL_Y + 10, 32, 44, lambda: say("La velocidad ×2 llega en P03-08.")),
    ]
    pause_buttons = [
        new_button("Continuar", 240, 200, 160, 44, lambda: set_state("build")),
        new_button("Reiniciar mapa", 240, 256, 160, 44, start_game),
        new_button("Volver al inicio", 240, 312, 160, 44, lambda: set_state("title")),
    ]
    start_game()
    set_state("title")


def tower_button(kind, x):
    tower = TOWERS[kind]
    button = new_button(f"{tower['name']} ({tower['cost']})", x, PANEL_Y + 10, 112, 44,
                        lambda: choose(kind), enabled=lambda: gold >= tower["cost"])
    button["selected"] = lambda: chosen == kind
    return button


def set_state(new_state):
    global state
    state = new_state


def start_game():
    global level, gold, chosen, message, routes, towers
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    towers = {}  # (col, row) -> tipo de torre
    gold, chosen, message = START_GOLD, "ballesta", "Elige una torre y haz clic en la hierba."
    routes = find_routes()
    set_state("build")


def find_routes():
    """Camino de cada salida hasta el castillo, o None si alguna está cerrada."""
    castle = level.find("C")[0]
    routes = [level.find_path(exit_, castle, solid=BLOCKED) for exit_ in level.find("S")]
    return None if None in routes else routes


def choose(kind):
    global chosen
    chosen = kind


def say(text):
    global message
    message = text


# --- Torres ---------------------------------------------------------------------


def why_not(col, row):
    """Motivo por el que no se puede construir en la casilla, o None si se puede."""
    if not level.inside(col, row) or level.get(col, row) not in BUILDABLE:
        return "Solo se construye sobre la hierba."
    if gold < TOWERS[chosen]["cost"]:
        return "No hay oro suficiente."
    # Se prueba a poner la torre: si cierra el camino, se quita.
    level.set(col, row, "T")
    closed = find_routes() is None
    level.set(col, row, ".")
    if closed:
        return "Bloquearía el camino."
    return None


def place_tower(col, row):
    global gold, routes
    reason = why_not(col, row)
    if reason:
        say(reason)
        return
    level.set(col, row, "T")
    towers[(col, row)] = chosen
    gold -= TOWERS[chosen]["cost"]
    routes = find_routes()
    say(f"{TOWERS[chosen]['name']} colocada.")


def sell_tower(col, row):
    global gold, routes
    kind = towers.pop((col, row), None)
    if kind is None:
        return
    level.set(col, row, ".")
    gold += TOWERS[kind]["cost"] // 2
    routes = find_routes()
    say(f"{TOWERS[kind]['name']} vendida por {TOWERS[kind]['cost'] // 2}.")



def keypressed(key):
    if key == "escape":
        if state == "build":
            set_state("pause")
        elif state == "pause":
            set_state("build")
        else:
            px.quit()
    elif state == "build" and key in ("1", "2"):
        choose(("ballesta", "bombarda")[int(key) - 1])


# --- Dibujo ---------------------------------------------------------------------


def cell_center(col, row):
    cell = level.cell_rect(col, row)
    return cell.x + TILE / 2, cell.y + TILE / 2


def draw():
    px.graphics.set_font(font)
    draw_map()
    if state == "build":
        draw_preview()
    draw_panel()
    if state == "title":
        veil()
        px.graphics.set_font(big_font)
        px.graphics.set_color(1, 0.85, 0.35)
        px.graphics.printf("FORTÍN", 0, 90, WIDTH, "center")
        px.graphics.set_font(font)
        px.graphics.set_color(1, 1, 1)
        px.graphics.printf("Coloca torres para que los enemigos no lleguen al castillo.", 0, 190, WIDTH, "center")
    elif state == "pause":
        veil()
        px.graphics.set_color(1, 1, 1)
        px.graphics.printf("PAUSA", 0, 150, WIDTH, "center")
    for button in visible_buttons():
        draw_button(button)


def veil():
    px.graphics.set_color(0.05, 0.05, 0.1, 0.65)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)


def draw_map():
    for row in range(level.height):
        for col in range(level.width):
            char = level.get(col, row)
            cell = level.cell_rect(col, row)
            px.graphics.set_color(*TILE_COLORS.get(char, TILE_COLORS["."]))
            px.graphics.rectangle("fill", cell.x, cell.y, TILE, TILE)
            if char == "T":
                px.graphics.set_color(*TOWERS[towers[(col, row)]]["color"])
                px.graphics.rectangle("fill", cell.x + 4, cell.y + 4, TILE - 8, TILE - 8)
    # El camino que seguirán los enemigos, de centro en centro de casilla.
    px.graphics.set_color(1, 0.9, 0.4, 0.5)
    for route in routes or []:
        for a, b in zip(route, route[1:]):
            px.graphics.line(*cell_center(*a), *cell_center(*b))


def draw_preview():
    """Torre semitransparente y su alcance bajo el puntero: verde o rojo."""
    x, y = px.mouse.get_position()
    if y >= PANEL_Y:
        return
    col, row = level.cell_at(x, y)
    good = why_not(col, row) is None
    cx, cy = cell_center(col, row)
    color = (0.3, 1, 0.4) if good else (1, 0.3, 0.3)
    px.graphics.set_color(*color, 0.18)
    px.graphics.circle("fill", cx, cy, TOWERS[chosen]["range"])
    px.graphics.set_color(*color, 0.7)
    px.graphics.circle("line", cx, cy, TOWERS[chosen]["range"])
    px.graphics.rectangle("fill", cx - 12, cy - 12, 24, 24)


def draw_panel():
    px.graphics.set_color(0.16, 0.16, 0.22)
    px.graphics.rectangle("fill", 0, PANEL_Y, WIDTH, HEIGHT - PANEL_Y)
    px.graphics.set_color(1, 0.85, 0.35)
    px.graphics.print(f"Oro: {gold}", 248, PANEL_Y + 8)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print("Castillo: 10", 248, PANEL_Y + 28)
    px.graphics.set_color(0.8, 0.85, 1)
    px.graphics.printf(message, 340, PANEL_Y + 8, 124, "left")


if __name__ == "__main__":
    px.run("Fortín", WIDTH, HEIGHT)
