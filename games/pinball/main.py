"""Luciérnaga: un pinball en un jardín de noche.

Juego de ejemplo de px.physics (D-072). Necesita el extra de física:

    pip install "pypex-engine[physics]"
    python games/pinball/main.py

Flechas o A/D mueven las hojas; Espacio, mantenido, lanza la luciérnaga.
"""

import math
import random

import pypex as px

WIDTH, HEIGHT = 760, 720
TABLE = 540  # ancho de la mesa; a la derecha va el marcador
RADIUS = 11  # de la luciérnaga
START = (499, 668)  # donde espera, en el carril de lanzamiento
LANE = 478  # a la derecha de esta x está el carril
MAX_SPEED = 1150  # más rápido podría atravesar una pared (ver docs/fisica.md)
MAX_LAUNCH = 1120
CHARGE_TIME = 1.0  # segundos para cargar el lanzamiento entero
BALLS = 3
RESCUE = 8  # segundos tras lanzar en los que una caída no cuenta, una vez por luciérnaga
MAX_MULTIPLIER = 5
MAX_FLYING = 3  # luciérnagas a la vez

LEAF = 70  # largo de una hoja (pala)
LEAF_SPEED = 21  # radianes por segundo
LEAVES = {  # lado: (x, y del eje, giro en reposo, giro arriba)
    "left": (163, 628, 0.45, -0.5),
    "right": (335, 628, -0.45, 0.5),
}
MUSHROOMS = [(180, 235), (318, 235), (249, 335)]
MUSHROOM_RADIUS = 27
FLOWERS = [(34, 330), (34, 380), (34, 430), (464, 330), (464, 380), (464, 430)]
MILL = (95, 235)
BRAMBLES = [  # zarzas: (puntos, hacia dónde empujan)
    ([(95, 460), (95, 540), (140, 572)], (0.928, -0.373)),
    ([(403, 460), (403, 540), (358, 572)], (-0.928, -0.373)),
]
ARCH = [(270 + 250 * math.cos(math.radians(a)), 270 + 250 * math.sin(math.radians(a))) for a in range(180, 361, 6)]
WALLS = [  # cada pared es una línea quebrada
    [(20, 730), *ARCH, (520, 730)],
    [(478, 200), (478, 730)],
    [(60, 500), (60, 560), (168, 619)],  # las guías acaban a ras de las hojas: sin escalón
    [(438, 500), (438, 560), (330, 619)],
]

CONTROLS = [  # acción, teclado y ratón, y mando
    ("", "Teclado y ratón", "Mando"),
    ("Hoja izquierda", "Izquierda, A o clic izq.", "LB, X o cruceta"),
    ("Hoja derecha", "Derecha, D o clic der.", "RB, B o cruceta"),
    ("Lanzar", "Mantén y suelta Espacio", "Mantén y suelta A"),
    ("Sacudir", "Arriba o W", "Y"),
    ("Pausa", "Esc", "Start"),
]

state = "title"  # "title", "play", "pause" u "over"
flies = []  # luciérnagas en la mesa: {"body", "trail", "still"}
bloomed = [False] * len(FLOWERS)
glow = {}  # (clase, número) -> segundos que le quedan encendida
score = 0
multiplier = 1
balls = BALLS
charge = 0.0
rescue = 0.0
rescued = False  # ya se gastó el rescate de esta luciérnaga
shake_wait = 0.0
message, message_time = "", 0.0
record = 0
new_record = False


def load_record():
    """El récord guardado; 0 si no hay o si el archivo está dañado."""
    try:
        saved = px.save.read("record", 0)
    except ValueError:  # archivo dañado: mejor empezar de cero que no poder jugar
        return 0
    return saved if isinstance(saved, int) and saved >= 0 else 0


def load():
    global images, sounds, small, font, big_font, sparks, record
    px.input.bind("hoja_izquierda", "left", "a", "mouse:1", "pad:leftshoulder", "pad:dpleft", "pad:x")
    px.input.bind("hoja_derecha", "right", "d", "mouse:2", "pad:rightshoulder", "pad:dpright", "pad:b")
    px.input.bind("lanzar", "space", "down", "pad:a", "mouse:1")
    record = load_record()
    images = {name: px.graphics.new_sprite(f"assets/{name}.png")
              for name in ("garden", "mushroom", "flower", "bud", "leaf", "firefly", "light")}
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav")
              for name in ("leaf", "launch", "mushroom", "flower", "bramble", "garden", "lost")}
    small = px.graphics.new_font(size=16)
    font = px.graphics.new_font(size=20)
    big_font = px.graphics.new_font(size=38)
    sparks = px.graphics.new_particle_system(
        colors=[(1, 0.95, 0.5), (0.7, 1, 0.5)], speed=(40, 170), life=(0.2, 0.6), size=(2, 4), gravity=250)
    build()


