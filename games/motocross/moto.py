"""Circuitos y motos de Polvareda: toda la física, sin dibujar nada.

Todas las motos comparten un mundo y su pista. Sus piezas van en el grupo
``"motos"`` (desde PyPex 0.13): no chocan entre ellas, pero sí con la pista.
"""

import math

import pypex as px

GAP = 20  # un punto del terreno cada 20 píxeles
START_X = 300
WHEEL = 15  # radio de las ruedas
BASE = 34  # de la moto al centro de cada rueda
TOP_SPEED = 640  # píxeles por segundo
POWER = 560  # aceleración del motor, en píxeles por segundo²
SPRING = 9  # oscilaciones por segundo de la suspensión
GRIP = 240  # cuánto ayuda el piloto a mantener la moto paralela al suelo
TURBO = 1.5  # cuánto multiplica el turbo la velocidad máxima
THRUST = 420  # empuje del turbo hacia donde apunta la moto, en píxeles por segundo²
TURBO_TIME = 2.5  # segundos que dura el depósito lleno
FLIP_PRIZE = 0.4  # parte del depósito que da una voltereta
JUMP = 360  # velocidad de un salto cargado del todo, en píxeles por segundo
IMPULSE = 70  # velocidad hacia delante que da ese salto
CHARGE_TIME = 0.4  # segundos para cargarlo
LATE = 0.12  # segundos tras dejar el suelo en que aún se puede saltar
CLEAN = 0.3  # radianes: aterrizar más paralelo que esto es aterrizar limpio
CLEAN_AIR = 0.4  # segundos de vuelo para que cuente
CLEAN_PRIZE = 0.12  # parte del depósito por cada segundo de vuelo a partir de ahí
AIR_SPIN = 11  # radianes por segundo al inclinarse en el aire
TAP = 0.3  # parte de ese giro con un toque de tecla; manteniendo, crece hasta entero
HOLD_TIME = 0.4  # segundos que tarda en crecer
FALL_TIME = 1.5  # segundos en el suelo tras una caída
STUCK_TIME = 2.5  # segundos acelerando sin avanzar antes de volver a la pista


# --- Circuitos ------------------------------------------------------------------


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


def find_logs(pieces):
    """La ``x`` del centro de cada tronco."""
    x, logs = 600, []
    for kind, length, _ in pieces:
        if kind == "log":
            logs.append(x + length * 2 / 3)
        x += round(length / GAP) * GAP
    return logs


def finish_x(ground):
    return (len(ground) - 1) * GAP - 1000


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


def new_track(ground):
    """Un mundo con la pista; cada moto avisa de sus caídas."""
    world = px.physics.new_world(gravity_y=900)
    world.set_callbacks(begin=crash)
    for i in range(len(ground) - 1):
        px.physics.new_edge(world, i * GAP, ground[i], (i + 1) * GAP, ground[i + 1], restitution=0, data="ground")
    return world


def crash(a, b):
    """Si el casco de una moto toca la pista, esa moto se cae."""
    for shape, other in ((a, b), (b, a)):
        if other.data == "ground" and isinstance(shape.data, Bike):
            shape.data.fall()


# --- La moto -----------------------------------------------------------------------


