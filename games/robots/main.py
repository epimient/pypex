"""Noche de titanes: robots de chatarra que luchan en plataformas.

Para una persona contra la máquina o dos en el mismo PC.

Cada golpe sube el porcentaje del rival: cuanto más alto, más lejos sale
volando. Quien sale de la pantalla pierde una vida; gana el último robot que
conserve alguna. Juego de ejemplo de PyPex (desde 0.9).

Ejecuta desde la raíz del repositorio::

    python games/robots/main.py
"""

import math
import random

import pypex as px

WIDTH, HEIGHT = 640, 360
GRAVITY = 1500     # px/s² hacia abajo
RUN = 190          # px/s corriendo
AIR_CONTROL = 1200  # px/s² para cambiar de dirección en el aire
JUMP = 470         # px/s del salto; el segundo salto, en el aire, es algo menor
MAX_FALL = 650
STOCKS = 3         # vidas de cada robot
RESPAWN = 1.5      # segundos sin recibir golpes al volver
DROP = 0.25        # segundos que se atraviesan las plataformas finas al bajar
KNOCK_DRAG = 2.5   # cuánto frena en el aire un robot lanzado por un golpe

FLOOR = px.Rect(130, 270, 380, 26)   # plataforma principal, maciza
LEDGES = [px.Rect(180, 205, 90, 6), px.Rect(370, 205, 90, 6), px.Rect(275, 145, 90, 6)]
BLAST = px.Rect(-70, -150, WIDTH + 140, HEIGHT + 210)  # quien sale de aquí pierde una vida

# Cada golpe: tiempos (preparación, golpe activo, recuperación), daño y
# retroceso. El retroceso es base + growth × porcentaje, en px/s. Con estos
# valores el golpe fuerte saca de la pantalla desde un 130 % en el centro
# (75 % junto al borde), aunque el rival intente volver con el doble salto;
# el normal casi nunca saca a nadie: sirve para subir el porcentaje.
ATTACKS = {
    "light": {"startup": 0.05, "active": 0.10, "recovery": 0.12, "damage": 4,
              "base": 100, "growth": 3.0, "width": 16, "height": 12, "angle": 35, "stop": 0.05},
    "strong": {"startup": 0.22, "active": 0.10, "recovery": 0.30, "damage": 12,
               "base": 180, "growth": 6.0, "width": 20, "height": 20, "angle": 40, "stop": 0.12},
}
PLAYERS = [
    {"name": "Naranja", "image": "robot_orange.png", "color": (1, 0.55, 0.2), "start": 230,
     "keys": {"left": "a", "right": "d", "jump": "w", "down": "s", "light": "g", "strong": "h"}},
    {"name": "Azul", "image": "robot_blue.png", "color": (0.3, 0.65, 1), "start": 410,
     "keys": {"left": "left", "right": "right", "jump": "up", "down": "down", "light": "k", "strong": "l"}},
]
PAD = {"a": "jump", "y": "jump", "x": "light", "b": "strong"}  # botón del mando → acción

# Pantallas: "title" (portada), "menu", "controls", "fight", "pause" y "over".
state = "title"
players = 1       # 1: contra la máquina; 2: dos personas
choice = 0        # opción marcada en el menú que se ve
MENUS = {
    "menu": ["1 JUGADOR", "2 JUGADORES", "DIFICULTAD", "CONTROLES", "SALIR"],
    "pause": ["SEGUIR", "REVANCHA", "MENÚ PRINCIPAL"],
    "over": ["REVANCHA", "MENÚ PRINCIPAL"],
}
# La máquina espera tras cada golpe (segundos) y a veces elige el fuerte.
LEVELS = {
    "Fácil": {"wait": (0.55, 0.9), "heavy": 0.05},
    "Normal": {"wait": (0.25, 0.5), "heavy": 0.15},
    "Difícil": {"wait": (0.08, 0.2), "heavy": 0.3},
}
difficulty = "Normal"
sticks = {}       # última posición vertical de cada palanca, para moverse por el menú
robots = []
winner = None
freeze = 0.0      # parón breve al golpear, para que el golpe se note
shake = 0.0


