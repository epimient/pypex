"""Black Hollow: el mapa abierto, sus choques y sus luces (§6.1).

Todo se dibuja una sola vez en ``load`` sobre un canvas del tamaño del mapa;
en cada fotograma solo se pinta ese canvas y las llamas de las antorchas.
Los choques van en una rejilla de casillas de 16 px: ``blocked(x, y)``.
"""

import math
import random

import pypex as px

WORLD_W, WORLD_H = 1600, 1000
CELL = 16
COLUMNS, ROWS = WORLD_W // CELL, WORLD_H // CELL
BORDER = 40  # bosque muerto y muro alrededor: no se puede salir del pueblo

world = None
solid = bytearray(COLUMNS * ROWS)
torches = []   # (x, y) de cada antorcha
lights = []    # (x, y, radio, (r, g, b)) fijas: antorchas y ventanas

# Edificios: (tipo, x, y, ancho, alto). La plaza del centro queda libre.
BUILDINGS = [
    ("church", 110, 70, 250, 210),
    ("house", 470, 60, 150, 112), ("house", 990, 62, 170, 118), ("house", 1290, 120, 150, 126),
    ("house", 80, 420, 130, 120), ("house", 1410, 470, 130, 116),
    ("house", 190, 760, 160, 124), ("house", 520, 820, 150, 112), ("house", 840, 830, 140, 108),
]
GRAVEYARD = (1120, 640, 300, 250)  # cementerio con verja, al sureste
TORCHES = [(640, 320), (960, 320), (640, 690), (960, 690), (250, 300), (1240, 600), (720, 200), (300, 640)]
TREES = [(470, 300), (380, 560), (1180, 330), (1010, 560), (720, 560), (1480, 330), (60, 650), (1100, 420)]
BARRELS = [(630, 180), (650, 186), (1160, 196), (215, 548), (1395, 600), (365, 890), (690, 940)]