class Bike:
    """Chasis, dos brazos, dos ruedas, dos muelles y un motor."""

    def __init__(self, ground, name, color, skill=1.0, logs=(), clumsy=0, world=None):
        self.ground, self.name, self.color, self.skill = ground, name, color, skill
        self.logs, self.clumsy = logs, clumsy  # un rival torpe falla uno de cada ``clumsy`` troncos
        self.own_world = world is None  # sola, avanza su mundo; en carrera lo avanza main.py
        self.world = new_track(ground) if world is None else world
        self.throttle = self.lean = 0.0  # de -1 (freno, atrás) a 1 (gas, adelante)
        self.turbo_on = False
        self.turbo = 0.3  # depósito, de 0 a 1
        self.jumping = False  # se mantiene pulsado el salto
        self.charge = 0.0  # salto cargado, de 0 a 1
        self.held = 0.0  # segundos inclinando con las teclas
        self.steered = False  # en este vuelo ya se ha inclinado la moto
        self.fallen = 0.0  # segundos que faltan para volver a la pista
        self.spin = 0.0  # lo girado en el salto actual
        self.flips = self.falls = self.cleans = self.jumps = 0
        self.time = None  # tiempo en la meta
        self.parts = []
        self.place(START_X)

    def place(self, x):
        """Monta la moto de nuevo, quieta y derecha sobre la pista."""
        for body in self.parts:
            body.destroy()
        angle = slope_at(self.ground, x)
        y = min(height_at(self.ground, x + side * BASE) for side in (-1, 0, 1)) - WHEEL - 24
        self.frame = px.physics.new_body(self.world, x, y)
        px.physics.new_rectangle(self.frame, 48, 14, friction=0.4, group="motos")
        px.physics.new_polygon(self.frame, [(-14, -7), (8, -7), (6, -30), (-8, -30)], density=0.1,
                               friction=0.4, data=self, group="motos")  # el piloto: data dice de qué moto es
        self.parts = [self.frame]
        self.wheels, self.arms, self.hubs = [], [], []
        for side in (-1, 1):
            self.add_wheel(x, y, side)
        self.mass = sum(body.get_mass() for body in self.parts)
        self.frame.set_angle(angle * 0.5)
        self.spin = self.stuck = self.air = self.charge = 0.0

    def add_wheel(self, x, y, side):
        """Una rueda al final de un brazo con bisagra, y el muelle que la sujeta."""
        wheel_x, wheel_y, pivot_x, pivot_y = x + side * BASE, y + 22, x + side * 5, y + 5
        arm = px.physics.new_body(self.world, (wheel_x + pivot_x) / 2, (wheel_y + pivot_y) / 2)
        arm.set_angle(math.atan2(wheel_y - pivot_y, wheel_x - pivot_x))
        px.physics.new_rectangle(arm, BASE - 4, 4, density=0.7, sensor=True, group="motos")
        wheel = px.physics.new_body(self.world, wheel_x, wheel_y)
        px.physics.new_circle(wheel, WHEEL, density=0.5, friction=1.4, group="motos")
        px.physics.new_revolute_joint(self.frame, arm, pivot_x, pivot_y)
        self.hubs.append(px.physics.new_revolute_joint(arm, wheel, wheel_x, wheel_y))
        top_x, top_y = x + side * (BASE - 8), y - 10
        px.physics.new_spring_joint(self.frame, wheel, top_x, top_y, wheel_x, wheel_y, frequency=SPRING,
                                    damping=0.6, length=math.dist((top_x, top_y), (wheel_x, wheel_y)) + 5)
        self.wheels.append(wheel)
        self.arms.append(arm)
        self.parts += [arm, wheel]

    def fall(self):
        if self.fallen == 0:
            self.fallen = FALL_TIME
            self.falls += 1

    def on_ground(self):
        """Cuántas ruedas tocan (o casi) el suelo."""
        return sum(y + WHEEL > height_at(self.ground, x) - 5 for x, y in (w.get_position() for w in self.wheels))

    def update(self, dt):
        x, y = self.frame.get_position()
        if self.fallen > 0:
            self.throttle = self.lean = 0.0
            self.turbo_on = self.jumping = False
            self.fallen = max(0.0, self.fallen - dt)
            if self.fallen == 0:
                self.place(x)
        elif self.stuck > STUCK_TIME:  # un poco más adelante: en el mismo sitio se volvería a encajar
            self.place(x + 60)
        elif y > height_at(self.ground, x) + 60 or x < 60:  # se coló bajo la pista: encima otra vez
            self.place(max(x, START_X))
        moving = abs(self.frame.get_velocity()[0]) > 25 or self.throttle <= 0
        self.stuck = 0.0 if moving else self.stuck + dt
        self.drive(dt)
        self.jump(dt)
        self.balance(dt)
        if self.own_world:
            self.world.update(dt)

    def drive(self, dt):
        """Motor en las dos ruedas, más en la de atrás; el freno las para."""
        boost = 1.0
        if self.turbo_on and self.turbo > 0 and self.throttle > 0:
            boost = TURBO
            self.turbo = max(0.0, self.turbo - dt / TURBO_TIME)
            angle = self.frame.get_angle()
            self.push(THRUST * dt * math.cos(angle), THRUST * dt * math.sin(angle))
        for hub, share in zip(self.hubs, (0.6, 0.4)):
            if self.throttle > 0:
                power = self.throttle * POWER * boost * self.mass * WHEEL * share
                hub.set_motor(TOP_SPEED * self.skill * boost / WHEEL, power)
            elif self.throttle < 0:
                hub.set_motor(-120 / WHEEL, 700 * self.mass * WHEEL * share)
            else:
                hub.set_motor(0, 40 * self.mass * WHEEL * share)

    def push(self, vx, vy):
        """Suma velocidad a la moto entera."""
        for body in self.parts:
            old_x, old_y = body.get_velocity()
            body.set_velocity(old_x + vx, old_y + vy)

    def jump(self, dt):
        """Mantener carga; soltar salta, hacia arriba y un poco hacia delante."""
        ready = self.air <= LATE and self.fallen == 0
        if self.jumping and (ready or self.charge > 0):
            self.charge = min(1.0, self.charge + dt / CHARGE_TIME)
        elif self.charge > 0:
            if ready:
                slope = slope_at(self.ground, self.frame.get_position()[0])
                room = TOP_SPEED * self.skill - math.hypot(*self.frame.get_velocity())
                up, ahead = JUMP * (0.4 + 0.6 * self.charge), min(IMPULSE * self.charge, max(0.0, room))
                self.push(up * math.sin(slope) + ahead * math.cos(slope),
                          ahead * math.sin(slope) - up * math.cos(slope))
                self.jumps += 1
            self.charge = 0.0

    def land(self):
        """Al tocar suelo tras un vuelo: premia las volteretas y los aterrizajes limpios."""
        if self.fallen > 0:
            return
        turns = round(abs(self.spin) / math.tau) if abs(self.spin) > math.tau * 0.75 else 0
        if turns:
            self.flips += 1
            self.turbo = min(1.0, self.turbo + FLIP_PRIZE * turns)
        tilt = self.tilt_at(self.frame.get_position()[0])
        if self.air > CLEAN_AIR and abs(tilt) < CLEAN:
            self.cleans += 1
            self.turbo = min(1.0, self.turbo + 0.03 + CLEAN_PRIZE * (self.air - CLEAN_AIR))

    def lean_keys(self, direction, dt):
        """Inclinar con teclas (-1, 0 o 1): un toque corrige; mantener, voltea."""
        same_way = direction and direction * self.lean > 0
        self.held = self.held + dt if same_way else 0.0
        grown = TAP + (1 - TAP) * min(1.0, self.held / HOLD_TIME)
        self.lean = direction * (1.0 if self.on_ground() else grown)

    def landing(self):
        """Dónde y cuándo va a caer si nada cambia: ``(x, segundos)``."""
        x, y = self.frame.get_position()
        vx, vy = self.frame.get_velocity()
        t = 0.0
        while t < 2 and y + vy * t + 450 * t * t < height_at(self.ground, x + vx * t) - 35:
            t += 0.05
        return x + vx * t, t

    def tilt_at(self, x):
        """Cuánto le falta girar para estar paralela al suelo de ``x``."""
        return turned(slope_at(self.ground, x) - self.frame.get_angle())

    def balance(self, dt):
        """El piloto: en el suelo busca la pendiente; en el aire manda el jugador."""
        speed = self.frame.get_angular_velocity()
        if self.on_ground():
            if self.air > 0:
                self.land()
            self.spin = self.air = 0.0
            self.steered = False
            if self.fallen > 0:
                return
            want = slope_at(self.ground, self.frame.get_position()[0]) + self.lean * 0.35
            push = turned(want - self.frame.get_angle()) * GRIP - speed * GRIP / 7
            self.frame.set_angular_velocity(speed + max(-60, min(60, push)) * dt)
        else:
            self.spin += speed * dt
            self.air += dt
            if self.fallen > 0:
                return
            self.steered = self.steered or self.lean != 0
            # Al soltar, se queda como la has puesto; si no la tocas, sigue con el giro que llevaba.
            self.turn((self.lean * AIR_SPIN - speed) * (10 if self.steered else 1) * dt)

    def turn(self, spin):
        """Suma giro a la moto entera, alrededor de su centro de masas.

        Girar solo el chasis no basta: las ruedas pesan y lo frenan.
        """
        places = [(body, *body.get_position(), body.get_mass()) for body in self.parts]
        center_x = sum(x * mass for _, x, _, mass in places) / self.mass
        center_y = sum(y * mass for _, _, y, mass in places) / self.mass
        for body, x, y, _ in places:
            vx, vy = body.get_velocity()
            body.set_velocity(vx - spin * (y - center_y), vy + spin * (x - center_x))
            if body not in self.wheels:
                body.set_angular_velocity(body.get_angular_velocity() + spin)


def steer_rival(bike):
    """Piloto automático: gas, turbo, salta los troncos y cae paralelo a la pista."""
    bike.throttle = 1.0
    bike.turbo_on = bike.turbo > (0.02 if bike.turbo_on else 0.35)  # espera a tener para un buen tirón
    x, speed = bike.frame.get_position()[0], max(1.0, bike.frame.get_velocity()[0])
    ahead = [(i, (log - x) / speed) for i, log in enumerate(bike.logs, start=1) if log > x]
    number, time_left = ahead[0] if ahead else (0, math.inf)
    missed = bike.clumsy and number % bike.clumsy == 0
    bike.jumping = not missed and 0.2 < time_left < 0.2 + CHARGE_TIME
    if bike.on_ground():
        bike.lean = 0.0
        return
    bike.lean = max(-1.0, min(1.0, bike.tilt_at(bike.landing()[0]) * 1.5 - bike.frame.get_angular_velocity() * 0.1))
