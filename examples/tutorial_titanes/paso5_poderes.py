"""Noche de titanes, paso 5: cuatro titanes, cada uno con su poder.

Jugador 1: A D moverse, W saltar, S bajar, G golpe, H golpe fuerte, Y poder.
Al acabar: Enter revancha; 1 a 4 eligen tu titán (la máquina elige otro).
"""

import math
import random

import pypex as px

WIDTH, HEIGHT = 640, 360
GRAVITY = 1500     # px/s² hacia abajo
AIR_CONTROL = 1200  # px/s² para cambiar de dirección en el aire
MAX_FALL = 650
STOCKS = 3         # vidas de cada robot
RESPAWN = 1.5      # segundos sin recibir golpes al volver
DROP = 0.25        # segundos que se atraviesan las plataformas finas al bajar
KNOCK_DRAG = 2.5   # cuánto frena en el aire un robot lanzado por un golpe

FLOOR = px.Rect(130, 270, 380, 26)   # plataforma principal, maciza
LEDGES = [px.Rect(180, 205, 90, 6), px.Rect(370, 205, 90, 6), px.Rect(275, 145, 90, 6)]
BLAST = px.Rect(-70, -150, WIDTH + 140, HEIGHT + 210)  # quien sale de aquí pierde una vida

# Cada golpe: tiempos (preparación, golpe activo, recuperación), daño y
# retroceso. El retroceso es base + growth × porcentaje, en px/s.
ATTACKS = {
    "light": {"startup": 0.05, "active": 0.10, "recovery": 0.12, "damage": 4,
              "base": 100, "growth": 3.0, "width": 16, "height": 12, "angle": 35, "stop": 0.05},
    "strong": {"startup": 0.22, "active": 0.10, "recovery": 0.30, "damage": 12,
               "base": 180, "growth": 6.0, "width": 20, "height": 20, "angle": 40, "stop": 0.12},
}
# Los cuatro titanes. run y jump en px/s; weight divide el retroceso que
# reciben (más pesado, vuela menos); strength multiplica el daño de sus golpes;
# air_jumps son los saltos en el aire.
ROBOTS = [
    {"id": "tuerca", "name": "Tuerca", "color": (1, 0.6, 0.25), "run": 190, "jump": 470, "weight": 1.0,
     "strength": 1.0, "air_jumps": 1, "power": "dash", "about": "Equilibrado",
     "power_name": "Embestida: carga hacia delante; sirve para volver"},
    {"id": "voltio", "name": "Voltio", "color": (0.4, 0.72, 1), "run": 210, "jump": 480, "weight": 0.95,
     "strength": 1.0, "air_jumps": 1, "power": "shock", "about": "Rápido",
     "power_name": "Descarga: lanza hacia arriba a quien esté cerca"},
    {"id": "yunque", "name": "Yunque", "color": (0.5, 0.88, 0.4), "run": 150, "jump": 420, "weight": 1.35,
     "strength": 1.25, "air_jumps": 1, "power": "pound", "about": "Pesado: vuela menos y pega más",
     "power_name": "Pisotón: cae en picado y suelta una onda"},
    {"id": "helice", "name": "Hélice", "color": (0.88, 0.55, 0.98), "run": 225, "jump": 490, "weight": 0.8,
     "strength": 0.9, "air_jumps": 2, "power": "spin", "about": "Ligero: dos saltos en el aire",
     "power_name": "Hélice: sube girando y golpea hacia arriba"},
]
# Poderes: cooldown es la recarga en segundos; el resto, como los golpes.
POWERS = {
    "dash": {"cooldown": 4.0, "time": 0.28, "speed": 560, "damage": 8, "base": 170, "growth": 4.0,
             "angle": 25, "stop": 0.08},
    "shock": {"cooldown": 5.0, "startup": 0.12, "time": 0.38, "radius": 44, "damage": 10, "base": 180,
              "growth": 4.5, "angle": 65, "stop": 0.1},
    "pound": {"cooldown": 5.0, "hop": 330, "fall": 760, "radius": 66, "damage": 12, "base": 200,
              "growth": 5.0, "angle": 70, "stop": 0.12},
    "spin": {"cooldown": 3.5, "time": 0.35, "rise": 540, "damage": 7, "base": 160, "growth": 4.0,
             "angle": 80, "stop": 0.06},
}
# Cada jugador: dónde aparece y sus teclas.
PLAYERS = [
    {"start": 230, "keys": {"left": "a", "right": "d", "jump": "w", "down": "s",
                            "light": "g", "strong": "h", "power": "y"}},
    {"start": 410, "keys": {"left": "left", "right": "right", "jump": "up", "down": "down",
                            "light": "k", "strong": "l", "power": "o"}},
]
state = "fight"   # "fight" o "over"
players = 1       # 1: contra la máquina; 2: dos personas
picks = [0, 1]    # robot elegido por cada jugador (índice en ROBOTS)
robots = []
winner = None
freeze = 0.0      # parón breve al golpear, para que el golpe se note


