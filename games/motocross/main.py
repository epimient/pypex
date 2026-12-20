"""Polvareda: carreras de motos de lado, con troncos, saltos y volteretas.

Juego de ejemplo de los muelles y motores de px.physics (D-075):

    pip install "pypex-engine[physics]"
    python games/motocross/main.py

Arriba o W acelera, izquierda y derecha inclinan la moto, Espacio (mantener y
soltar) salta y Mayúsculas es el turbo.
"""

import math

import moto
from circuitos import TRACKS

import pypex as px

WIDTH, HEIGHT = 960, 540
CAMERA_X, CAMERA_Y = 330, 330  # dónde se ve la moto en la pantalla
RIVALS = [  # nombre, color, velocidad y cada cuántos troncos falla uno (0: nunca)
    ("Lagarta", (0.35, 0.85, 0.45), 0.94, 3), ("Tuno", (0.35, 0.6, 1.0), 0.98, 5), ("Brasa", (1.0, 0.8, 0.25), 1.02, 0),
]
PLAYER = ("Tú", (1.0, 0.35, 0.25))
RESULTS_WAIT = 1.0  # segundos en la meta antes de aceptar teclas: se llega pulsando el salto

state = "title"  # "title", "countdown", "race" o "over"
track = 0
ground = []
logs = []  # la x de cada tronco
bikes = []  # la primera es la del jugador
world = None  # todas las motos comparten mundo y pista
camera = [0.0, 0.0]
clock = 0.0  # tiempo de carrera
count = 0.0  # lo que falta para salir
message, message_time = "", 0.0
records = {}  # nombre del circuito -> mejor tiempo
new_record = False
seen = {"flips": 0, "falls": 0, "cleans": 0, "jumps": 0, "air": False}  # lo último del jugador, para los avisos


def load_records():
    """Mejores tiempos guardados; vacío si no hay o si el archivo está dañado."""
    try:
        saved = px.save.read("records", {})
    except ValueError:
        return {}
    if not isinstance(saved, dict):
        return {}
    return {name: time for name, time in saved.items() if isinstance(time, (int, float)) and time > 0}


def load():
    global images, sounds, engine, small, font, big_font, dust, records
    px.input.bind("gas", "up", "w", "pad:a", "pad:triggerright")
    px.input.bind("freno", "down", "s", "pad:b", "pad:triggerleft")
    px.input.bind("izquierda", "left", "a", "pad:dpleft")
    px.input.bind("derecha", "right", "d", "pad:dpright")
    px.input.bind("palanca_izquierda", "pad:leftx-")
    px.input.bind("palanca_derecha", "pad:leftx+")
    px.input.bind("turbo", "lshift", "rshift", "pad:x")
    px.input.bind("saltar", "space", "pad:rightshoulder")
    records = load_records()
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in ("body", "rider", "wheel", "sun")}
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav")
              for name in ("beep", "go", "jump", "land", "clean", "crash", "flip", "finish")}
    engine = px.audio.new_source("sounds/engine.wav")
    engine.set_looping(True)
    engine.set_pitch(0.7)  # un bucle con tono cambia mientras suena (desde PyPex 0.13)
    small = px.graphics.new_font(size=16)
    font = px.graphics.new_font(size=22)
    big_font = px.graphics.new_font(size=52)
    dust = px.graphics.new_particle_system(colors=[(0.85, 0.7, 0.5, 0.6), (0.7, 0.55, 0.4, 0.6)], speed=(20, 90),
                                           direction=(190, 260), life=(0.3, 0.7), size=(3, 8), gravity=60)
    choose(0)


# --- Carrera --------------------------------------------------------------------


def choose(number):
    """Cambia de circuito en la portada."""
    global track, ground, logs
    track = number % len(TRACKS)
    ground = moto.build_track(TRACKS[track]["pieces"])
    logs = moto.find_logs(TRACKS[track]["pieces"])
    camera[:] = [0.0, ground[0] - CAMERA_Y]