# --- La mesa ---------------------------------------------------------------


def build():
    """Mundo nuevo con todo lo que no cambia durante la partida."""
    global world, leaves, mill
    world = px.physics.new_world(gravity_y=700)
    world.set_callbacks(begin=touch)
    for wall in WALLS:
        for (x1, y1), (x2, y2) in zip(wall, wall[1:]):
            px.physics.new_edge(world, x1, y1, x2, y2, friction=0.3, restitution=0.8)
    px.physics.new_edge(world, LANE, START[1] + RADIUS, 520, START[1] + RADIUS, restitution=0)
    for i, (x, y) in enumerate(MUSHROOMS):
        fixed(x, y, MUSHROOM_RADIUS, ("mushroom", i))
    for i, (x, y) in enumerate(FLOWERS):
        fixed(x, y, 13, ("flower", i))
    for i, (points, _) in enumerate(BRAMBLES):
        px.physics.new_polygon(px.physics.new_body(world, 0, 0, "static"), points, data=("bramble", i))
    leaves = {side: new_leaf(side) for side in LEAVES}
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
    flies.append({"body": body, "trail": [], "still": 0.0})
    return body


def in_lane(fly):
    """Está posada en el carril, lista para lanzar."""
    x, y = fly["body"].get_position()
    return x > LANE and y > START[1] - 12


# --- Choques y puntos --------------------------------------------------------


def touch(a, b):
    for shape, other in ((a, b), (b, a)):
        if other.data == "fly" and isinstance(shape.data, tuple):
            hit(shape.data, other.get_body())


def hit(what, body):
    kind, number = what
    x, y = body.get_position()
    glow[what] = 0.25
    sparks.emit(12, x, y)
    if kind == "mushroom":
        cx, cy = MUSHROOMS[number]
        distance = math.hypot(x - cx, y - cy) or 1
        body.set_velocity((x - cx) / distance * 560, (y - cy) / distance * 560)
        add(50)
        play("mushroom", x)
    elif kind == "bramble":
        points, (nx, ny) = BRAMBLES[number]
        if (x - points[0][0]) * nx + (y - points[0][1]) * ny > 0:  # solo el lado que mira a la mesa
            vx, vy = body.get_velocity()
            body.set_velocity(vx + nx * 420, vy + ny * 420)
            add(10)
            play("bramble", x)
    elif kind == "flower" and not bloomed[number]:
        bloomed[number] = True
        add(100)
        play("flower", x)
        if all(bloomed):
            garden_complete()


def garden_complete():
    """Todas las flores abiertas: premio, más multiplicador y otra luciérnaga."""
    global multiplier
    add(1000)
    multiplier = min(MAX_MULTIPLIER, multiplier + 1)
    bloomed[:] = [False] * len(FLOWERS)
    play("garden", TABLE / 2)
    if len(flies) < MAX_FLYING:
        new_fly(249, 150).set_velocity(random.choice((-120, 120)), 0)
    say(f"¡Jardín en flor! Puntos ×{multiplier}")


def add(points):
    global score
    score += points * multiplier


def say(text):
    global message, message_time
    message, message_time = text, 2.5


def play(name, x):
    """Suena a la izquierda o a la derecha, según dónde ocurre."""
    sounds[name].set_pan(max(-0.8, min(0.8, (x / TABLE - 0.5) * 1.6)))
    sounds[name].play()


# --- La partida ----------------------------------------------------------------


def new_game():
    global state, score, multiplier, balls, new_record, message_time, rescue, rescued, charge
    for fly in flies:
        fly["body"].destroy()
    flies.clear()
    glow.clear()
    sparks.clear()
    bloomed[:] = [False] * len(FLOWERS)
    state, score, multiplier, balls, new_record = "play", 0, 1, BALLS, False
    message_time = rescue = charge = 0.0
    rescued = False
    new_fly(*START)


def charging():
    return px.input.is_down("lanzar")