def _block(x, y, w, h):
    for row in range(max(0, int(y) // CELL), min(ROWS, int(y + h - 1) // CELL + 1)):
        for column in range(max(0, int(x) // CELL), min(COLUMNS, int(x + w - 1) // CELL + 1)):
            solid[row * COLUMNS + column] = 1


def blocked(x, y):
    """``True`` si ese punto del mundo no se puede pisar."""
    if x < BORDER or y < BORDER or x >= WORLD_W - BORDER or y >= WORLD_H - BORDER:
        return True
    return solid[int(y) // CELL * COLUMNS + int(x) // CELL] == 1


def move(x, y, dx, dy, radius):
    """Avanza (dx, dy) sin atravesar nada; resbala por las paredes, eje a eje."""
    nx = x + dx
    side = radius if dx > 0 else -radius
    if dx and (blocked(nx + side, y - radius * 0.6) or blocked(nx + side, y + radius * 0.6)):
        nx = x
    ny = y + dy
    side = radius if dy > 0 else -radius
    if dy and (blocked(nx - radius * 0.6, ny + side) or blocked(nx + radius * 0.6, ny + side)):
        ny = y
    return nx, ny


def spawn_point(cx, cy, rng):
    """Un punto pisable fuera de la pantalla, cerca del borde de lo que se ve (§9.4).

    ``None`` si no hay sitio (el cazador en una esquina): se intenta en el
    fotograma siguiente.
    """
    for _ in range(40):
        angle = rng.uniform(0, math.tau)
        distance = rng.uniform(380, 480)
        x, y = cx + math.cos(angle) * distance, cy + math.sin(angle) * distance * 0.7
        outside = abs(x - cx) > 340 or abs(y - cy) > 200
        if outside and not blocked(x, y):
            return x, y
    return None


# --- Dibujo del mapa, una vez -----------------------------------------------------


LIFT = 1.45  # el mapa se dibuja más claro de lo que se ve: la oscuridad de caceria.draw_light lo apaga


def _color(r, g, b, a=1.0):
    px.graphics.set_color(max(0, min(1, r * LIFT)), max(0, min(1, g * LIFT)), max(0, min(1, b * LIFT)), a)


def _cobble_tile(rng):
    """Un trozo de 64 × 64 de adoquines, que se repite por todo el suelo."""
    tile = px.graphics.new_canvas(64, 64)
    px.graphics.set_canvas(tile)
    px.graphics.clear(0.11, 0.115, 0.135)  # la junta entre piedras
    for row in range(8):
        for column in range(8):
            x = column * 8 + 4 + rng.uniform(-0.8, 0.8) + (2 if row % 2 else 0)
            y = row * 8 + 4 + rng.uniform(-0.8, 0.8)
            shade = rng.uniform(0.15, 0.22)
            _color(shade, shade * 1.03, shade * 1.13)
            px.graphics.ellipse("fill", x, y, rng.uniform(3.1, 3.7), rng.uniform(2.6, 3.2))
            _color(shade + 0.06, shade + 0.06, shade + 0.08)
            px.graphics.points([(x - 1, y - 2), (x, y - 2)])
    px.graphics.set_canvas()
    return tile


def _house(x, y, w, h, rng):
    roof = h * 0.62
    _color(0.05, 0.05, 0.06, 0.6)  # sombra
    px.graphics.rectangle("fill", x + 6, y + 8, w, h)
    _color(0.25, 0.25, 0.27)  # muro de piedra
    px.graphics.rectangle("fill", x, y + roof - 4, w, h - roof + 4)
    _color(0.19, 0.19, 0.21)
    for row in range(int(y + roof), int(y + h), 6):
        px.graphics.line(x, row, x + w, row)
    _color(0.3, 0.13, 0.11)  # tejado de tejas oscuras
    px.graphics.polygon("fill", [(x - 6, y + roof), (x + w + 6, y + roof), (x + w - 10, y), (x + 10, y)])
    _color(0.22, 0.09, 0.08)
    for row in range(int(y + 6), int(y + roof), 7):
        px.graphics.line(x + 4, row, x + w - 4, row)
    _color(0.38, 0.17, 0.14)
    px.graphics.line(x + 10, y, x + w - 10, y)
    if rng.random() < 0.5:  # tejado roto
        _color(0.07, 0.06, 0.07)
        hx = x + rng.uniform(0.2, 0.6) * w
        px.graphics.polygon("fill", [(hx, y + 12), (hx + 22, y + 16), (hx + 14, y + 30), (hx - 4, y + 26)])
    door = x + w * rng.uniform(0.3, 0.6)
    _color(0.16, 0.1, 0.07)
    px.graphics.rectangle("fill", door, y + h - 22, 14, 22)
    for wx in (x + 12, x + w - 26):
        if abs(wx - door) > 18:
            _color(0.95, 0.62, 0.25)  # ventana encendida
            px.graphics.rectangle("fill", wx, y + roof + 6, 12, 10)
            _color(0.2, 0.12, 0.08)
            px.graphics.line(wx + 6, y + roof + 6, wx + 6, y + roof + 15)
            lights.append((wx + 6, y + h + 6, 60, (0.55, 0.35, 0.15)))


def _church(x, y, w, h):
    _color(0.05, 0.05, 0.06, 0.6)
    px.graphics.rectangle("fill", x + 8, y + 10, w, h)
    _color(0.2, 0.2, 0.23)
    px.graphics.rectangle("fill", x, y + 40, w, h - 40)
    _color(0.15, 0.15, 0.18)
    for row in range(int(y + 46), int(y + h), 7):
        px.graphics.line(x, row, x + w, row)
    for tx in (x + 10, x + w - 46):  # torres con aguja
        _color(0.23, 0.23, 0.26)
        px.graphics.rectangle("fill", tx, y + 20, 36, h - 20)
        _color(0.12, 0.12, 0.15)
        px.graphics.polygon("fill", [(tx - 4, y + 22), (tx + 40, y + 22), (tx + 18, y - 40)])
        _color(0.6, 0.1, 0.12)
        px.graphics.rectangle("fill", tx + 13, y + 50, 10, 22)
    cx = x + w / 2
    _color(0.13, 0.13, 0.16)
    px.graphics.polygon("fill", [(x + 50, y + 44), (x + w - 50, y + 44), (cx, y - 8)])
    _color(0.68, 0.12, 0.14)  # rosetón
    px.graphics.circle("fill", cx, y + 70, 20)
    _color(0.3, 0.05, 0.07)
    px.graphics.circle("line", cx, y + 70, 20)
    for i in range(8):
        a = i * math.tau / 8
        px.graphics.line(cx, y + 70, cx + math.cos(a) * 19, y + 70 + math.sin(a) * 19)
    _color(0.1, 0.07, 0.06)  # portón
    px.graphics.rectangle("fill", cx - 16, y + h - 46, 32, 46)
    px.graphics.arc("fill", cx, y + h - 46, 16, math.pi, math.tau)
    _color(0.25, 0.25, 0.27)  # escalinata
    px.graphics.rectangle("fill", cx - 30, y + h - 6, 60, 6)
    lights.append((cx, y + 70, 70, (0.5, 0.08, 0.1)))


def _graveyard(x, y, w, h, rng):
    _color(0.09, 0.12, 0.08, 0.8)
    px.graphics.rectangle("fill", x, y, w, h)
    for _ in range(40):  # hierba
        _color(0.12, rng.uniform(0.17, 0.22), 0.1)
        px.graphics.circle("fill", x + rng.uniform(8, w - 8), y + rng.uniform(8, h - 8), rng.uniform(4, 10))
    for row in range(3):
        for column in range(6):
            gx, gy = x + 28 + column * 44 + rng.randint(-4, 4), y + 40 + row * 70 + rng.randint(-4, 4)
            _color(0.04, 0.04, 0.05, 0.5)
            px.graphics.ellipse("fill", gx + 6, gy + 14, 9, 4)
            if rng.random() < 0.4:  # cruz
                _color(0.42, 0.42, 0.44)
                px.graphics.rectangle("fill", gx - 2, gy - 6, 4, 20)
                px.graphics.rectangle("fill", gx - 7, gy - 1, 14, 4)
            else:  # lápida
                _color(0.38, 0.38, 0.41)
                px.graphics.rectangle("fill", gx - 6, gy - 2, 12, 16)
                px.graphics.arc("fill", gx, gy - 2, 6, math.pi, math.tau)
                _color(0.25, 0.25, 0.28)
                px.graphics.line(gx - 3, gy + 4, gx + 3, gy + 4)
            _block(gx - 6, gy - 2, 12, 14)
    _color(0.13, 0.13, 0.15)  # verja con una entrada al norte y otra al oeste
    for fx in range(int(x), int(x + w), 6):
        if not (x + 110 < fx < x + 170):
            px.graphics.line(fx, y - 8, fx, y + 2)
        px.graphics.line(fx, y + h - 8, fx, y + h + 2)
    for fy in range(int(y), int(y + h), 6):
        if not (y + 90 < fy < y + 150):
            px.graphics.line(x, fy - 8, x, fy + 2)
        px.graphics.line(x + w, fy - 8, x + w, fy + 2)
    px.graphics.line(x, y - 4, x + 110, y - 4)
    px.graphics.line(x + 170, y - 4, x + w, y - 4)
    px.graphics.line(x, y + h - 4, x + w, y + h - 4)
    _block(x, y - 6, 110, 8)
    _block(x + 170, y - 6, w - 170, 8)
    _block(x, y + h - 6, w, 8)
    _block(x - 2, y, 6, 90)
    _block(x - 2, y + 150, 6, h - 150)
    _block(x + w - 2, y, 6, h)


def _tree(x, y, rng):
    _color(0.03, 0.03, 0.04, 0.55)
    px.graphics.ellipse("fill", x + 4, y + 4, 16, 6)
    _color(0.13, 0.1, 0.09)
    px.graphics.rectangle("fill", x - 3, y - 26, 6, 30)
    for _ in range(6):  # ramas secas
        a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05)
        length = rng.uniform(10, 20)
        sx, sy = x, y - rng.uniform(14, 26)
        px.graphics.line(sx, sy, sx + math.cos(a) * length, sy + math.sin(a) * length)
    _block(x - 6, y - 6, 12, 10)


def _border(rng):
    """Bosque muerto y muro de piedra en el borde del pueblo."""
    _color(0.03, 0.035, 0.045)
    for rect in ((0, 0, WORLD_W, BORDER), (0, WORLD_H - BORDER, WORLD_W, BORDER),
                 (0, 0, BORDER, WORLD_H), (WORLD_W - BORDER, 0, BORDER, WORLD_H)):
        px.graphics.rectangle("fill", *rect)
    _color(0.16, 0.16, 0.18)
    px.graphics.set_line_width(3)
    px.graphics.rectangle("line", BORDER - 2, BORDER - 2, WORLD_W - 2 * BORDER + 4, WORLD_H - 2 * BORDER + 4)
    px.graphics.set_line_width(1)
    for _ in range(90):
        side = rng.randrange(4)
        along = rng.uniform(0, WORLD_W if side < 2 else WORLD_H)
        across = rng.uniform(4, BORDER - 6)
        x, y = [(along, across), (along, WORLD_H - across), (across, along), (WORLD_W - across, along)][side]
        _color(0.08, 0.07, 0.07)
        px.graphics.rectangle("fill", x - 2, y - 18, 4, 22)
        px.graphics.line(x, y - 12, x + rng.uniform(-12, 12), y - 22)


def build(seed=7):
    """Dibuja Black Hollow en un canvas y prepara sus choques y luces."""
    global world
    rng = random.Random(seed)
    solid[:] = bytearray(COLUMNS * ROWS)
    lights.clear()
    torches.clear()
    tile = _cobble_tile(rng)
    world = px.graphics.new_canvas(WORLD_W, WORLD_H)
    px.graphics.set_canvas(world)
    for y in range(0, WORLD_H, 64):
        for x in range(0, WORLD_W, 64):
            px.graphics.draw(tile, x, y)
    for y in range(0, WORLD_H, CELL):  # manchas de musgo y tierra: el suelo no se repite igual
        for x in range(0, WORLD_W, CELL):
            moss = px.math.noise(x * 0.004, y * 0.004)
            far = math.hypot((x - 800) / 1.6, y - 500) > 260
            if far and moss > 0.6:
                _color(0.07, 0.11, 0.06, min(0.85, (moss - 0.6) * 5))
                px.graphics.rectangle("fill", x, y, CELL, CELL)
            dirt = px.math.noise(x * 0.01 + 40, y * 0.01)
            if dirt > 0.62:
                _color(0.05, 0.04, 0.03, min(0.4, (dirt - 0.62) * 3))
                px.graphics.rectangle("fill", x, y, CELL, CELL)
    _color(0.3, 0.3, 0.34, 0.5)  # la plaza, rodeada de losas más claras
    px.graphics.set_line_width(3)
    px.graphics.ellipse("line", 800, 505, 190, 120)
    px.graphics.set_line_width(1)
    _graveyard(*GRAVEYARD, rng)
    for kind, x, y, w, h in BUILDINGS:
        if kind == "church":
            _church(x, y, w, h)
        else:
            _house(x, y, w, h, rng)
        _block(x, y, w, h)
    for x, y in TREES:
        _tree(x, y, rng)
    for x, y in BARRELS:
        _color(0.03, 0.03, 0.04, 0.5)
        px.graphics.ellipse("fill", x + 2, y + 6, 8, 3)
        _color(0.3, 0.2, 0.12)
        px.graphics.rectangle("fill", x - 6, y - 6, 12, 12)
        _color(0.18, 0.12, 0.08)
        px.graphics.line(x - 6, y - 2, x + 6, y - 2)
        px.graphics.line(x - 6, y + 2, x + 6, y + 2)
        _block(x - 6, y - 4, 12, 10)
    for x, y in TORCHES:
        _color(0.03, 0.03, 0.04, 0.5)
        px.graphics.ellipse("fill", x, y + 2, 7, 3)
        _color(0.15, 0.12, 0.1)
        px.graphics.line(x - 4, y + 2, x, y - 14)
        px.graphics.line(x + 4, y + 2, x, y - 14)
        px.graphics.line(x, y + 2, x, y - 14)
        _color(0.25, 0.2, 0.15)
        px.graphics.rectangle("fill", x - 3, y - 17, 6, 4)
        torches.append((x, y - 18))
        lights.append((x, y - 14, 120, (1.0, 0.62, 0.28)))
        _block(x - 3, y - 4, 6, 8)
    _border(rng)
    px.graphics.set_canvas()
    px.graphics.set_color(1, 1, 1)


def draw():
    """El mapa. Se llama con la cámara ya puesta."""
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(world)


def draw_flames(time):
    """Las llamas, que se mueven y brillan: se dibujan encima de la oscuridad."""
    px.graphics.set_blend_mode("add")
    for i, (x, y) in enumerate(torches):
        flicker = math.sin(time * 11 + i * 1.7) + math.sin(time * 17 + i)
        px.graphics.set_color(0.9, 0.45, 0.12)
        px.graphics.ellipse("fill", x, y - 2, 4 + flicker * 0.4, 6 + flicker * 0.7)
        px.graphics.set_color(1, 0.85, 0.45)
        px.graphics.ellipse("fill", x, y, 2, 3 + flicker * 0.3)
    px.graphics.set_blend_mode("alpha")
