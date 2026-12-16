"""Física con pymunk en PyPex.

Haz clic para soltar una bola (botón izquierdo) o una caja (derecho): caen,
rebotan, ruedan y se apilan. Espacio vacía la escena; Escape sale.

Necesita el extra de física:

    pip install "pypex-engine[physics]"
    pypex run examples/fisica
"""

import pymunk

import pypex as px

STEP = 1 / 120  # paso fijo: la simulación es estable y se repite igual
space = pymunk.Space()
space.gravity = (0, 900)  # en píxeles por segundo²: hacia abajo
pending = 0.0  # tiempo aún sin simular


def load():
    w, h = px.graphics.get_width(), px.graphics.get_height()
    for a, b in [((40, h - 40), (w - 40, h - 40)), ((40, 100), (40, h - 40)),
                 ((w - 40, 100), (w - 40, h - 40)), ((200, 300), (420, 340))]:
        wall = pymunk.Segment(space.static_body, a, b, 4)
        wall.friction = 0.8
        space.add(wall)
    for i in range(5):
        drop_ball(260 + i * 30, 60 - i * 40)


def drop_ball(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Circle(body, 14)
    shape.density, shape.friction, shape.elasticity = 1, 0.6, 0.7
    space.add(body, shape)


def drop_box(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Poly.create_box(body, (40, 30))
    shape.density, shape.friction = 1, 0.7
    space.add(body, shape)


def update(dt):
    global pending
    pending += dt
    while pending >= STEP:
        space.step(STEP)
        pending -= STEP
    for body in list(space.bodies):  # lo que se cae de la pantalla se quita
        if body.position.y > px.graphics.get_height() + 100:
            space.remove(body, *body.shapes)


def mousepressed(x, y, button):
    if button == 1:
        drop_ball(x, y)
    elif button == 2:
        drop_box(x, y)


def keypressed(key):
    if key == "space":
        for body in list(space.bodies):
            space.remove(body, *body.shapes)
    elif key == "escape":
        px.quit()


def draw():
    px.graphics.clear(0.08, 0.09, 0.12)
    for shape in space.shapes:
        if isinstance(shape, pymunk.Segment):
            px.graphics.set_color(0.6, 0.6, 0.7)
            px.graphics.set_line_width(8)
            px.graphics.line(*shape.a, *shape.b)
        elif isinstance(shape, pymunk.Circle):
            x, y = shape.body.position
            px.graphics.set_color(1, 0.75, 0.2)
            px.graphics.circle("fill", x, y, shape.radius)
            # una raya para ver cómo gira
            tip = shape.body.local_to_world((shape.radius, 0))
            px.graphics.set_color(0.3, 0.2, 0)
            px.graphics.set_line_width(2)
            px.graphics.line(x, y, *tip)
        else:
            corners = [shape.body.local_to_world(v) for v in shape.get_vertices()]
            px.graphics.set_color(0.4, 0.8, 1)
            px.graphics.set_line_width(3)
            for a, b in zip(corners, corners[1:] + corners[:1]):
                px.graphics.line(*a, *b)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Cuerpos: {len(space.bodies)}   clic: bola · derecho: caja · "
                      "espacio: vaciar", 50, 20)


px.run("Física con pymunk", 640, 480)