def update(dt):
    sparks.update(dt)
    for key in list(glow):
        glow[key] -= dt
        if glow[key] <= 0:
            del glow[key]
    if state != "play":
        return
    step_timers(dt)
    move_leaves(dt)
    launch_waiting(dt)
    world.update(dt)
    mill.set_angular_velocity(mill.get_angular_velocity() * max(0.0, 1 - 0.8 * dt))  # se va frenando
    for fly in list(flies):
        follow(fly, dt)
    if not flies:
        lose_ball()


def step_timers(dt):
    global rescue, shake_wait, message_time
    rescue = max(0.0, rescue - dt)
    shake_wait = max(0.0, shake_wait - dt)
    message_time = max(0.0, message_time - dt)


def move_leaves(dt):
    """Cada hoja gira hacia su sitio, sin pasarse, a LEAF_SPEED como mucho."""
    for side, body in leaves.items():
        _, _, rest, up = LEAVES[side]
        left = (up if px.input.is_down("hoja_" + ("izquierda" if side == "left" else "derecha")) else rest) - body.get_angle()
        speed = max(-LEAF_SPEED, min(LEAF_SPEED, left / dt)) if dt > 0 and abs(left) > 0.005 else 0
        body.set_angular_velocity(speed)


def launch_waiting(dt):
    """Mantener carga; soltar lanza."""
    global charge, rescue
    waiting = [fly for fly in flies if in_lane(fly)]
    if waiting and charging():
        charge = min(1.0, charge + dt / CHARGE_TIME)
    elif waiting and charge > 0:
        for fly in waiting:
            fly["body"].set_velocity(0, -MAX_LAUNCH * (0.45 + 0.55 * charge))
        play("launch", LANE)
        charge, rescue = 0.0, 0.0 if rescued else RESCUE
    else:
        charge = 0.0


def follow(fly, dt):
    """Estela, velocidad máxima, atascos y caídas de una luciérnaga."""
    body = fly["body"]
    x, y = body.get_position()
    vx, vy = body.get_velocity()
    speed = math.hypot(vx, vy)
    if speed > MAX_SPEED:
        body.set_velocity(vx * MAX_SPEED / speed, vy * MAX_SPEED / speed)
    fly["trail"] = [*fly["trail"][-9:], (x, y)]
    held = px.input.is_down("hoja_izquierda") or px.input.is_down("hoja_derecha")
    fly["still"] = fly["still"] + dt if speed < 12 and not in_lane(fly) and not held else 0.0
    if fly["still"] > 2:  # posada en un sitio raro: un soplo de viento
        fly["still"] = 0.0
        body.set_velocity(random.uniform(-150, 150), -220)
    if y > HEIGHT + 20:
        flies.remove(fly)
        body.destroy()
    elif not (0 < x < TABLE and y > 0):  # no debería pasar: vuelve al carril
        body.set_position(*START)
        body.set_velocity(0, 0)


def lose_ball():
    global balls, multiplier, state, record, new_record, rescue, rescued
    if rescue > 0:
        rescue, rescued = 0.0, True
        say("¡Rescatada!")
        new_fly(*START)
        return
    play("lost", TABLE / 2)
    balls -= 1
    multiplier, rescued = 1, False
    if balls > 0:
        say(f"Te quedan {balls}" if balls > 1 else "¡La última!")
        new_fly(*START)
        return
    state = "over"
    if score > record:
        record, new_record = score, True
        px.save.write("record", record)


def shake():
    """Sacude el jardín: un empujón pequeño, una vez por segundo."""
    global shake_wait
    if state == "play" and shake_wait == 0:
        shake_wait = 1.0
        for fly in flies:
            if not in_lane(fly):
                vx, vy = fly["body"].get_velocity()
                fly["body"].set_velocity(vx + random.choice((-90, 90)), vy - 110)


# --- Entrada -------------------------------------------------------------------


def flap(side):
    if state == "play":
        play("leaf", LEAVES[side][0])


def accept():
    """Empezar, o seguir si estaba en pausa."""
    global state
    if state == "pause":
        state = "play"
    else:
        new_game()


def keypressed(key):
    global state
    if key == "escape":
        if state == "title":
            px.quit()
        else:
            state = {"play": "pause", "pause": "play", "over": "title"}[state]
    elif key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())
    elif state != "play":
        if key in ("space", "return"):
            accept()
        elif state == "pause" and key == "r":
            new_game()
        elif state == "pause" and key == "q":
            state = "title"
    elif key in ("up", "w"):
        shake()


def mousepressed(x, y, button):
    if state != "play":
        accept()


