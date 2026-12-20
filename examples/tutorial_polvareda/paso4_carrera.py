"""Paso 4 del tutorial de Polvareda: troncos, rivales y meta."""

import math

import pypex as px

WIDTH, HEIGHT = 960, 540
GAP = 20  # un punto del terreno cada 20 píxeles
START_X = 300
WHEEL = 15  # radio de las ruedas
BASE = 34  # de la moto al centro de cada rueda
TOP_SPEED = 640  # píxeles por segundo
POWER = 560  # aceleración del motor, en píxeles por segundo²
SPRING = 9  # oscilaciones por segundo de la suspensión
GRIP = 240  # cuánto ayuda el piloto a mantener la moto paralela al suelo
AIR_SPIN = 11  # radianes por segundo al inclinarse en el aire
TAP = 0.3  # parte de ese giro con un toque de tecla; manteniendo, crece hasta entero
HOLD_TIME = 0.4  # segundos que tarda en crecer
JUMP = 360  # velocidad de un salto cargado del todo, en píxeles por segundo
CHARGE_TIME = 0.4  # segundos para cargarlo
FALL_TIME = 1.5  # segundos en el suelo tras una caída
LOG = ("log", 60, 24)
RIVALS = [((0.35, 0.85, 0.45), 0.94), ((1.0, 0.8, 0.25), 1.0)]  # color y velocidad

PIECES = [  # clase, largo y altura
    ("hill", 700, 70), ("flat", 300, 0), ("ramp", 320, 60), ("flat", 500, 0), LOG, ("flat", 300, 0),
    ("hill", 800, 130), ("bumps", 480, 16), ("slope", 700, 150), ("slope", 800, -200), ("ramp", 360, 80),
    ("flat", 500, 0), LOG, ("flat", 400, 0), LOG, ("flat", 300, 0), ("hill", 900, 150),
]

camera = [0.0, 0.0]
clock = 0.0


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
        elif kind == "log":  # tronco: hay que saltarlo
            yield height if i else 0.0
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


def slope_at(ground, x):
    """Inclinación del suelo bajo una moto, en radianes."""
    return math.atan2(height_at(ground, x + BASE) - height_at(ground, x - BASE), 2 * BASE)


def turned(angle):
    """El mismo ángulo entre -π y π."""
    return (angle + math.pi) % math.tau - math.pi


def find_logs(pieces):
    """La ``x`` del centro de cada tronco."""
    x, logs = 600, []
    for kind, length, _ in pieces:
        if kind == "log":
            logs.append(x + length * 2 / 3)
        x += round(length / GAP) * GAP
    return logs


def new_world():
    """Un mundo con la pista entera, hecha de líneas."""
    world = px.physics.new_world(gravity_y=900)
    for i in range(len(ground) - 1):
        px.physics.new_edge(world, i * GAP, ground[i], (i + 1) * GAP, ground[i + 1], restitution=0, data="ground")
    for i in (0, len(ground) - 1):  # una pared en cada punta: nadie se sale
        px.physics.new_edge(world, i * GAP, ground[i] - 900, i * GAP, ground[i])
    return world


def load():
    global ground, logs, images
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in ("body", "rider", "wheel")}
    ground = build_track(PIECES)
    logs = find_logs(PIECES)
    start_race()


def start_race():
    global bikes, clock
    bikes = [new_bike((1.0, 0.35, 0.25))] + [new_bike(color, skill) for color, skill in RIVALS]
    clock = 0.0


def new_bike(color, skill=1.0):
    bike = {"world": new_world(), "color": color, "throttle": 0.0, "lean": 0.0, "held": 0.0, "jumping": False,
            "charge": 0.0, "air": 0.0, "fallen": 0.0, "skill": skill, "time": None}
    bike["world"].set_callbacks(begin=lambda a, b: touch(bike, a, b))
    mount(bike, START_X)
    return bike


def mount(bike, x):
    """Monta la moto, quieta y derecha, sobre la pista."""
    for body in bike.get("parts", []):
        body.destroy()
    y = min(height_at(ground, x + side * BASE) for side in (-1, 0, 1)) - WHEEL - 24
    frame = px.physics.new_body(bike["world"], x, y)
    px.physics.new_rectangle(frame, 48, 14, friction=0.4)
    px.physics.new_polygon(frame, [(-14, -7), (8, -7), (6, -30), (-8, -30)], density=0.1, friction=0.4, data="rider")
    bike.update(frame=frame, parts=[frame], wheels=[], hubs=[], stuck=0.0)
    for side in (-1, 1):
        add_wheel(bike, x, y, side)
    bike["mass"] = sum(body.get_mass() for body in bike["parts"])
    frame.set_angle(slope_at(ground, x) * 0.5)


