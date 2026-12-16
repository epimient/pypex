"""Derribo, paso 1: un mundo con gravedad y cajas que caen.

Haz clic para soltar más cajas. Necesita pip install "pypex-engine[physics]".
"""

import pymunk

import pypex as px

WIDTH, HEIGHT = 960, 540
GROUND = 500  # altura del suelo
STEP = 1 / 120  # paso fijo de la física
CELL = 40

space = pymunk.Space()
space.gravity = (0, 900)  # píxeles por segundo²; y positiva es hacia abajo
pending = 0.0  # tiempo aún sin simular
boxes = []


def load():
    global images
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in ("box", "target", "ball")}
    px.graphics.set_background_color(0.55, 0.78, 0.95)
    floor = pymunk.Segment(space.static_body, (-200, GROUND), (WIDTH + 200, GROUND), 2)
    floor.friction = 1.0
    space.add(floor)
    add_box(700, 100)
    add_box(715, 20)
    add_box(690, -60)


def add_box(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Poly.create_box(body, (CELL, CELL))
    shape.mass, shape.friction = 1, 0.8
    space.add(body, shape)
    boxes.append(body)


def update(dt):
    global pending
    pending += dt
    while pending >= STEP:  # pasos fijos: estable y siempre igual
        space.step(STEP)
        pending -= STEP


def mousepressed(x, y, button):
    add_box(x, y)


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


px.run("Derribo · paso 1", WIDTH, HEIGHT)