def load():
    global images, quads, sounds, sparks, title_font, big_font, font
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    images = [px.graphics.new_sprite(f"assets/{p['image']}") for p in PLAYERS]
    quads = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(3)]
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav") for name in ("jump", "punch", "smash", "ko", "win")}
    sparks = px.graphics.new_particle_system(
        colors=[(1, 0.95, 0.5), (1, 0.6, 0.15), (1, 1, 1)], speed=(60, 260), life=(0.15, 0.45), size=(2, 3))
    title_font = px.graphics.new_font(size=44)
    big_font = px.graphics.new_font(size=32)
    font = px.graphics.new_font(size=14)
    px.graphics.set_background_color(0.08, 0.07, 0.11)


def new_game():
    global state, robots, winner, freeze, shake
    robots = []
    for number in range(len(PLAYERS)):
        robot = {"number": number, "stocks": STOCKS, "facing": 1 if number == 0 else -1,
                 "cpu": {"move": 0, "down": False, "wait": 0.5} if number >= players else None}
        spawn(robot)
        robots.append(robot)
    state, winner, freeze, shake = "fight", None, 0.0, 0.0


def spawn(robot):
    """Coloca el robot sobre la plataforma principal, con el porcentaje a cero."""
    robot.update(rect=px.Rect(PLAYERS[robot["number"]]["start"], 40, 18, 28), vx=0.0, vy=0.0,
                 on_ground=False, jumps=1, percent=0, attack=None, hitstun=0.0, drop=0.0, respawn=RESPAWN)


# --- Entrada ---------------------------------------------------------------


def key_sets(number):
    """Teclas del jugador; contra la máquina, el único jugador usa las de los dos."""
    return [p["keys"] for p in PLAYERS] if players == 1 else [PLAYERS[number]["keys"]]


def axis(number):
    """-1, 0 o 1: dirección que pide el jugador con el teclado o su mando."""
    pad = number + 1
    stick = px.gamepad.get_axis("leftx", pad) if px.gamepad.get_count() >= pad else 0.0
    right = any(px.keyboard.is_down(k["right"]) for k in key_sets(number)) or stick > 0.5 or pad_down("dpright", pad)
    left = any(px.keyboard.is_down(k["left"]) for k in key_sets(number)) or stick < -0.5 or pad_down("dpleft", pad)
    return right - left


def holding_down(number):
    pad = number + 1
    stick = px.gamepad.get_axis("lefty", pad) if px.gamepad.get_count() >= pad else 0.0
    return any(px.keyboard.is_down(k["down"]) for k in key_sets(number)) or stick > 0.6 or pad_down("dpdown", pad)


def pad_down(button, pad):
    return px.gamepad.get_count() >= pad and px.gamepad.is_down(button, pad)


def action(number, what):
    robot = robots[number]
    if robot["stocks"] == 0 or robot["hitstun"] > 0:
        return
    if what == "jump":
        jump(robot)
    elif robot["attack"] is None:
        robot["attack"] = {"kind": what, "time": 0.0, "hit": set()}


def jump(robot):
    if robot["attack"] is not None:
        return
    if robot["on_ground"]:
        robot["vy"] = -JUMP
    elif robot["jumps"] > 0:
        robot["jumps"] -= 1
        robot["vy"] = -JUMP * 0.9
    else:
        return
    robot["on_ground"] = False
    sounds["jump"].play()


def go(screen):
    global state, choice
    state, choice = screen, 0


def move_choice(step):
    global choice
    choice = (choice + step) % len(MENUS[state])


def change_difficulty(step):
    global difficulty
    names = list(LEVELS)
    difficulty = names[(names.index(difficulty) + step) % len(names)]