def gamepadpressed(gamepad, button):
    if state != "play":
        if button in ("a", "start"):
            accept()
        elif state == "pause" and button in ("y", "back"):
            keypressed("r" if button == "y" else "q")
    elif button == "start":
        keypressed("escape")
    elif button in ("y", "dpup"):
        shake()


def actionpressed(action):
    if action in ("hoja_izquierda", "hoja_derecha"):
        flap("left" if action == "hoja_izquierda" else "right")


# --- Dibujo ----------------------------------------------------------------------


def centered(image, x, y, **options):
    px.graphics.draw(image, x, y, origin_x=image.width / 2, origin_y=image.height / 2, **options)


def draw():
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images["garden"], 0, 0)
    draw_lights()
    draw_table()
    for fly in flies:
        centered(images["firefly"], *fly["body"].get_position(), angle=fly["body"].get_angle())
    px.graphics.draw(sparks)
    draw_panel()
    if state == "title":
        draw_message("Luciérnaga", 90)
        draw_line("Abre todas las flores del jardín", 160)
        draw_controls(230)
        draw_line("Espacio, clic o A: empezar", 460, (1, 0.95, 0.55))
        draw_line("Esc: salir", 500)
    elif state == "pause":
        draw_message("Pausa", 90)
        draw_controls(180)
        draw_line("Espacio, clic o A: seguir", 410, (1, 0.95, 0.55))
        draw_line("R o Y: empezar de nuevo   ·   Q o Back: volver al inicio", 450)
    elif state == "over":
        draw_message("Fin de la noche", 190)
        draw_line(f"Puntos: {number(score)}", 270)
        draw_line("¡Nuevo récord!" if new_record else f"Récord: {number(record)}", 302)
        draw_line("Espacio, clic o A: jugar otra vez", 366, (1, 0.95, 0.55))
        draw_line("Esc: volver al inicio", 402)
    else:
        if message_time > 0:
            draw_line(message, 430, (1, 1, 0.75), min(1, message_time * 2))
        if all(in_lane(fly) for fly in flies):  # con otra en juego, nada tapa las hojas
            draw_launch()


def number(value):
    """1234567 → «1.234.567»: las cifras largas se leen de un vistazo."""
    return f"{value:,}".replace(",", ".")


def draw_line(text, y, color=(1, 1, 1), alpha=1.0):
    px.graphics.set_font(font)
    px.graphics.set_color(*color, alpha)
    px.graphics.printf(text, 0, y, TABLE, "center")


def draw_launch():
    """Con una luciérnaga en el carril: cómo se lanza y cuánta fuerza lleva."""
    px.graphics.set_color(0.02, 0.04, 0.06, 0.8)
    px.graphics.rectangle("fill", 100, 668, 340, 48)
    draw_line("Mantén y suelta Espacio, clic o A", 672)
    px.graphics.set_color(0.25, 0.32, 0.3)
    px.graphics.rectangle("fill", 170, 702, 200, 8)
    px.graphics.set_color(1, 0.95, 0.55)
    px.graphics.rectangle("fill", 170, 702, 200 * charge, 8)


def draw_controls(y):
    """Qué hace cada tecla y cada botón: se ve en la portada y en la pausa."""
    px.graphics.set_font(small)
    for i, row in enumerate(CONTROLS):
        for text, x in zip(row, (40, 175, 375)):
            px.graphics.set_color(*((1, 0.95, 0.55) if i == 0 else (1, 1, 1)))
            px.graphics.print(text, x, y + i * 30)


def light(x, y, size, color):
    """Un halo de luz de ``size`` píxeles; la imagen es blanca y ``color`` la tiñe."""
    centered(images["light"], x, y, scale_x=size / images["light"].width, color=color)


def draw_lights():
    px.graphics.set_blend_mode("add")
    for fly in flies:
        for i, (x, y) in enumerate(fly["trail"]):
            px.graphics.set_color(0.10, 0.10, 0.02)
            px.graphics.circle("fill", x, y, 2 + i)
        light(*fly["body"].get_position(), 240, (0.6, 0.6, 0.25))
    for i, (x, y) in enumerate(MUSHROOMS):
        lit = glow.get(("mushroom", i), 0)  # de 0,25 a 0 tras un golpe
        light(x, y, 130 + 300 * lit, (0.6 + 1.6 * lit, 0.2 + lit, 0.16 + lit))
    for i, (x, y) in enumerate(FLOWERS):
        if bloomed[i]:
            light(x, y, 90, (0.5, 0.3, 0.6))
    px.graphics.set_blend_mode("alpha")