def load():
    global images, quads, big_font, font
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    images = [px.graphics.new_sprite(f"assets/robot_{robot['id']}.png") for robot in ROBOTS]
    # Fotogramas: quieto, golpe, golpe fuerte, poder y golpeado.
    quads = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(5)]
    big_font = px.graphics.new_font(size=32)
    font = px.graphics.new_font(size=14)
    px.graphics.set_background_color(0.08, 0.07, 0.11)
    new_game()


def new_game():
    global state, robots, winner, freeze
    robots = []
    for number in range(len(PLAYERS)):
        robot = {"number": number, "kind": picks[number], "stocks": STOCKS, "facing": 1 if number == 0 else -1,
                 "cpu": {"move": 0, "down": False, "wait": 0.5} if number >= players else None}
        spawn(robot)
        robots.append(robot)
    state, winner, freeze = "fight", None, 0.0


def spawn(robot):
    """Coloca el robot sobre la plataforma principal, con el porcentaje a cero."""
    robot.update(rect=px.Rect(PLAYERS[robot["number"]]["start"], 40, 18, 28), vx=0.0, vy=0.0,
                 on_ground=False, jumps=stats(robot)["air_jumps"], percent=0, attack=None, hitstun=0.0, drop=0.0,
                 respawn=RESPAWN, power=None, cool=0.0)


def stats(robot):
    return ROBOTS[robot["kind"]]


def keypressed(key):
    if key == "escape":
        px.quit()
    elif state == "over" and key in ("return", "1", "2", "3", "4"):
        if key != "return":
            picks[0] = int(key) - 1
        for slot in range(players, len(PLAYERS)):  # la máquina elige otro robot al azar
            picks[slot] = random.choice([i for i in range(len(ROBOTS)) if i != picks[0]])
        new_game()
    elif state != "fight":
        return
    for number in range(players):  # los robots de la máquina no hacen caso al teclado
        for what in ("jump", "light", "strong", "power"):
            if key == PLAYERS[number]["keys"][what]:
                action(number, what)


def action(number, what):
    robot = robots[number]
    if robot["stocks"] == 0 or robot["hitstun"] > 0:
        return
    if robot["power"] is not None:
        return
    if what == "jump":
        jump(robot)
    elif what == "power":
        use_power(robot)
    elif robot["attack"] is None:
        data = dict(ATTACKS[what])
        data["damage"] = round(data["damage"] * stats(robot)["strength"])
        robot["attack"] = {"kind": what, "time": 0.0, "hit": set(), "data": data}


def jump(robot):
    if robot["attack"] is not None:
        return
    if robot["on_ground"]:
        robot["vy"] = -stats(robot)["jump"]
    elif robot["jumps"] > 0:
        robot["jumps"] -= 1
        robot["vy"] = -stats(robot)["jump"] * 0.9
    else:
        return
    robot["on_ground"] = False


def axis(number):
    keys = PLAYERS[number]["keys"]
    return px.keyboard.is_down(keys["right"]) - px.keyboard.is_down(keys["left"])