def start_race():
    global state, clock, count, message_time, new_record, bikes, world
    world = moto.new_track(ground)
    bikes = [moto.Bike(ground, *PLAYER, world=world)]
    for name, color, skill, clumsy in RIVALS:
        bikes.append(moto.Bike(ground, name, color, skill + TRACKS[track]["level"], logs, clumsy, world))
    for i, bike in enumerate(bikes):
        bike.place(moto.START_X - 45 * i)  # en fila; el jugador, delante
    state, clock, count, message_time, new_record = "countdown", 0.0, 3.0, 0.0, False
    seen.update(flips=0, falls=0, cleans=0, jumps=0, air=False)
    dust.clear()
    sounds["beep"].play()
    engine.play()


def ranking():
    """Las motos en orden: primero las que llegaron, por tiempo; después, por distancia."""
    return sorted(bikes, key=lambda bike: (bike.time is None, bike.time or -bike.frame.get_position()[0]))


def steer_player(bike, dt):
    gas = px.input.get_value("gas") > 0.2
    brake = px.input.get_value("freno") > 0.2
    bike.throttle = -1.0 if brake else 1.0 if gas else 0.0
    bike.lean_keys(px.input.get_axis("izquierda", "derecha"), dt)
    bike.lean = px.input.get_axis("palanca_izquierda", "palanca_derecha") or bike.lean
    bike.turbo_on = px.input.is_down("turbo")
    bike.jumping = px.input.is_down("saltar")


def update(dt):
    global message_time
    dust.update(dt)
    message_time = max(0.0, message_time - dt)
    if state == "title":
        camera[0] = (camera[0] + 120 * dt) % moto.finish_x(ground)  # paseo por el circuito
        camera[1] += (moto.height_at(ground, camera[0] + CAMERA_X) - CAMERA_Y - 30 - camera[1]) * min(1, 3 * dt)
        return
    if state == "countdown":
        count_down(dt)
    else:
        race(dt)
    for bike in bikes:
        bike.update(dt)
    world.update(dt)
    follow(dt)
    notice()
    hum()


def count_down(dt):
    global count, state
    before, count = math.ceil(count), count - dt
    if count <= 0:
        state = "race"
        say("¡Ya!")
        sounds["go"].play()
    elif math.ceil(count) < before:
        sounds["beep"].play()


def race(dt):
    global clock
    clock += dt
    for bike in bikes:
        if bike.time is not None:
            bike.throttle = -1.0 if bike.frame.get_velocity()[0] > 20 else 0.0
            bike.lean, bike.turbo_on, bike.jumping = 0.0, False, False
        elif bike.frame.get_position()[0] >= moto.finish_x(ground):
            bike.time = clock
            if bike is bikes[0]:
                finish()
        elif bike is bikes[0]:
            steer_player(bike, dt)
        else:
            moto.steer_rival(bike)


def finish():
    global state, new_record
    state = "over"
    sounds["finish"].play()
    name = TRACKS[track]["name"]
    if bikes[0].time < records.get(name, math.inf):
        new_record = True
        records[name] = round(bikes[0].time, 2)
        px.save.write("records", records)


def follow(dt):
    """La cámara va con la moto, un poco adelantada si corre."""
    bike = bikes[0]
    x, y = bike.frame.get_position()
    vx, _ = bike.frame.get_velocity()
    camera[0] += (max(0, x - CAMERA_X + vx * 0.12) - camera[0]) * min(1, 8 * dt)
    camera[1] += (y - CAMERA_Y - camera[1]) * min(1, 5 * dt)


