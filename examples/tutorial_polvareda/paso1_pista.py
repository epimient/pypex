"""Paso 1 del tutorial de Polvareda: una pista por piezas y una rueda que rueda."""

import math

import pypex as px

WIDTH, HEIGHT = 960, 540
GAP = 20  # un punto del terreno cada 20 píxeles
START_X = 300
WHEEL = 15  # radio de las ruedas

PIECES = [  # clase, largo y altura
    ("hill", 700, 70), ("flat", 300, 0), ("ramp", 320, 60), ("flat", 500, 0), ("hill", 800, 130), ("bumps", 480, 16),
    ("slope", 700, 150), ("slope", 800, -200), ("ramp", 360, 80), ("flat", 800, 0), ("hill", 900, 150),
]

camera = [0.0, 0.0]


def piece(kind, length, height):
    """Alturas (hacia arriba) de una pieza, de 0 a ``length``, sin su último punto."""
    count = round(length / GAP)
    for i in range(count):
        t = i / count
        if kind == "hill":  # loma, o badén si la altura es negativa
            yield height * (1 - math.cos(math.tau * t)) / 2
        elif kind == "slope":  # cuesta: el circuito sigue a otra altura
            yield height * (1 - math.cos(math.pi * t)) / 2
        elif kind == "ramp":  # rampa de salto, con caída detrás del labio
            yield height * (t / 0.75) ** 2 if t <= 0.75 else height * (1 - t) / 0.25
        elif kind == "bumps":  # montículos seguidos
            yield height * (1 - math.cos(math.tau * t * round(length / 120))) / 2
        else:  # "flat"
            yield 0.0


def build_track(pieces):
    """Lista de ``y`` del suelo, una cada GAP píxeles (la ``y`` crece hacia abajo)."""
    ground, level = [], 0.0
    for kind, length, height in [("flat", 600, 0), *pieces, ("flat", 1400, 0)]:
        ground += [level - up for up in piece(kind, length, height)]
        if kind == "slope":
            level -= height
    return ground


def height_at(ground, x):
    """``y`` del suelo en ``x``, entre los dos puntos más cercanos."""
    place = max(0.0, min(len(ground) - 1.001, x / GAP))
    i = int(place)
    return ground[i] + (ground[i + 1] - ground[i]) * (place - i)


def new_world():
    """Un mundo con la pista entera, hecha de líneas."""
    world = px.physics.new_world(gravity_y=900)
    for i in range(len(ground) - 1):
        px.physics.new_edge(world, i * GAP, ground[i], (i + 1) * GAP, ground[i + 1], restitution=0, data="ground")
    for i in (0, len(ground) - 1):  # una pared en cada punta: nadie se sale
        px.physics.new_edge(world, i * GAP, ground[i] - 900, i * GAP, ground[i])
    return world


def load():
    global ground, world, wheel, image
    image = px.graphics.new_sprite("assets/wheel.png")
    ground = build_track(PIECES)
    world = new_world()
    wheel = px.physics.new_body(world, START_X, ground[0] - 100)
    px.physics.new_circle(wheel, WHEEL, restitution=0.4)


def update(dt):
    push = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    wheel.apply_force(push * 900 * wheel.get_mass(), 0)
    world.update(dt)
    follow(wheel, dt)


def follow(body, dt):
    """La cámara va detrás, suave."""
    x, y = body.get_position()
    camera[0] += (max(0, x - 330) - camera[0]) * min(1, 8 * dt)
    camera[1] += (y - 330 - camera[1]) * min(1, 5 * dt)


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "r":
        load()


def draw():
    px.graphics.clear(0.96, 0.78, 0.52)
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_ground()
    px.graphics.draw(image, *wheel.get_position(), angle=wheel.get_angle(), centered=True)
    px.graphics.pop()
    write("Izquierda y derecha: empujar la rueda   R: otra vez", 20)


def write(text, y):
    px.graphics.set_color(0.2, 0.1, 0.1)
    px.graphics.print(text, 20, y)


def draw_ground():
    first = max(0, int(camera[0] / GAP) - 1)
    last = min(len(ground), first + WIDTH // GAP + 4)
    points = [(i * GAP, ground[i]) for i in range(first, last)]
    bottom = max(camera[1] + HEIGHT, max(y for _, y in points)) + 10
    px.graphics.set_color(0.62, 0.36, 0.22)
    px.graphics.polygon("fill", [(points[0][0], bottom), *points, (points[-1][0], bottom)])
    px.graphics.set_color(0.95, 0.74, 0.44)
    px.graphics.set_line_width(5)
    for start, end in zip(points, points[1:]):
        px.graphics.line(*start, *end)


px.run("Polvareda · paso 1", WIDTH, HEIGHT)