def holding_down(number):
    return px.keyboard.is_down(PLAYERS[number]["keys"]["down"])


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
    power = stats(robot)["power"]
    if rect.right < FLOOR.left or rect.left > FLOOR.right or rect.top > FLOOR.top:
        # Fuera del escenario: volver hacia el centro y saltar antes de caer más.
        brain["move"] = 1 if center < WIDTH / 2 else -1
        if robot["vy"] > 0 and rect.bottom > FLOOR.top - 30:
            if robot["jumps"] > 0:
                jump(robot)
            elif power in ("dash", "spin") and robot["cool"] == 0 and robot["power"] is None:
                robot["facing"] = brain["move"]
                use_power(robot)  # la embestida y la hélice sirven para volver
        return
    rivals = [r for r in robots if r is not robot and r["stocks"] > 0]
    if not rivals:
        return
    target = rivals[0]
    dx = target["rect"].x + target["rect"].width / 2 - center
    dy = target["rect"].y - rect.y
    goal_x = dx if target["respawn"] == 0 else WIDTH / 2 - center  # si el rival vuelve, espera en el centro
    if abs(goal_x) > 30:
        brain["move"] = 1 if goal_x > 0 else -1
        on_floor = standing_on(robot, FLOOR)
        if on_floor and ((brain["move"] < 0 and rect.left < FLOOR.left + 8)
                         or (brain["move"] > 0 and rect.right > FLOOR.right - 8)):
            brain["move"] = 0  # no se tira por el borde detrás del rival
    if brain["wait"] > 0 or robot["attack"] is not None or target["respawn"] > 0:
        return
    if robot["cool"] == 0 and random.random() < 0.5:
        dash = POWERS["dash"]
        lands = center + (1 if dx > 0 else -1) * dash["speed"] * dash["time"]  # dónde acabaría
        use = {"dash": abs(dy) < 20 and 40 < abs(dx) < 170 and FLOOR.left + 10 < lands < FLOOR.right - 10,
               "shock": abs(dx) < 40 and abs(dy) < 40,
               "pound": abs(dx) < 60 and abs(dy) < 30,
               "spin": dy < -15 and abs(dx) < 30}[power]
        if use:
            robot["facing"] = 1 if dx > 0 else -1
            action(robot["number"], "power")
            brain["wait"] = random.uniform(0.25, 0.5)
            return
    if dy < -40 and robot["on_ground"] and abs(dx) < 70:
        jump(robot)
        brain["wait"] = 0.4
    elif dy > 40 and robot["on_ground"] and abs(dx) < 70:
        brain["down"] = True
    elif abs(dx) <= 32 and abs(dy) < 24:
        robot["facing"] = 1 if dx > 0 else -1
        heavy = target["percent"] >= 80 and random.random() < 0.6 or random.random() < 0.15
        action(robot["number"], "strong" if heavy else "light")
        brain["wait"] = random.uniform(0.25, 0.5)


def update(dt):
    global freeze
    if state != "fight":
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
            check_power(robot)


def attack_length(attack):
    data = attack["data"]
    return data["startup"] + data["active"] + data["recovery"]


def move(robot, dt):
    number = robot["number"]
    for timer in ("hitstun", "drop", "respawn", "cool"):
        robot[timer] = max(0.0, robot[timer] - dt)
    attack = robot["attack"]
    if attack is not None:
        attack["time"] += dt
        if attack["time"] >= attack_length(attack):
            robot["attack"] = attack = None
    power = robot["power"]
    if power is not None:
        power["time"] += dt
    run = stats(robot)["run"]

    if robot["hitstun"] > 0:
        robot["vx"] *= math.exp(-KNOCK_DRAG * dt)  # sale volando y frena poco a poco
    elif power is not None and power["name"] == "dash":
        robot["vx"] = POWERS["dash"]["speed"] * robot["facing"]
    else:
        brain = robot["cpu"]
        direction = brain["move"] if brain else axis(number)
        if robot["on_ground"]:
            planted = attack is not None or (power is not None and power["name"] == "shock")
            robot["vx"] = 0.0 if planted else direction * run  # en el suelo, golpear te planta
            if (brain["down"] if brain else holding_down(number)) and any(standing_on(robot, ledge) for ledge in LEDGES):
                robot["drop"] = DROP
        else:
            change = direction * run - robot["vx"]
            robot["vx"] += max(-AIR_CONTROL * dt, min(AIR_CONTROL * dt, change))
        if direction and attack is None and power is None:
            robot["facing"] = direction
    if not (power is not None and power["name"] == "dash"):  # la embestida vuela recta
        robot["vy"] += GRAVITY * dt
    if robot["hitstun"] == 0:
        robot["vy"] = min(robot["vy"], MAX_FALL)
    if power is not None:
        power_motion(robot, power)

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
    robot["jumps"] = stats(robot)["air_jumps"]


def hitbox(robot):
    """Zona que golpea delante del robot, o ``None`` si no está golpeando."""
    attack = robot["attack"]
    if attack is None:
        return None
    data = attack["data"]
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
    """Un golpe cuerpo a cuerpo acierta."""
    attack = attacker["attack"]
    attack["hit"].add(target["number"])
    hurt(target, attack["data"], attacker["facing"])


def hurt(target, data, direction):
    """Sube el porcentaje y lanza al robot; más lejos cuanto más alto."""
    global freeze
    target["percent"] += data["damage"]
    speed = (data["base"] + data["growth"] * target["percent"]) / stats(target)["weight"]
    angle = math.radians(data["angle"])
    target["vx"] = math.cos(angle) * speed * direction
    target["vy"] = -math.sin(angle) * speed
    target["hitstun"] = min(speed / 1200, 1.2)
    target["attack"] = None
    target["power"] = None  # un golpe corta el poder
    target["on_ground"] = False
    freeze = max(freeze, data["stop"])