def notice():
    """Polvo, sonidos y avisos del jugador, al cambiar algo."""
    bike = bikes[0]
    for other in bikes:
        x, y = other.wheels[0].get_position()
        if other.on_ground() and other.throttle > 0 and camera[0] - 50 < x < camera[0] + WIDTH:
            dust.emit(1, x - 8, y + moto.WHEEL - 3)
    if bike.flips > seen["flips"]:
        say("¡Voltereta! +turbo")
        sounds["flip"].play()
    elif bike.cleans > seen["cleans"]:
        say("¡Limpio! +turbo")
        sounds["clean"].play()
    if bike.jumps > seen["jumps"]:
        sounds["jump"].play()
    if bike.falls > seen["falls"]:
        say("¡Al suelo!")
        sounds["crash"].play()
        px.gamepad.vibrate(0.8, 0.4)
    in_air = not bike.on_ground()
    if seen["air"] and not in_air and bike.fallen == 0:
        sounds["land"].play()
        px.gamepad.vibrate(0.3, 0.12)
    seen.update(flips=bike.flips, falls=bike.falls, cleans=bike.cleans, jumps=bike.jumps, air=in_air)


def hum():
    """El motor: sube de tono con lo que gira la rueda de atrás."""
    bike = bikes[0]
    turning = abs(bike.wheels[0].get_angular_velocity()) * moto.WHEEL / moto.TOP_SPEED
    engine.set_pitch(min(2.2, 0.7 + 1.2 * turning))
    engine.set_volume(0 if state == "over" else 0.35 if bike.throttle > 0 else 0.2)


def say(text):
    global message, message_time
    message, message_time = text, 1.6


def leave():
    """De la carrera a la portada."""
    global state
    state = "title"
    engine.stop()


# --- Entrada -----------------------------------------------------------------------


def accept():
    if state == "title":
        start_race()
    elif state == "over" and clock > bikes[0].time + RESULTS_WAIT:
        leave()


def keypressed(key):
    if key == "escape":
        px.quit() if state == "title" else leave()
    elif key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())
    elif key in ("space", "return"):
        accept()
    elif key == "r" and state != "title":
        start_race()
    elif state == "title" and key in ("left", "a", "right", "d"):
        choose(track + (1 if key in ("right", "d") else -1))


def gamepadpressed(gamepad, button):
    if button in ("a", "start"):
        accept()
    elif button == "back" and state != "title":
        leave()
    elif button == "y" and state != "title":
        start_race()
    elif state == "title" and button in ("dpleft", "dpright"):
        choose(track + (1 if button == "dpright" else -1))


# --- Dibujo --------------------------------------------------------------------------


def draw():
    colors = TRACKS[track]
    px.graphics.clear(*colors["sky"])
    px.graphics.draw(images["sun"], 700, 120, centered=True, color=colors["sun"])
    draw_hills(0.15, 250, 120, colors["far"], 3)
    draw_hills(0.35, 340, 110, colors["near"], 11)
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_pole(moto.START_X + 60, (0.95, 0.95, 0.95))
    draw_pole(moto.finish_x(ground), (0.1, 0.1, 0.1))
    draw_ground(colors)
    draw_logs()
    if state != "title":
        draw_landing(bikes[0])
        for bike in reversed(bikes):
            draw_bike(bike)
    px.graphics.draw(dust)
    px.graphics.pop()
    if state == "title":
        draw_title()
    else:
        draw_hud()


def draw_hills(speed, base, height, color, seed):
    """Lomas lejanas: se mueven más despacio que el suelo."""
    points = [(0, HEIGHT)]
    for x in range(0, WIDTH + 40, 40):
        points.append((x, base - height * px.math.noise((x + camera[0] * speed) * 0.004, seed)))
    px.graphics.set_color(*color)
    px.graphics.polygon("fill", [*points, (WIDTH, HEIGHT)])