def add_wheel(bike, x, y, side):
    """Una rueda al final de un brazo con bisagra, y el muelle que la sujeta."""
    world, frame = bike["world"], bike["frame"]
    wheel_x, wheel_y, pivot_x, pivot_y = x + side * BASE, y + 22, x + side * 5, y + 5
    arm = px.physics.new_body(world, (wheel_x + pivot_x) / 2, (wheel_y + pivot_y) / 2)
    arm.set_angle(math.atan2(wheel_y - pivot_y, wheel_x - pivot_x))
    px.physics.new_rectangle(arm, BASE - 4, 4, density=0.7, sensor=True)
    wheel = px.physics.new_body(world, wheel_x, wheel_y)
    px.physics.new_circle(wheel, WHEEL, density=0.5, friction=1.4)
    px.physics.new_revolute_joint(frame, arm, pivot_x, pivot_y)
    hub = px.physics.new_revolute_joint(arm, wheel, wheel_x, wheel_y)
    top_x, top_y = x + side * (BASE - 8), y - 10
    px.physics.new_spring_joint(frame, wheel, top_x, top_y, wheel_x, wheel_y, frequency=SPRING, damping=0.6,
                                length=math.dist((top_x, top_y), (wheel_x, wheel_y)) + 5)
    bike["wheels"].append(wheel)
    bike["hubs"].append(hub)
    bike["parts"] += [arm, wheel]


def drive(bike):
    """Motor en las dos ruedas, más en la de atrás; el freno las para."""
    for hub, share in zip(bike["hubs"], (0.6, 0.4)):
        force = bike["mass"] * WHEEL * share
        if bike["throttle"] > 0:
            hub.set_motor(TOP_SPEED * bike["skill"] / WHEEL, POWER * force)
        elif bike["throttle"] < 0:
            hub.set_motor(-120 / WHEEL, 700 * force)
        else:
            hub.set_motor(0, 40 * force)


def touch(bike, a, b):
    """Si el piloto toca el suelo, hay caída."""
    if {a.data, b.data} == {"rider", "ground"} and bike["fallen"] == 0:
        bike["fallen"] = FALL_TIME


def on_ground(bike):
    """Cuántas ruedas tocan (o casi) el suelo."""
    places = [wheel.get_position() for wheel in bike["wheels"]]
    return sum(y + WHEEL > height_at(ground, x) - 5 for x, y in places)


def balance(bike, dt):
    """En el suelo, el piloto busca la pendiente; en el aire, manda el jugador."""
    frame = bike["frame"]
    speed = frame.get_angular_velocity()
    if on_ground(bike):
        bike["air"] = 0.0
        miss = turned(slope_at(ground, frame.get_position()[0]) - frame.get_angle())
        push = miss * GRIP - speed * GRIP / 7
        frame.set_angular_velocity(speed + max(-60, min(60, push)) * dt)
    else:
        bike["air"] += dt
        turn(bike, (bike["lean"] * AIR_SPIN - speed) * 10 * dt)


def turn(bike, spin):
    """Suma giro a la moto entera, alrededor de su centro de masas."""
    places = [(body, *body.get_position(), body.get_mass()) for body in bike["parts"]]
    center_x = sum(x * mass for _, x, _, mass in places) / bike["mass"]
    center_y = sum(y * mass for _, _, y, mass in places) / bike["mass"]
    for body, x, y, _ in places:
        vx, vy = body.get_velocity()
        body.set_velocity(vx - spin * (y - center_y), vy + spin * (x - center_x))
        if body not in bike["wheels"]:
            body.set_angular_velocity(body.get_angular_velocity() + spin)


def lean_keys(bike, direction, dt):
    """Inclinar con teclas (-1, 0 o 1): un toque corrige; mantener, voltea."""
    same_way = direction and direction * bike["lean"] > 0
    bike["held"] = bike["held"] + dt if same_way else 0.0
    bike["lean"] = direction * (TAP + (1 - TAP) * min(1.0, bike["held"] / HOLD_TIME))


def jump(bike, dt):
    """Mantener carga; soltar salta."""
    if bike["jumping"] and (on_ground(bike) or bike["charge"] > 0):
        bike["charge"] = min(1.0, bike["charge"] + dt / CHARGE_TIME)
    elif bike["charge"] > 0:
        if on_ground(bike):
            slope = slope_at(ground, bike["frame"].get_position()[0])
            up = JUMP * (0.4 + 0.6 * bike["charge"])
            for body in bike["parts"]:
                vx, vy = body.get_velocity()
                body.set_velocity(vx + up * math.sin(slope), vy - up * math.cos(slope))
        bike["charge"] = 0.0


