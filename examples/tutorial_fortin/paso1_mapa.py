# Paso 1: el mapa como texto y el camino más corto hasta el castillo.
import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
BLOCKED = "#~T"               # no se pasa: roca, agua y torres


def load():
    global level, castle, tiles, routes
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    tiles = {
        ".": px.graphics.new_sprite("assets/grass.png"),
        "#": px.graphics.new_sprite("assets/rock.png"),
        "~": px.graphics.new_sprite("assets/water1.png"),
        "S": px.graphics.new_sprite("assets/exit.png"),
        "C": px.graphics.new_sprite("assets/castle.png"),
    }
    routes = find_routes()


def find_routes():
    """Camino de cada salida hasta el castillo, o None si alguna está cerrada."""
    found = [level.find_path(exit_, castle, solid=BLOCKED) for exit_ in level.find("S")]
    return None if None in found else found


def cell_center(col, row):
    cell = level.cell_rect(col, row)
    return cell.x + TILE / 2, cell.y + TILE / 2


def draw():
    level.draw(tiles)
    # El camino que seguirán los enemigos, de centro en centro de casilla.
    px.graphics.set_color(1, 0.9, 0.4, 0.5)
    for route in routes:
        for a, b in zip(route, route[1:]):
            px.graphics.line(*cell_center(*a), *cell_center(*b))


px.run("Paso 1: el mapa", WIDTH, HEIGHT)
