"""Paso 4 del tutorial de Luciérnaga: flores, molinillo y varias luciérnagas."""

import math
import random

import pypex as px

WIDTH, HEIGHT = 540, 720
RADIUS = 11  # de la luciérnaga
START = (499, 668)  # donde espera, en el carril de lanzamiento
LANE = 478  # a la derecha de esta x está el carril
MAX_SPEED = 1150  # más rápido podría atravesar una pared
MAX_LAUNCH = 1120
CHARGE_TIME = 1.0  # segundos para cargar el lanzamiento entero
BALLS = 3

LEAF = 70  # largo de una hoja (pala)
LEAF_SPEED = 21  # radianes por segundo
LEAVES = {  # lado: (x, y del eje, giro en reposo, giro arriba)
    "left": (163, 628, 0.45, -0.5),
    "right": (335, 628, -0.45, 0.5),
}
KEYS = {"left": ("left", "a"), "right": ("right", "d")}
MUSHROOMS = [(180, 235), (318, 235), (249, 335)]
MUSHROOM_RADIUS = 27
BRAMBLES = [  # zarzas: (puntos, hacia dónde empujan)
    ([(95, 460), (95, 540), (140, 572)], (0.928, -0.373)),
    ([(403, 460), (403, 540), (358, 572)], (-0.928, -0.373)),
]
FLOWERS = [(34, 330), (34, 380), (34, 430), (464, 330), (464, 380), (464, 430)]
MILL = (95, 235)
MAX_FLYING = 3  # luciérnagas a la vez

ARCH = [(270 + 250 * math.cos(math.radians(a)), 270 + 250 * math.sin(math.radians(a))) for a in range(180, 361, 6)]
WALLS = [  # cada pared es una línea quebrada
    [(20, 730), *ARCH, (520, 730)],
    [(478, 200), (478, 730)],
    [(60, 500), (60, 560), (168, 619)],  # las guías acaban a ras de las hojas: sin escalón
    [(438, 500), (438, 560), (330, 619)],
]

flies = []  # los cuerpos de las luciérnagas en la mesa
charge = 0.0
score = 0
balls = BALLS
bloomed = [False] * len(FLOWERS)


def load():
    global images
    images = {name: px.graphics.new_sprite(f"assets/{name}.png")
              for name in ("garden", "firefly", "leaf", "mushroom", "flower", "bud")}
    build()
    new_fly(*START)


def build():
    """Crea el mundo y todo lo que no cambia durante la partida."""
    global world, leaves, mill
    world = px.physics.new_world(gravity_y=700)
    world.set_callbacks(begin=touch)
    for wall in WALLS:
        for (x1, y1), (x2, y2) in zip(wall, wall[1:]):
            px.physics.new_edge(world, x1, y1, x2, y2, friction=0.3, restitution=0.8)
    px.physics.new_edge(world, LANE, START[1] + RADIUS, 520, START[1] + RADIUS, restitution=0)
    leaves = {side: new_leaf(side) for side in LEAVES}
    for i, (x, y) in enumerate(MUSHROOMS):
        fixed(x, y, MUSHROOM_RADIUS, ("mushroom", i))
    for i, (points, _) in enumerate(BRAMBLES):
        px.physics.new_polygon(px.physics.new_body(world, 0, 0, "static"), points, data=("bramble", i))
    for i, (x, y) in enumerate(FLOWERS):
        fixed(x, y, 13, ("flower", i))
    mill = px.physics.new_body(world, *MILL)
    px.physics.new_rectangle(mill, 60, 7, density=0.3)
    px.physics.new_rectangle(mill, 7, 60, density=0.3)
    px.physics.new_revolute_joint(world, mill, *MILL)


def fixed(x, y, radius, data):
    px.physics.new_circle(px.physics.new_body(world, x, y, "static"), radius, data=data)


def new_leaf(side):
    """Una pala: un cuerpo "kinematic" que gira alrededor de su eje."""
    x, y, rest, _ = LEAVES[side]
    out = 1 if side == "left" else -1
    body = px.physics.new_body(world, x, y, "kinematic")
    body.set_angle(rest)
    px.physics.new_circle(body, 10, restitution=0.4)
    px.physics.new_polygon(body, [(0, -10), (out * LEAF, -5), (out * (LEAF + 4), 0), (out * LEAF, 5), (0, 10)],
                           restitution=0.4)
    return body


def new_fly(x, y):
    body = px.physics.new_body(world, x, y)
    px.physics.new_circle(body, RADIUS, friction=0.3, restitution=0.5, data="fly")
    flies.append(body)
    return body


def in_lane(body):
    """Está posada en el carril, lista para lanzar."""
    x, y = body.get_position()
    return x > LANE and y > START[1] - 12


def touch(a, b):
    for shape, other in ((a, b), (b, a)):
        if other.data == "fly" and isinstance(shape.data, tuple):
            hit(shape.data, other.get_body())


