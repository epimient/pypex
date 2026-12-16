"""Derribo, paso 4: dianas que se rompen y puntos.

Tensa la honda con el ratón y suelta para lanzar la piedra.
Necesita pip install "pypex-engine[physics]".
"""

import pymunk

import pypex as px

WIDTH, HEIGHT = 960, 540
GROUND = 500  # altura del suelo
SLING = (160, 380)  # donde espera la piedra
MAX_PULL = 110  # cuánto se puede tensar la honda, en píxeles
POWER = 8  # velocidad por píxel tensado
STEP = 1 / 120  # paso fijo de la física
CELL = 40  # cada carácter de un nivel es una casilla de 40×40
TARGET = 1  # collision_type de las dianas
BREAK = 60  # impulso que rompe una diana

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
boxes, targets, broken = [], [], set()
ball = None  # la piedra en vuelo, o None
still = 0.0  # segundos que lleva la piedra casi parada
pulling = False  # True mientras se tensa la honda con el ratón
score = 0


def load():
    global images, font
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in ("box", "target", "ball")}
    font = px.graphics.new_font(size=22)
    px.graphics.set_background_color(0.55, 0.78, 0.95)
    floor = pymunk.Segment(space.static_body, (-200, GROUND), (WIDTH + 200, GROUND), 2)
    floor.friction = 1.0
    space.add(floor)
    space.on_collision(TARGET, post_solve=hit)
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
    shape.collision_type = TARGET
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


def hit(arbiter, space, data):
    """pymunk avisa tras cada choque de una diana: si fue fuerte, se rompe."""
    if arbiter.total_impulse.length > BREAK:
        broken.update(shape for shape in arbiter.shapes if shape.collision_type == TARGET)


def pull():
    """Hacia dónde está tensada la honda: el ratón, a MAX_PULL como mucho."""
    mx, my = px.mouse.get_position()
    dx, dy = mx - SLING[0], my - SLING[1]
    length = (dx * dx + dy * dy) ** 0.5
    if length > MAX_PULL:
        dx, dy = dx * MAX_PULL / length, dy * MAX_PULL / length
    return dx, dy


def launch(dx, dy):
    global ball, still
    ball = pymunk.Body()
    ball.position = (SLING[0] + dx, SLING[1] + dy)
    ball.velocity = (-dx * POWER, -dy * POWER)  # sale hacia el lado contrario
    shape = pymunk.Circle(ball, 14)
    shape.mass, shape.friction, shape.elasticity = 2, 0.8, 0.3
    space.add(ball, shape)
    still = 0.0


def update(dt):
    global pending, score, ball, still
    pending += dt
    while pending >= STEP:  # pasos fijos: estable y siempre igual
        space.step(STEP)
        pending -= STEP
    for shape in targets:
        if shape.body.position.y > HEIGHT + 100:  # se cayó de la pantalla
            broken.add(shape)
    for shape in broken:
        space.remove(shape.body, shape)
        targets.remove(shape)
        score += 100
    broken.clear()
    if ball is not None:
        still = still + dt if ball.velocity.length < 15 else 0.0
        if still > 1 or ball.position.x > WIDTH + 100 or ball.position.y > HEIGHT + 100:
            space.remove(ball, *ball.shapes)
            ball = None


def mousepressed(x, y, button):
    global pulling
    if button == 1 and ball is None:
        pulling = True


def mousereleased(x, y, button):
    global pulling
    if button == 1 and pulling:
        pulling = False
        dx, dy = pull()
        if dx * dx + dy * dy > 15 * 15:  # un clic sin tensar no dispara
            launch(dx, dy)


def draw_body(image, body, size):
    """Dibuja una imagen centrada en el cuerpo y girada como él."""
    x, y = body.position
    px.graphics.draw(image, x, y, angle=body.angle, origin_x=size / 2, origin_y=size / 2)


def draw_aim():
    """La honda y, mientras se tensa, los puntos de la trayectoria."""
    px.graphics.set_color(0.35, 0.2, 0.1)
    px.graphics.rectangle("fill", SLING[0] - 6, SLING[1], 12, GROUND - SLING[1])
    if ball is not None:
        return
    dx, dy = pull() if pulling else (0, 0)
    x, y = SLING[0] + dx, SLING[1] + dy
    if pulling:
        px.graphics.set_color(1, 1, 1, 0.8)
        for i in range(1, 12):
            t = i * 0.08
            px.graphics.circle("fill", x - dx * POWER * t, y - dy * POWER * t + 450 * t * t, 3)
        px.graphics.set_color(0.25, 0.15, 0.08)
        px.graphics.set_line_width(4)
        px.graphics.line(SLING[0], SLING[1], x, y)
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images["ball"], x - 14, y - 14)


def draw():
    px.graphics.set_color(0.3, 0.6, 0.25)
    px.graphics.rectangle("fill", 0, GROUND, WIDTH, HEIGHT - GROUND)
    px.graphics.set_color(1, 1, 1)
    for body in boxes:
        draw_body(images["box"], body, CELL)
    for shape in targets:
        draw_body(images["target"], shape.body, 36)
    if ball is not None:
        draw_body(images["ball"], ball, 28)
    draw_aim()
    px.graphics.set_color(0.1, 0.1, 0.15)
    px.graphics.set_font(font)
    px.graphics.print(f"Puntos: {score}", 20, 16)


px.run("Derribo · paso 4", WIDTH, HEIGHT)