def confirm():
    """Enter, Espacio, A o Start: aceptar en la pantalla que se ve."""
    global players, state
    if state in ("title", "controls"):
        go("menu")
        return
    option = MENUS[state][choice]
    if option in ("1 JUGADOR", "2 JUGADORES"):
        players = 1 if option == "1 JUGADOR" else 2
        new_game()
    elif option == "DIFICULTAD":
        change_difficulty(1)
    elif option == "CONTROLES":
        go("controls")
    elif option == "SALIR":
        px.quit()
    elif option == "SEGUIR":
        state = "fight"
    elif option == "REVANCHA":
        new_game()
    elif option == "MENÚ PRINCIPAL":
        go("menu")


def back():
    """Escape, B o Back: un paso atrás; en la pelea, pausa."""
    global state
    if state == "fight":
        go("pause")
    elif state == "pause":
        state = "fight"
    elif state == "menu":
        go("title")
    elif state in ("controls", "over"):
        go("menu")
    else:
        px.quit()


def navigate(direction):
    """Flechas, WASD, cruceta o palanca en un menú."""
    if state not in MENUS:
        return
    if direction in ("up", "down"):
        move_choice(-1 if direction == "up" else 1)
    elif MENUS[state][choice] == "DIFICULTAD":
        change_difficulty(-1 if direction == "left" else 1)


NAVIGATION = {"up": "up", "w": "up", "down": "down", "s": "down",
              "left": "left", "a": "left", "right": "right", "d": "right"}


def keypressed(key):
    if key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())
    elif key == "escape":
        back()
    elif state == "fight":
        for number in range(players):
            for keys in key_sets(number):
                for what in ("jump", "light", "strong"):
                    if key == keys[what]:
                        action(number, what)
    elif key in ("return", "space"):
        confirm()
    elif key in NAVIGATION:
        navigate(NAVIGATION[key])


def gamepadpressed(gamepad, button):
    if state == "fight":
        if button == "start":
            back()
        elif gamepad <= players and button in PAD:
            action(gamepad - 1, PAD[button])
    elif button in ("a", "start"):
        confirm()
    elif button in ("b", "back"):
        back()
    elif button.startswith("dp"):
        navigate(button[2:])


def stick_menu():
    """La palanca también mueve por el menú: una opción cada vez que se inclina."""
    for pad in range(1, px.gamepad.get_count() + 1):
        value = px.gamepad.get_axis("lefty", pad)
        before = sticks.get(pad, 0.0)
        if abs(value) > 0.6 >= abs(before):
            navigate("down" if value > 0 else "up")
        sticks[pad] = value


# --- La máquina --------------------------------------------------------------


def think(robot, dt):
    """Decide qué haría un jugador: moverse, saltar o golpear.

    Lo que decide lo guarda en ``robot["cpu"]`` y ``move`` lo usa como si
    viniera del teclado. Tras cada golpe o salto espera un poco (``wait``),
    para que se le pueda ganar.
    """
    brain = robot["cpu"]
    brain["wait"] = max(0.0, brain["wait"] - dt)
    brain["move"], brain["down"] = 0, False
    if robot["hitstun"] > 0:
        return
    rect = robot["rect"]
    center = rect.x + rect.width / 2
    if rect.right < FLOOR.left or rect.left > FLOOR.right or rect.top > FLOOR.top:
        # Fuera del escenario: volver hacia el centro y saltar antes de caer más.
        brain["move"] = 1 if center < WIDTH / 2 else -1
        if robot["vy"] > 0 and rect.bottom > FLOOR.top - 30:
            jump(robot)
        return
    rivals = [r for r in robots if r is not robot and r["stocks"] > 0]
    if not rivals:
        return
    target = rivals[0]
    dx = target["rect"].x + target["rect"].width / 2 - center
    dy = target["rect"].y - rect.y
    if target["respawn"] > 0:
        dx = WIDTH / 2 - center  # espera en el centro a que pueda recibir golpes
        if abs(dx) > 20:
            brain["move"] = 1 if dx > 0 else -1
        return
    if abs(dx) > 30:
        brain["move"] = 1 if dx > 0 else -1
        on_floor = standing_on(robot, FLOOR)
        if on_floor and ((brain["move"] < 0 and rect.left < FLOOR.left + 8)
                         or (brain["move"] > 0 and rect.right > FLOOR.right - 8)):
            brain["move"] = 0  # no se tira por el borde detrás del rival
    if brain["wait"] > 0 or robot["attack"] is not None:
        return
    if dy < -40 and robot["on_ground"] and abs(dx) < 70:
        jump(robot)
        brain["wait"] = 0.4
    elif dy > 40 and robot["on_ground"] and abs(dx) < 70:
        brain["down"] = True
    elif abs(dx) <= 32 and abs(dy) < 24:
        robot["facing"] = 1 if dx > 0 else -1
        level = LEVELS[difficulty]
        heavy = target["percent"] >= 80 and random.random() < 0.6 or random.random() < level["heavy"]
        action(robot["number"], "strong" if heavy else "light")
        brain["wait"] = random.uniform(*level["wait"])


