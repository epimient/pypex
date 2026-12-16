"""Derribo, paso 2: una torre escrita como texto, con dianas.

Necesita pip install "pypex-engine[physics]".
"""

import pymunk

import pypex as px

WIDTH, HEIGHT = 960, 540
GROUND = 500  # altura del suelo
STEP = 1 / 120  # paso fijo de la física
CELL = 40  # cada carácter de un nivel es una casilla de 40×40

LEVEL = """
...o.o...
...###...
..o###o..
..#####..
.#######.
"""

space = pymunk.Space()
space.gravity = (0, 900)  # píxeles por segundo²; y positiva es hacia abajo
space.iterations = 30  # más precisión: las pilas de cajas no tiemblan
space.sleep_time_threshold = 0.5  # lo que está quieto medio segundo se duerme
pending = 0.0  # tiempo aún sin simular
boxes, targets = [], []


def load():
    global images
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in ("box", "target", "ball")}
    px.graphics.set_background_color(0.55, 0.78, 0.95)
    floor = pymunk.Segment(space.static_body, (-200, GROUND), (WIDTH + 200, GROUND), 2)
    floor.friction = 1.0
    space.add(floor)
    build(LEVEL)


def add_box(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Poly.create_box(body, (CELL, CELL))
    shape.mass, shape.friction = 1, 0.8
    space.add(body, shape)
    boxes.append(body)


def add_target(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Circle(body, 18)
    shape.mass, shape.friction = 0.5, 0.8
    space.add(body, shape)
    targets.append(shape)


def build(text):
    """Coloca las cajas (#) y dianas (o) de un nivel; la última fila toca el suelo."""
    rows = text.strip("\n").splitlines()
    left = WIDTH - 80 - len(rows[0]) * CELL
    for row, line in enumerate(rows):
        for column, char in enumerate(line):
            x = left + column * CELL + CELL / 2
            y = GROUND - (len(rows) - row) * CELL + CELL / 2
            if char == "#":
                add_box(x, y)
            elif char == "o":
                add_target(x, y)


def update(dt):
    global pending
    pending += dt
    while pending >= STEP:  # pasos fijos: estable y siempre igual
        space.step(STEP)
        pending -= STEP


def draw_body(image, body, size):
    """Dibuja una imagen centrada en el cuerpo y girada como él."""
    x, y = body.position
    px.graphics.draw(image, x, y, angle=body.angle, origin_x=size / 2, origin_y=size / 2)


def draw():
    px.graphics.set_color(0.3, 0.6, 0.25)
    px.graphics.rectangle("fill", 0, GROUND, WIDTH, HEIGHT - GROUND)
    px.graphics.set_color(1, 1, 1)
    for body in boxes:
        draw_body(images["box"], body, CELL)
    for shape in targets:
        draw_body(images["target"], shape.body, 36)


px.run("Derribo · paso 2", WIDTH, HEIGHT)