def hit(what, body):
    global score
    kind, number = what
    x, y = body.get_position()
    if kind == "mushroom":
        cx, cy = MUSHROOMS[number]
        distance = math.hypot(x - cx, y - cy) or 1
        body.set_velocity((x - cx) / distance * 560, (y - cy) / distance * 560)
        score += 50
    elif kind == "bramble":
        points, (nx, ny) = BRAMBLES[number]
        if (x - points[0][0]) * nx + (y - points[0][1]) * ny > 0:  # solo el lado que mira a la mesa
            vx, vy = body.get_velocity()
            body.set_velocity(vx + nx * 420, vy + ny * 420)
            score += 10
    elif kind == "flower" and not bloomed[number]:
        bloomed[number] = True
        score += 100
        if all(bloomed):
            garden_complete()


def garden_complete():
    """Todas las flores abiertas: premio y otra luciérnaga."""
    global score
    score += 1000
    bloomed[:] = [False] * len(FLOWERS)
    if len(flies) < MAX_FLYING:
        new_fly(249, 150).set_velocity(random.choice((-120, 120)), 0)


def update(dt):
    move_leaves(dt)
    launch_waiting(dt)
    world.update(dt)
    mill.set_angular_velocity(mill.get_angular_velocity() * max(0.0, 1 - 0.8 * dt))  # se va frenando
    for body in list(flies):
        limit_speed(body)
        if body.get_position()[1] > HEIGHT + 20:  # se cayó de la mesa
            flies.remove(body)
            body.destroy()
    if not flies and balls > 0:
        lose_ball()


def move_leaves(dt):
    """Cada hoja gira hacia su sitio, sin pasarse, a LEAF_SPEED como mucho."""
    for side, body in leaves.items():
        _, _, rest, up = LEAVES[side]
        left = (up if px.keyboard.is_down(*KEYS[side]) else rest) - body.get_angle()
        speed = max(-LEAF_SPEED, min(LEAF_SPEED, left / dt)) if dt > 0 and abs(left) > 0.005 else 0
        body.set_angular_velocity(speed)


def launch_waiting(dt):
    """Mantener carga; soltar lanza."""
    global charge
    waiting = [body for body in flies if in_lane(body)]
    if waiting and px.keyboard.is_down("space"):
        charge = min(1.0, charge + dt / CHARGE_TIME)
    elif waiting and charge > 0:
        for body in waiting:
            body.set_velocity(0, -MAX_LAUNCH * (0.45 + 0.55 * charge))
        charge = 0.0
    else:
        charge = 0.0


def limit_speed(body):
    vx, vy = body.get_velocity()
    speed = math.hypot(vx, vy)
    if speed > MAX_SPEED:
        body.set_velocity(vx * MAX_SPEED / speed, vy * MAX_SPEED / speed)


def lose_ball():
    global balls
    balls -= 1
    if balls > 0:
        new_fly(*START)


def new_game():
    global score, balls
    score, balls = 0, BALLS
    bloomed[:] = [False] * len(FLOWERS)
    new_fly(*START)


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "return" and balls == 0:
        new_game()


def centered(image, x, y, **options):
    px.graphics.draw(image, x, y, origin_x=image.width / 2, origin_y=image.height / 2, **options)


def draw():
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images["garden"], 0, 0)
    px.graphics.set_line_width(6)
    px.graphics.set_color(0.36, 0.25, 0.17)
    for wall in WALLS:
        for start, end in zip(wall, wall[1:]):
            px.graphics.line(*start, *end)
    px.graphics.set_color(0.25, 0.42, 0.24)
    for points, _ in BRAMBLES:
        px.graphics.polygon("fill", points)
    # El resorte del carril se encoge al cargar.
    px.graphics.set_color(0.75, 0.85, 0.45)
    px.graphics.rectangle("fill", LANE + 5, START[1] + RADIUS + charge * 22, 520 - LANE - 10, 6)
    px.graphics.set_color(1, 1, 1)
    for x, y in MUSHROOMS:
        centered(images["mushroom"], x, y)
    for i, (x, y) in enumerate(FLOWERS):
        centered(images["flower" if bloomed[i] else "bud"], x, y)
    draw_mill()
    for side, (x, y, _, _) in LEAVES.items():
        px.graphics.draw(images["leaf"], x, y, angle=leaves[side].get_angle(), origin_x=12,
                         origin_y=images["leaf"].height / 2, scale_x=1 if side == "left" else -1, scale_y=1)
    for body in flies:
        centered(images["firefly"], *body.get_position(), angle=body.get_angle())
    px.graphics.print(f"Puntos: {score}   Luciérnagas: {balls}", 12, 10)
    if balls == 0:
        px.graphics.printf("Fin de la noche. Enter para jugar otra vez", 0, 420, 498, "center")


def draw_mill():
    px.graphics.push()
    px.graphics.translate(*MILL)
    px.graphics.rotate(mill.get_angle())
    px.graphics.rectangle("fill", -30, -3.5, 60, 7)
    px.graphics.rectangle("fill", -3.5, -30, 7, 60)
    px.graphics.pop()


px.run("Luciérnaga · paso 4", WIDTH, HEIGHT)