# --- Simulación --------------------------------------------------------------


def update(dt):
    global freeze, shake
    sparks.update(dt)
    shake = max(0.0, shake - dt)
    if state != "fight":
        stick_menu()
        return
    if freeze > 0:
        freeze -= dt
        return
    for robot in robots:
        if robot["stocks"] > 0:
            if robot["cpu"] is not None:
                think(robot, dt)
            move(robot, dt)
    for robot in robots:
        if robot["stocks"] > 0:
            check_hits(robot)


def attack_length(attack):
    data = ATTACKS[attack["kind"]]
    return data["startup"] + data["active"] + data["recovery"]


def move(robot, dt):
    number = robot["number"]
    for timer in ("hitstun", "drop", "respawn"):
        robot[timer] = max(0.0, robot[timer] - dt)
    attack = robot["attack"]
    if attack is not None:
        attack["time"] += dt
        if attack["time"] >= attack_length(attack):
            robot["attack"] = attack = None

    if robot["hitstun"] > 0:
        robot["vx"] *= math.exp(-KNOCK_DRAG * dt)  # sale volando y frena poco a poco
    else:
        brain = robot["cpu"]
        direction = brain["move"] if brain else axis(number)
        if robot["on_ground"]:
            robot["vx"] = 0.0 if attack else direction * RUN  # en el suelo, golpear te planta
            if (brain["down"] if brain else holding_down(number)) and any(standing_on(robot, ledge) for ledge in LEDGES):
                robot["drop"] = DROP
        else:
            change = direction * RUN - robot["vx"]
            robot["vx"] += max(-AIR_CONTROL * dt, min(AIR_CONTROL * dt, change))
        if direction and attack is None:
            robot["facing"] = direction
    robot["vy"] += GRAVITY * dt
    if robot["hitstun"] == 0:
        robot["vy"] = min(robot["vy"], MAX_FALL)

    rect = robot["rect"]
    rect.x += robot["vx"] * dt
    if rect.overlaps(FLOOR):  # un lado de la plataforma maciza
        rect.x = FLOOR.left - rect.width if robot["vx"] > 0 else FLOOR.right
        robot["vx"] = 0.0
    previous_bottom, previous_top = rect.bottom, rect.top
    rect.y += robot["vy"] * dt
    robot["on_ground"] = False
    if rect.overlaps(FLOOR):
        if previous_bottom <= FLOOR.top + 0.5:
            land(robot, FLOOR)
        elif previous_top >= FLOOR.bottom - 0.5:
            rect.y = FLOOR.bottom
            robot["vy"] = 0.0
    elif robot["vy"] >= 0 and robot["drop"] == 0:
        for ledge in LEDGES:  # las finas solo se pisan desde arriba
            if previous_bottom <= ledge.top + 0.5 and rect.bottom >= ledge.top and rect.right > ledge.left and rect.left < ledge.right:
                land(robot, ledge)
    if not rect.overlaps(BLAST):
        lose_stock(robot)