def draw_ground(colors):
    first = max(0, int(camera[0] / moto.GAP) - 1)
    last = min(len(ground), first + WIDTH // moto.GAP + 4)
    points = [(i * moto.GAP, ground[i]) for i in range(first, last)]
    bottom = max(camera[1] + HEIGHT, max(y for _, y in points)) + 10
    px.graphics.set_color(*colors["ground"])
    px.graphics.polygon("fill", [(points[0][0], bottom), *points, (points[-1][0], bottom)])
    px.graphics.set_color(*colors["edge"])
    px.graphics.set_line_width(5)
    for start, end in zip(points, points[1:]):
        px.graphics.line(*start, *end)
    px.graphics.set_line_width(1)


def draw_logs():
    """Troncos cruzados en la pista, sobre el escalón que de verdad choca."""
    for x in logs:
        if camera[0] - 60 < x < camera[0] + WIDTH + 60:
            y = moto.height_at(ground, x)
            px.graphics.set_color(0.36, 0.22, 0.13)
            px.graphics.ellipse("fill", x, y + 12, 34, 17)
            for radius, shade in ((13, 0.86), (9, 0.66), (5, 0.86)):  # el corte, con sus anillos
                px.graphics.set_color(shade, shade * 0.72, shade * 0.46)
                px.graphics.circle("fill", x - 8, y + 11, radius)


def draw_pole(x, color):
    """Banderín de salida o de meta, a cuadros."""
    y = moto.height_at(ground, x)
    px.graphics.set_color(0.3, 0.25, 0.25)
    px.graphics.rectangle("fill", x - 3, y - 150, 6, 152)
    for row in range(4):
        for column in range(6):
            px.graphics.set_color(*(color if (row + column) % 2 else (1, 0.3, 0.25)))
            px.graphics.rectangle("fill", x + 3 + column * 11, y - 150 + row * 11, 11, 11)


def draw_landing(bike):
    """Dónde vas a caer: verde si caerías limpio; si no, amarillo. Cruzada, tu inclinación."""
    if bike.air < 0.1 or bike.fallen > 0:
        return
    x, _ = bike.landing()
    y = moto.height_at(ground, x)
    clean = abs(bike.tilt_at(x)) < moto.CLEAN
    color = (0.4, 1, 0.5) if clean else (1, 0.95, 0.3)
    for angle in (moto.slope_at(ground, x), bike.frame.get_angle()):
        side_x, side_y = 38 * math.cos(angle), 38 * math.sin(angle)
        for width, shade in ((10, (0.05, 0.05, 0.08)), (5, color)):  # borde oscuro: se ve en cualquier circuito
            px.graphics.set_line_width(width)
            px.graphics.set_color(*shade)
            px.graphics.line(x - side_x, y - 8 - side_y, x + side_x, y - 8 + side_y)
    px.graphics.set_line_width(1)


def draw_bike(bike):
    x, y = bike.frame.get_position()
    if not camera[0] - 80 < x < camera[0] + WIDTH + 80:
        return
    px.graphics.set_color(0.25, 0.25, 0.3)
    px.graphics.set_line_width(5)
    angle = bike.frame.get_angle()
    x, y = x - 7 * bike.charge * math.sin(angle), y + 7 * bike.charge * math.cos(angle)  # se agacha al cargar
    for side, wheel in zip((-1, 1), bike.wheels):
        # La horquilla: del chasis al centro de la rueda.
        top_x, top_y = side * 22, -8 if side > 0 else 4
        px.graphics.line(x + top_x * math.cos(angle) - top_y * math.sin(angle),
                         y + top_x * math.sin(angle) + top_y * math.cos(angle), *wheel.get_position())
        px.graphics.draw(images["wheel"], *wheel.get_position(), angle=wheel.get_angle(), centered=True)
    px.graphics.set_line_width(1)
    px.graphics.draw(images["body"], x, y, angle=angle, centered=True, color=bike.color)
    px.graphics.draw(images["rider"], x, y, angle=angle, centered=True)
    if bike.turbo_on and bike.turbo > 0 and bike.throttle > 0:
        px.graphics.set_color(1, 0.7, 0.2)
        flame = 5 + 4 * abs(math.sin(clock * 40))
        px.graphics.circle("fill", x - 36 * math.cos(angle), y - 36 * math.sin(angle), flame)


def label(text, x, y, width, align="left", with_font=None, color=(1, 1, 1)):
    """Texto con sombra, para que se lea sobre cualquier circuito."""
    px.graphics.set_font(with_font or font)
    px.graphics.set_color(0, 0, 0, 0.7)
    px.graphics.printf(text, x + 2, y + 2, width, align)
    px.graphics.set_color(*color)
    px.graphics.printf(text, x, y, width, align)


def seconds(time):
    return f"{int(time // 60)}:{time % 60:05.2f}"


def draw_hud():
    bike = bikes[0]
    label(f"{ranking().index(bike) + 1}.º de {len(bikes)}", 20, 14, 300)
    label(seconds(bike.time or clock), 0, 14, WIDTH, "center")
    speed = max(0.0, bike.frame.get_velocity()[0])
    label(f"{round(speed * 0.18)} km/h", WIDTH - 220, 14, 200, "right")
    draw_bar("Turbo", 48, bike.turbo, (1, 0.65, 0.2))
    draw_bar("Salto", 72, bike.charge, (0.5, 0.9, 1))
    draw_progress()
    if state == "countdown":
        label(str(math.ceil(count)), 0, 180, WIDTH, "center", big_font, (1, 0.9, 0.4))
    elif state == "over":
        draw_results()
    elif message_time > 0:
        label(message, 0, 150, WIDTH, "center", color=(1, 0.95, 0.5))


def draw_bar(name, y, amount, color):
    label(name, 20, y, 100, with_font=small)
    px.graphics.set_color(0, 0, 0, 0.5)
    px.graphics.rectangle("fill", 76, y + 4, 124, 14)
    px.graphics.set_color(*color)
    px.graphics.rectangle("fill", 78, y + 6, 120 * amount, 10)


def draw_progress():
    """Línea con la posición de cada moto en el circuito."""
    px.graphics.set_color(0, 0, 0, 0.5)
    px.graphics.rectangle("fill", 280, 56, 400, 4)
    for bike in reversed(bikes):
        done = min(1.0, max(0.0, bike.frame.get_position()[0] / moto.finish_x(ground)))
        px.graphics.set_color(*bike.color)
        px.graphics.circle("fill", 280 + 400 * done, 58, 7 if bike is bikes[0] else 5)


def draw_panel(y, height):
    px.graphics.set_color(0.05, 0.04, 0.08, 0.72)
    px.graphics.rectangle("fill", 200, y, WIDTH - 400, height)


def draw_results():
    draw_panel(110, 320)
    label("¡Victoria!" if ranking()[0] is bikes[0] else "Meta", 0, 118, WIDTH, "center", big_font, (1, 0.9, 0.4))
    for i, bike in enumerate(ranking()):
        label(f"{i + 1}.  {bike.name}", 280, 200 + i * 32, 240, color=bike.color)
        label(seconds(bike.time) if bike.time else "en pista", 480, 200 + i * 32, 200, "right")
    best = records[TRACKS[track]["name"]]
    label("¡Nuevo mejor tiempo!" if new_record else f"Mejor tiempo: {seconds(best)}", 0, 340, WIDTH, "center")
    label("Espacio o A: seguir   ·   R o Y: otra vez", 0, 388, WIDTH, "center", small)


def draw_title():
    draw_panel(70, 390)
    label("Polvareda", 0, 80, WIDTH, "center", big_font, (1, 0.9, 0.4))
    name = TRACKS[track]["name"]
    label(f"<   {name}   >", 0, 165, WIDTH, "center")
    label(f"Mejor tiempo: {seconds(records[name])}" if name in records else "Sin tiempo todavía", 0, 198, WIDTH,
          "center", small)
    for i, line in enumerate(("Arriba o W: gas   ·   Abajo o S: freno   ·   Espacio: mantén y suelta para saltar",
                              "En el aire, izquierda y derecha: coloca la moto como la marca del suelo",
                              "Mayúsculas: turbo, que se llena al caer limpio y con volteretas",
                              "Con mando: A, B, palanca, RB para saltar y X para el turbo")):
        label(line, 0, 246 + i * 30, WIDTH, "center", small)
    label("Espacio o A para correr", 0, 400, WIDTH, "center")


if __name__ == "__main__":
    px.run("Polvareda", WIDTH, HEIGHT)
