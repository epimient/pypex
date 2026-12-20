"""Paso 2 del tutorial de Luciérnaga: las hojas, que son las palas."""

import math

import pypex as px

WIDTH, HEIGHT = 540, 720
RADIUS = 11  # de la luciérnaga
START = (499, 668)  # donde espera, en el carril de lanzamiento
LANE = 478  # a la derecha de esta x está el carril
MAX_SPEED = 1150  # más rápido podría atravesar una pared
MAX_LAUNCH = 1120
CHARGE_TIME = 1.0  # segundos para cargar el lanzamiento entero

LEAF = 70  # largo de una hoja (pala)
LEAF_SPEED = 21  # radianes por segundo
LEAVES = {  # lado: (x, y del eje, giro en reposo, giro arriba)
    "left": (163, 628, 0.45, -0.5),
    "right": (335, 628, -0.45, 0.5),
}
KEYS = {"left": ("left", "a"), "right": ("right", "d")}

ARCH = [(270 + 250 * math.cos(math.radians(a)), 270 + 250 * math.sin(math.radians(a))) for a in range(180, 361, 6)]
WALLS = [  # cada pared es una línea quebrada
    [(20, 730), *ARCH, (520, 730)],
    [(478, 200), (478, 730)],
    [(60, 500), (60, 560), (168, 619)],  # las guías acaban a ras de las hojas: sin escalón
    [(438, 500), (438, 560), (330, 619)],
]

flies = []  # los cuerpos de las luciérnagas en la mesa
charge = 0.0


def load():
    global images
    images = {name: px.graphics.new_sprite(f"assets/{name}.png")
              for name in ("garden", "firefly", "leaf")}
    build()
    new_fly(*START)


def build():
    """Crea el mundo y todo lo que no cambia durante la partida."""
    global world, leaves
    world = px.physics.new_world(gravity_y=700)
    for wall in WALLS:
        for (x1, y1), (x2, y2) in zip(wall, wall[1:]):
            px.physics.new_edge(world, x1, y1, x2, y2, friction=0.3, restitution=0.8)
    px.physics.new_edge(world, LANE, START[1] + RADIUS, 520, START[1] + RADIUS, restitution=0)
    leaves = {side: new_leaf(side) for side in LEAVES}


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
    px.physics.new_circle(body, RADIUS, friction=0.3, restitution=0.5)
    flies.append(body)
    return body


def in_lane(body):
    """Está posada en el carril, lista para lanzar."""
    x, y = body.get_position()
    return x > LANE and y > START[1] - 12


def update(dt):
    move_leaves(dt)
    launch_waiting(dt)
    world.update(dt)
    for body in list(flies):
        limit_speed(body)
        if body.get_position()[1] > HEIGHT + 20:  # se cayó de la mesa
            flies.remove(body)
            body.destroy()
    if not flies:
        new_fly(*START)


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


def keypressed(key):
    if key == "escape":
        px.quit()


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
    # El resorte del carril se encoge al cargar.
    px.graphics.set_color(0.75, 0.85, 0.45)
    px.graphics.rectangle("fill", LANE + 5, START[1] + RADIUS + charge * 22, 520 - LANE - 10, 6)
    px.graphics.set_color(1, 1, 1)
    for side, (x, y, _, _) in LEAVES.items():
        px.graphics.draw(images["leaf"], x, y, angle=leaves[side].get_angle(), origin_x=12,
                         origin_y=images["leaf"].height / 2, scale_x=1 if side == "left" else -1, scale_y=1)
    for body in flies:
        centered(images["firefly"], *body.get_position(), angle=body.get_angle())
    px.graphics.print("Espacio: lanzar   Flechas o A/D: hojas", 12, 10)


px.run("Luciérnaga · paso 2", WIDTH, HEIGHT)