def standing_on(robot, platform):
    rect = robot["rect"]
    return abs(rect.bottom - platform.top) < 1 and rect.right > platform.left and rect.left < platform.right


def land(robot, platform):
    robot["rect"].y = platform.top - robot["rect"].height
    robot["vy"] = 0.0
    robot["on_ground"] = True
    robot["jumps"] = 1


def hitbox(robot):
    """Zona que golpea delante del robot, o ``None`` si no está golpeando."""
    attack = robot["attack"]
    if attack is None:
        return None
    data = ATTACKS[attack["kind"]]
    if not data["startup"] <= attack["time"] < data["startup"] + data["active"]:
        return None
    rect = robot["rect"]
    x = rect.right if robot["facing"] > 0 else rect.left - data["width"]
    return px.Rect(x, rect.y + 13 - data["height"] / 2, data["width"], data["height"])


def check_hits(robot):
    box = hitbox(robot)
    if box is None:
        return
    for target in robots:
        if (target is robot or target["stocks"] == 0 or target["respawn"] > 0
                or target["number"] in robot["attack"]["hit"]):
            continue
        if box.overlaps(target["rect"]):
            strike(robot, target)


def strike(attacker, target):
    """El golpe sube el porcentaje y lanza al rival; más lejos cuanto más alto."""
    global freeze, shake
    data = ATTACKS[attacker["attack"]["kind"]]
    attacker["attack"]["hit"].add(target["number"])
    target["percent"] += data["damage"]
    speed = data["base"] + data["growth"] * target["percent"]
    angle = math.radians(data["angle"])
    target["vx"] = math.cos(angle) * speed * attacker["facing"]
    target["vy"] = -math.sin(angle) * speed
    target["hitstun"] = min(speed / 1200, 1.2)
    target["attack"] = None
    target["on_ground"] = False
    freeze = data["stop"]
    rect = target["rect"]
    sparks.emit(6 + data["damage"], rect.x + rect.width / 2, rect.y + 12)
    if attacker["attack"]["kind"] == "strong":
        shake = 0.25
        sounds["smash"].play()
    else:
        sounds["punch"].play()


def lose_stock(robot):
    global winner, shake
    robot["stocks"] -= 1
    sounds["ko"].play()
    shake = 0.35
    rect = robot["rect"]
    sparks.emit(40, max(8, min(WIDTH - 8, rect.x)), max(8, min(HEIGHT - 8, rect.y)))
    if robot["stocks"] > 0:
        spawn(robot)
        return
    robot["attack"] = None
    alive = [r for r in robots if r["stocks"] > 0]
    if len(alive) <= 1:
        go("over")  # el menú del final empieza en «REVANCHA»
        winner = alive[0]["number"] if alive else None
        sounds["win"].play()


# --- Dibujo ------------------------------------------------------------------


def draw():
    draw_background()
    px.graphics.push()
    if shake > 0:
        strength = 6 * shake
        px.graphics.translate(random.uniform(-strength, strength), random.uniform(-strength, strength))
    draw_stage()
    fighting = state in ("fight", "pause", "over")
    if fighting:
        for robot in robots:
            draw_robot(robot)
    else:
        for i in range(len(PLAYERS)):  # los dos titanes, frente a frente
            px.graphics.set_color(1, 1, 1)
            px.graphics.draw(images[i], 250 + 76 * i, FLOOR.top - 64, quad=quads[0], flip_x=i == 1, scale_x=2)
    px.graphics.draw(sparks)
    px.graphics.pop()
    if fighting:
        draw_hud()
    {"title": draw_title, "menu": draw_menu, "controls": draw_controls,
     "pause": draw_pause, "over": draw_over}.get(state, lambda: None)()