def draw_table():
    px.graphics.set_line_width(6)
    px.graphics.set_color(0.36, 0.25, 0.17)
    for wall in WALLS:
        for start, end in zip(wall, wall[1:]):
            px.graphics.line(*start, *end)
            px.graphics.circle("fill", *end, 3)
    for i, (points, _) in enumerate(BRAMBLES):
        lit = glow.get(("bramble", i), 0) * 2
        px.graphics.set_color(0.25 + lit, 0.42 + lit, 0.24)
        px.graphics.polygon("fill", points)
        px.graphics.set_color(0.5 + lit, 0.7, 0.35)
        px.graphics.set_line_width(3)
        px.graphics.polygon("line", points)
    px.graphics.set_color(1, 1, 1)
    for i, (x, y) in enumerate(MUSHROOMS):
        centered(images["mushroom"], x, y, scale_x=1 + 0.6 * glow.get(("mushroom", i), 0))
    for i, (x, y) in enumerate(FLOWERS):
        centered(images["flower" if bloomed[i] else "bud"], x, y)
    draw_mill()
    for side, (x, y, _, _) in LEAVES.items():
        px.graphics.draw(images["leaf"], x, y, angle=leaves[side].get_angle(), origin_x=12,
                         origin_y=images["leaf"].height / 2, scale_x=1 if side == "left" else -1, scale_y=1)
    # El resorte del carril se encoge al cargar.
    top = START[1] + RADIUS + charge * 22
    px.graphics.set_color(0.75, 0.85, 0.45)
    px.graphics.rectangle("fill", LANE + 5, top, 520 - LANE - 10, 6)
    px.graphics.rectangle("fill", (LANE + 520) / 2 - 3, top, 6, HEIGHT - top)


def draw_mill():
    px.graphics.push()
    px.graphics.translate(*MILL)
    px.graphics.rotate(mill.get_angle())
    px.graphics.set_color(0.85, 0.8, 0.95)
    px.graphics.rectangle("fill", -30, -3.5, 60, 7)
    px.graphics.rectangle("fill", -3.5, -30, 7, 60)
    px.graphics.pop()
    px.graphics.set_color(0.55, 0.45, 0.75)
    px.graphics.circle("fill", *MILL, 6)


def draw_panel():
    x, width = TABLE, WIDTH - TABLE
    px.graphics.set_color(0.05, 0.07, 0.10)
    px.graphics.rectangle("fill", x, 0, width, HEIGHT)
    for y, label, value in ((40, "Puntos", number(score)), (130, "Récord", number(max(score, record))),
                            (220, "Multiplicador", f"×{multiplier}")):
        px.graphics.set_color(0.7, 0.85, 0.7)
        px.graphics.set_font(small)
        px.graphics.printf(label, x, y, width, "center")
        px.graphics.set_color(1, 0.97, 0.75)
        px.graphics.set_font(big_font if label != "Récord" and big_font.measure(value)[0] < width else font)
        px.graphics.printf(value, x, y + 22, width, "center")
    px.graphics.set_font(small)
    px.graphics.set_color(0.7, 0.85, 0.7)
    px.graphics.printf("Luciérnagas", x, 310, width, "center")
    px.graphics.printf(f"Flores {sum(bloomed)}/{len(FLOWERS)}", x, 400, width, "center")
    px.graphics.printf("Arriba, W o Y: sacudir\nEsc o Start: pausa\nF11: pantalla completa", x, 620, width, "center")
    px.graphics.set_color(1, 1, 1)
    for i in range(balls if state in ("play", "pause") else 0):
        centered(images["firefly"], x + width / 2 + (i - (balls - 1) / 2) * 34, 350)
    for i in range(len(FLOWERS)):
        centered(images["flower" if bloomed[i] else "bud"], x + width / 2 + (i - 2.5) * 32, 445)
    if state == "play" and rescue > 0:
        px.graphics.set_color(0.7, 1, 0.5)
        px.graphics.printf(f"Rescate: {math.ceil(rescue)} s", x, 500, width, "center")


def draw_message(title, y):
    """Oscurece la mesa y pone un título grande."""
    px.graphics.set_color(0.02, 0.04, 0.06, 0.88)
    px.graphics.rectangle("fill", 0, 0, TABLE, HEIGHT)
    px.graphics.set_color(1, 0.95, 0.55)
    px.graphics.set_font(big_font)
    px.graphics.printf(title, 0, y, TABLE, "center")


if __name__ == "__main__":
    px.run("Luciérnaga", WIDTH, HEIGHT)