# --- Poderes -----------------------------------------------------------------


def use_power(robot):
    """El botón de poder: cada robot tiene el suyo y luego tiene que recargar."""
    if robot["cool"] > 0 or robot["attack"] is not None:
        return
    name = stats(robot)["power"]
    robot["power"] = {"name": name, "time": 0.0, "hit": set()}
    robot["cool"] = POWERS[name]["cooldown"]
    if name == "pound" and robot["on_ground"]:
        robot["vy"] = -POWERS["pound"]["hop"]  # salta y luego cae en picado
        robot["on_ground"] = False
    elif name == "spin":
        robot["jumps"] = 0


def power_motion(robot, power):
    """Lo que hace el poder con la velocidad, después de la gravedad."""
    data = POWERS[power["name"]]
    if power["name"] == "dash":
        robot["vy"] = 0.0
    elif power["name"] == "shock":
        robot["vy"] = min(robot["vy"], 40)  # en el aire, casi flota mientras descarga
    elif power["name"] == "spin":
        robot["vy"] = -data["rise"] * max(0.0, 1 - power["time"] / data["time"])
    elif power["name"] == "pound" and robot["vy"] > 0:
        robot["vy"] = data["fall"]


def power_area(robot):
    """Zona que golpea el poder ahora mismo, o ``None``."""
    power = robot["power"]
    rect = robot["rect"]
    data = POWERS[power["name"]]
    if power["name"] == "dash":
        x = rect.x + (6 if robot["facing"] > 0 else -6)
        return px.Rect(x, rect.y, rect.width, rect.height)
    if power["name"] == "shock" and power["time"] >= data["startup"]:
        size = 2 * data["radius"]
        return px.Rect(rect.x + rect.width / 2 - data["radius"], rect.y + 14 - data["radius"], size, size)
    if power["name"] == "spin":
        return px.Rect(rect.x - 8, rect.y - 16, rect.width + 16, 22)
    return None


def check_power(robot):
    """Aplica el poder a los rivales y lo termina cuando toca."""
    power = robot["power"]
    if power is None:
        return
    data = dict(POWERS[power["name"]])
    data["damage"] = round(data["damage"] * stats(robot)["strength"])
    rect = robot["rect"]
    center = rect.x + rect.width / 2
    if power["name"] == "pound":
        if robot["on_ground"] and power["time"] > 0.08:  # tocó suelo: la onda
            for target in rivals_of(robot):
                dx = target["rect"].x + target["rect"].width / 2 - center
                if abs(dx) < data["radius"] and abs(target["rect"].bottom - rect.bottom) < 30:
                    hurt(target, data, 1 if dx >= 0 else -1)
            robot["power"] = None
        elif power["time"] > 2.0:
            robot["power"] = None
        return
    area = power_area(robot)
    if area is not None:
        for target in rivals_of(robot):
            if target["number"] not in power["hit"] and area.overlaps(target["rect"]):
                power["hit"].add(target["number"])
                dx = target["rect"].x + target["rect"].width / 2 - center
                direction = robot["facing"] if power["name"] == "dash" else (1 if dx >= 0 else -1)
                hurt(target, data, direction)
    if power["time"] >= data["time"]:
        robot["power"] = None
        if power["name"] == "dash":  # frena al acabar; si no, se pasaría del borde
            robot["vx"] = robot["facing"] * stats(robot)["run"] * 0.4


def rivals_of(robot):
    return [r for r in robots if r is not robot and r["stocks"] > 0 and r["respawn"] == 0]


def lose_stock(robot):
    global state, winner
    robot["stocks"] -= 1
    if robot["stocks"] > 0:
        spawn(robot)
        return
    robot.update(attack=None, power=None)
    alive = [r for r in robots if r["stocks"] > 0]
    if len(alive) <= 1:
        state = "over"
        winner = alive[0]["number"] if alive else None


def draw():
    draw_stage()
    for robot in robots:
        draw_robot(robot)
    draw_hud()
    if state == "over":
        draw_over()


def draw_stage():
    px.graphics.set_color(0.42, 0.44, 0.5)
    px.graphics.rectangle("fill", FLOOR.x, FLOOR.y, FLOOR.width, FLOOR.height)
    px.graphics.set_color(0.3, 0.31, 0.36)
    px.graphics.rectangle("fill", FLOOR.x, FLOOR.y + 8, FLOOR.width, FLOOR.height - 8)
    for ledge in LEDGES:
        px.graphics.set_color(0.55, 0.57, 0.63)
        px.graphics.rectangle("fill", ledge.x, ledge.y, ledge.width, ledge.height)