def update(dt):
    global clock
    clock += dt
    for bike in bikes:
        if bike["time"] is not None:
            bike["throttle"] = -1 if bike["frame"].get_velocity()[0] > 20 else 0
        elif bike is bikes[0]:
            steer_player(bike, dt)
        else:
            steer_rival(bike)
        move(bike, dt)
        if bike["time"] is None and bike["frame"].get_position()[0] >= finish_x():
            bike["time"] = clock
    follow(bikes[0]["frame"], dt)


def steer_player(bike, dt):
    bike["throttle"] = px.keyboard.is_down("up", "w") - px.keyboard.is_down("down", "s")
    lean_keys(bike, px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a"), dt)
    bike["jumping"] = px.keyboard.is_down("space")


def move(bike, dt):
    if bike["fallen"] > 0:
        bike["throttle"], bike["jumping"] = 0, False
        bike["fallen"] = max(0.0, bike["fallen"] - dt)
        if bike["fallen"] == 0:
            mount(bike, bike["frame"].get_position()[0])
    else:
        jump(bike, dt)
        balance(bike, dt)
    rescue(bike, dt)
    drive(bike)
    bike["world"].update(dt)


def rescue(bike, dt):
    """Si se queda encajada o se cuela bajo la pista, vuelve a montarla encima."""
    x, y = bike["frame"].get_position()
    moving = abs(bike["frame"].get_velocity()[0]) > 25 or bike["throttle"] <= 0
    bike["stuck"] = 0.0 if moving else bike["stuck"] + dt
    if bike["stuck"] > 2.5:  # un poco más adelante: en el mismo sitio se volvería a encajar
        mount(bike, x + 60)
    elif y > height_at(ground, x) + 60:
        mount(bike, x)


def steer_rival(bike):
    """Piloto automático: gas, salta los troncos y cae paralelo a la pista."""
    bike["throttle"] = 1
    x, y = bike["frame"].get_position()
    vx, vy = bike["frame"].get_velocity()
    times = [(log - x) / max(1.0, vx) for log in logs if log > x]
    bike["jumping"] = bool(times) and 0.2 < times[0] < 0.2 + CHARGE_TIME
    t = 0.0
    while t < 2 and y + vy * t + 450 * t * t < height_at(ground, x + vx * t) - 35:
        t += 0.05  # cuándo y dónde va a caer
    miss = turned(slope_at(ground, x + vx * t) - bike["frame"].get_angle())
    bike["lean"] = max(-1.0, min(1.0, miss * 1.5 - bike["frame"].get_angular_velocity() * 0.1))


def finish_x():
    return (len(ground) - 1) * GAP - 1000


def ranking():
    """Las motos en orden: primero las que llegaron, por tiempo; después, por distancia."""
    return sorted(bikes, key=lambda bike: (bike["time"] is None, bike["time"] or -bike["frame"].get_position()[0]))


def follow(body, dt):
    """La cámara va detrás, suave."""
    x, y = body.get_position()
    camera[0] += (max(0, x - 330) - camera[0]) * min(1, 8 * dt)
    camera[1] += (y - 330 - camera[1]) * min(1, 5 * dt)


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "r":
        start_race()


def draw():
    px.graphics.clear(0.96, 0.78, 0.52)
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_ground()
    draw_logs()
    for bike in reversed(bikes):
        draw_bike(bike)
    px.graphics.pop()
    place = ranking().index(bikes[0]) + 1
    write(f"{place}.º de {len(bikes)}   {bikes[0]['time'] or clock:.1f} s", 20)
    if bikes[0]["time"] is not None:
        write("¡Meta! R: otra carrera", 60)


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


def draw_logs():
    px.graphics.set_color(0.36, 0.22, 0.13)
    for x in logs:
        px.graphics.ellipse("fill", x, height_at(ground, x) + 12, 34, 17)


def draw_bike(bike):
    x, y = bike["frame"].get_position()
    angle = bike["frame"].get_angle()
    px.graphics.set_color(0.25, 0.25, 0.3)
    px.graphics.set_line_width(5)
    for wheel in bike["wheels"]:
        px.graphics.line(x, y, *wheel.get_position())
        px.graphics.draw(images["wheel"], *wheel.get_position(), angle=wheel.get_angle(), centered=True)
    px.graphics.draw(images["body"], x, y, angle=angle, centered=True, color=bike["color"])
    px.graphics.draw(images["rider"], x, y, angle=angle, centered=True)


px.run("Polvareda · paso 4", WIDTH, HEIGHT)
