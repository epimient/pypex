# Paso 2: colocar y vender torres con el ratón, sin cerrar nunca el camino.
import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
PANEL_Y = 13 * TILE           # el mapa ocupa 20×13 casillas; debajo, el panel
BLOCKED = "#~T"               # no se pasa: roca, agua y torres
START_GOLD = 60

TOWERS = {
    "ballesta": {"name": "Ballesta", "cost": 20, "range": 96, "reload": 0.6, "damage": 2, "speed": 400},
    "bombarda": {"name": "Bombarda", "cost": 40, "range": 128, "reload": 1.6, "damage": 3, "speed": 200,
                 "blast": 40},
}


def load():
    global images, tiles, level, castle, towers, routes, gold, chosen, message
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in (
        "grass", "rock", "water1", "exit", "castle", "ballesta", "bombarda")}
    tiles = {".": images["grass"], "#": images["rock"], "~": images["water1"],
             "S": images["exit"], "C": images["castle"], "T": images["grass"]}
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    routes = find_routes()
    gold, chosen, message = START_GOLD, "ballesta", "Haz clic en la hierba."


def find_routes():
    """Camino de cada salida hasta el castillo, o None si alguna está cerrada."""
    found = [level.find_path(exit_, castle, solid=BLOCKED) for exit_ in level.find("S")]
    return None if None in found else found


def say(text):
    global message
    message = text


def mousepressed(x, y, button):
    if y >= PANEL_Y:
        return
    if button == 1:
        place_tower(*level.cell_at(x, y))
    elif button == 2:
        sell_tower(*level.cell_at(x, y))


def why_not(col, row):
    """Motivo por el que no se puede construir en la casilla, o None si se puede."""
    if not level.inside(col, row):
        return "Fuera del mapa."
    if level.get(col, row) == "T":
        return "Casilla ocupada."
    if level.get(col, row) != ".":
        return "Solo se construye sobre la hierba."
    if gold < TOWERS[chosen]["cost"]:
        return "No hay oro suficiente."
    # Se prueba a poner la torre: si cierra el camino, se quita.
    level.set(col, row, "T")
    closed = find_routes() is None
    level.set(col, row, ".")
    return "Bloquearía el camino." if closed else None


def place_tower(col, row):
    global gold, routes
    reason = why_not(col, row)
    if reason:
        say(reason)
        return
    level.set(col, row, "T")
    towers[(col, row)] = {"kind": chosen, "reload": 0.0, "flip": False}
    gold -= TOWERS[chosen]["cost"]
    routes = find_routes()
    say(f"{TOWERS[chosen]['name']} colocada.")


def sell_tower(col, row):
    global gold, routes
    tower = towers.pop((col, row), None)
    if tower is None:
        return
    level.set(col, row, ".")
    refund = TOWERS[tower["kind"]]["cost"] // 2
    gold += refund
    routes = find_routes()
    say(f"{TOWERS[tower['kind']]['name']} vendida por {refund}.")


def cell_center(col, row):
    cell = level.cell_rect(col, row)
    return cell.x + TILE / 2, cell.y + TILE / 2


def draw():
    level.draw(tiles)
    for (col, row), tower in towers.items():
        cell = level.cell_rect(col, row)
        px.graphics.draw(images[tower["kind"]], cell.x, cell.y, flip_x=tower["flip"])
    px.graphics.set_color(1, 0.9, 0.4, 0.5)
    for route in routes:
        for a, b in zip(route, route[1:]):
            px.graphics.line(*cell_center(*a), *cell_center(*b))
    draw_preview()
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Oro: {gold}    {message}", 8, PANEL_Y + 20)


def draw_preview():
    """Torre y su alcance bajo el puntero, en verde o en rojo con el motivo."""
    x, y = px.mouse.get_position()
    if y >= PANEL_Y:
        return
    col, row = level.cell_at(x, y)
    reason = why_not(col, row)
    cx, cy = cell_center(col, row)
    color = (0.3, 1, 0.4) if reason is None else (1, 0.3, 0.3)
    if reason is None:
        px.graphics.draw(images[chosen], cx - 16, cy - 16)
    px.graphics.set_color(*color, 0.15)
    px.graphics.circle("fill", cx, cy, TOWERS[chosen]["range"])
    px.graphics.rectangle("fill", cx - 16, cy - 16, 32, 32)
    px.graphics.set_color(*color, 0.7)
    px.graphics.circle("line", cx, cy, TOWERS[chosen]["range"])
    px.graphics.rectangle("line", cx - 16, cy - 16, 32, 32)
    if reason is not None and reason != "Fuera del mapa.":
        say(reason)


px.run("Paso 2: torres", WIDTH, HEIGHT)