def draw_robot(robot):
    if robot["stocks"] == 0 or (robot["respawn"] > 0 and int(robot["respawn"] * 12) % 2):
        return  # parpadea al volver
    attack = robot["attack"]
    frame = 0
    power = robot["power"]
    if robot["hitstun"] > 0:
        frame = 4
    elif power is not None:
        frame = 3
    elif attack is not None:
        if attack["kind"] == "light":
            frame = 1
        elif attack["time"] >= attack["data"]["startup"]:
            frame = 2
    rect = robot["rect"]
    if power is not None:
        draw_power(robot, power, rect.x + rect.width / 2)
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images[robot["kind"]], rect.x + rect.width / 2, rect.bottom, quad=quads[frame],
                     flip_x=robot["facing"] < 0, origin_x=16, origin_y=32)


def draw_power(robot, power, center):
    """Lo que se ve de cada poder, con brillo aditivo."""
    rect = robot["rect"]
    color = stats(robot)["color"]
    px.graphics.set_blend_mode("add")
    if power["name"] == "dash":
        for i in range(1, 4):  # estela
            px.graphics.set_color(color[0] * 0.4 / i, color[1] * 0.4 / i, color[2] * 0.4 / i)
            px.graphics.rectangle("fill", rect.x - robot["facing"] * 10 * i, rect.y + 6, rect.width, rect.height - 8)
    elif power["name"] == "shock":
        data = POWERS["shock"]
        grow = min(1.0, power["time"] / data["startup"])
        px.graphics.set_color(0.15, 0.4, 0.6)
        px.graphics.circle("fill", center, rect.y + 14, data["radius"] * grow)
        px.graphics.set_color(0.6, 0.95, 1)
        px.graphics.circle("line", center, rect.y + 14, data["radius"] * grow)
    elif power["name"] == "spin":
        px.graphics.set_color(0.5, 0.3, 0.6)
        px.graphics.rectangle("fill", rect.x - 8, rect.y - 16, rect.width + 16, 4)
    elif power["name"] == "pound" and robot["vy"] > 0:
        px.graphics.set_color(0.3, 0.5, 0.2)
        px.graphics.rectangle("fill", rect.x + 2, rect.y - 24, rect.width - 4, 22)
    px.graphics.set_blend_mode("alpha")


def percent_color(percent):
    """Blanco a cero; cada vez más rojo cuanto más daño."""
    heat = min(percent / 150, 1)
    return 1, 1 - 0.75 * heat, 1 - 0.8 * heat


def draw_hud():
    for robot in robots:
        x = 150 + 230 * robot["number"]
        color = stats(robot)["color"]
        px.graphics.set_color(*color)
        px.graphics.set_font(font)
        px.graphics.print(stats(robot)["name"], x, 306)
        for life in range(robot["stocks"]):
            px.graphics.circle("fill", x + 6 + 14 * life, 340, 5)
        # Barra del poder: se llena al recargar y brilla cuando está listo.
        full = 1 - robot["cool"] / POWERS[stats(robot)["power"]]["cooldown"]
        px.graphics.set_color(0.2, 0.2, 0.26)
        px.graphics.rectangle("fill", x + 90, 350, 40, 4)
        px.graphics.set_color(*color) if full >= 1 else px.graphics.set_color(0.55, 0.55, 0.6)
        px.graphics.rectangle("fill", x + 90, 350, 40 * full, 4)
        px.graphics.set_font(big_font)
        px.graphics.set_color(*percent_color(robot["percent"]))
        px.graphics.printf(f"{robot['percent']}%", x + 40, 310, 90, "right")



def draw_over():
    px.graphics.set_color(0.05, 0.04, 0.08, 0.85)
    px.graphics.rectangle("fill", 40, 90, WIDTH - 80, 90)
    px.graphics.set_color(1, 0.82, 0.3)
    px.graphics.set_font(big_font)
    text = "¡Empate!" if winner is None else f"¡Gana {ROBOTS[picks[winner]]['name']}!"
    px.graphics.printf(text, 0, 105, WIDTH, "center")
    px.graphics.set_color(1, 1, 1)
    px.graphics.set_font(font)
    px.graphics.printf("Enter: revancha · 1 a 4: elige tu titán · Escape: salir", 0, 150, WIDTH, "center")


px.run("Noche de titanes · paso 5", WIDTH, HEIGHT)