def draw_background():
    """Un desguace de noche: luna, estrellas y pilas de chatarra al fondo."""
    px.graphics.set_color(0.9, 0.9, 0.8)
    for x, y in ((30, 30), (95, 70), (160, 22), (420, 40), (470, 95), (600, 60), (250, 100), (330, 18)):
        px.graphics.rectangle("fill", x, y, 1, 1)
    px.graphics.set_color(0.92, 0.9, 0.78)
    px.graphics.circle("fill", 560, 55, 22)
    px.graphics.set_color(0.08, 0.07, 0.11)
    px.graphics.circle("fill", 550, 49, 19)  # luna creciente
    px.graphics.set_color(0.13, 0.11, 0.18)
    for x, width, height in ((0, 120, 90), (90, 80, 140), (200, 140, 70), (330, 90, 120), (440, 130, 95), (560, 80, 150)):
        px.graphics.rectangle("fill", x, HEIGHT - height, width, height)
    px.graphics.set_color(0.18, 0.15, 0.24)
    for x, y in ((40, 290), (120, 240), (250, 305), (360, 260), (480, 285), (590, 230)):
        px.graphics.circle("fill", x, y, 14)


def draw_stage():
    px.graphics.set_color(0.42, 0.44, 0.5)
    px.graphics.rectangle("fill", FLOOR.x, FLOOR.y, FLOOR.width, FLOOR.height)
    px.graphics.set_color(0.3, 0.31, 0.36)
    px.graphics.rectangle("fill", FLOOR.x, FLOOR.y + 8, FLOOR.width, FLOOR.height - 8)
    for x in range(int(FLOOR.x), int(FLOOR.right) - 10, 20):  # franjas de aviso
        px.graphics.set_color(0.95, 0.75, 0.15) if (x // 20) % 2 else px.graphics.set_color(0.15, 0.15, 0.18)
        px.graphics.rectangle("fill", x, FLOOR.y, 20, 4)
    px.graphics.set_color(0.2, 0.2, 0.24)
    for x in range(int(FLOOR.x) + 10, int(FLOOR.right), 40):
        px.graphics.circle("fill", x, FLOOR.y + 17, 2)
    for ledge in LEDGES:
        px.graphics.set_color(0.55, 0.57, 0.63)
        px.graphics.rectangle("fill", ledge.x, ledge.y, ledge.width, ledge.height)
        px.graphics.set_color(0.3, 0.31, 0.36)
        px.graphics.rectangle("fill", ledge.x, ledge.y + ledge.height - 2, ledge.width, 2)


def draw_robot(robot):
    if robot["stocks"] == 0 or (robot["respawn"] > 0 and int(robot["respawn"] * 12) % 2):
        return  # parpadea al volver
    attack = robot["attack"]
    frame = 0
    if attack is not None:
        data = ATTACKS[attack["kind"]]
        if attack["kind"] == "light":
            frame = 1
        elif attack["time"] >= data["startup"]:
            frame = 2
    rect = robot["rect"]
    flip = robot["facing"] < 0
    # El dibujo mide 32×32 y el cuerpo ocupa las columnas 6 a 24 mirando a la derecha.
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images[robot["number"]], rect.x - (8 if flip else 6), rect.y - 4,
                     quad=quads[frame], flip_x=flip)
    if attack is not None and attack["kind"] == "strong" and frame == 0:
        px.graphics.set_color(1, 1, 0.6, 0.6)  # cargando el golpe fuerte
        px.graphics.circle("line", rect.x + rect.width / 2, rect.y + 14, 18 - 40 * attack["time"])


def percent_color(percent):
    """Blanco a cero; cada vez más rojo cuanto más daño."""
    heat = min(percent / 150, 1)
    return 1, 1 - 0.75 * heat, 1 - 0.8 * heat


def name(number):
    return "Máquina" if number >= players else PLAYERS[number]["name"]


def draw_hud():
    for robot in robots:
        player = PLAYERS[robot["number"]]
        x = 150 + 230 * robot["number"]
        px.graphics.set_color(*player["color"])
        px.graphics.set_font(font)
        px.graphics.print(name(robot["number"]), x, 306)
        for life in range(robot["stocks"]):
            px.graphics.circle("fill", x + 6 + 14 * life, 340, 5)
        px.graphics.set_font(big_font)
        px.graphics.set_color(*percent_color(robot["percent"]))
        px.graphics.printf(f"{robot['percent']}%", x + 40, 310, 90, "right")


def centered(text, y, size_font):
    px.graphics.set_font(size_font)
    px.graphics.printf(text, 0, y, WIDTH, "center")


def panel(y, height):
    px.graphics.set_color(0.05, 0.04, 0.08, 0.85)
    px.graphics.rectangle("fill", 40, y, WIDTH - 80, height)


def draw_logo(y):
    px.graphics.set_color(0.95, 0.35, 0.15)
    centered("NOCHE DE TITANES", y + 2, title_font)  # sombra
    px.graphics.set_color(1, 0.82, 0.3)
    centered("NOCHE DE TITANES", y, title_font)


def draw_options(screen, y):
    for i, option in enumerate(MENUS[screen]):
        label = f"DIFICULTAD: < {difficulty} >" if option == "DIFICULTAD" else option
        if i == choice:
            px.graphics.set_color(1, 0.82, 0.3)
            label = f"> {label} <"
        else:
            px.graphics.set_color(0.7, 0.7, 0.76)
        centered(label, y + 22 * i, font)


def hint(text):
    px.graphics.set_color(0.7, 0.7, 0.76)
    centered(text, 340, font)


def draw_title():
    panel(35, 100)
    draw_logo(48)
    px.graphics.set_color(0.8, 0.8, 0.86)
    centered("Robots de chatarra se pelean en el desguace", 105, font)
    if int(px.timer.get_time() * 2) % 2 == 0:  # parpadea
        px.graphics.set_color(1, 1, 1)
        centered("Pulsa Enter o Start", 300, font)


def draw_menu():
    panel(20, 175)
    draw_logo(30)
    draw_options("menu", 85)
    hint("Flechas o cruceta: elegir · Enter o A: aceptar · Escape o B: volver")


def draw_controls():
    panel(20, 210)
    px.graphics.set_color(1, 0.82, 0.3)
    centered("CONTROLES", 30, big_font)
    lines = [
        "Naranja: A D moverse, W saltar, S bajar, G golpe, H golpe fuerte",
        "Azul: flechas, K golpe, L golpe fuerte",
        "Contra la máquina, valen las dos filas de teclas",
        "Mando: palanca o cruceta, A saltar, X golpe, B golpe fuerte",
        "Escape o Start: pausa · F11: pantalla completa",
        "Saca al rival de la pantalla. Cuanto más % tiene, más lejos vuela.",
    ]
    px.graphics.set_color(1, 1, 1)
    for i, line in enumerate(lines):
        centered(line, 80 + 22 * i, font)
    hint("Enter, Escape, A o B: volver")


def draw_pause():
    px.graphics.set_color(0, 0, 0, 0.6)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    px.graphics.set_color(1, 1, 1)
    centered("PAUSA", 80, big_font)
    draw_options("pause", 140)


def draw_over():
    px.graphics.set_color(0, 0, 0, 0.55)
    px.graphics.rectangle("fill", 0, 95, WIDTH, 130)
    if winner is None:
        px.graphics.set_color(1, 1, 1)
        centered("¡Empate!", 105, big_font)
    else:
        px.graphics.set_color(*PLAYERS[winner]["color"])
        centered(f"¡Gana {name(winner)}!", 105, big_font)
    draw_options("over", 160)


if __name__ == "__main__":
    px.run("Noche de titanes", WIDTH, HEIGHT)
