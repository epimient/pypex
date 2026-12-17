"""Noche de titanes, paso 3: vidas, volver al escenario y un ganador.

Jugador 1: A D moverse, W saltar, S bajar, G golpe, H golpe fuerte.
Jugador 2: flechas, K golpe, L golpe fuerte. Enter: revancha al acabar.
"""

import math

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
# retroceso. El retroceso es base + growth × porcentaje, en px/s.
ATTACKS = {
    "light": {"startup": 0.05, "active": 0.10, "recovery": 0.12, "damage": 4,
              "base": 100, "growth": 3.0, "width": 16, "height": 12, "angle": 35, "stop": 0.05},
    "strong": {"startup": 0.22, "active": 0.10, "recovery": 0.30, "damage": 12,
               "base": 180, "growth": 6.0, "width": 20, "height": 20, "angle": 40, "stop": 0.12},
}
PLAYERS = [
    {"image": "robot_tuerca.png", "start": 230,
     "keys": {"left": "a", "right": "d", "jump": "w", "down": "s", "light": "g", "strong": "h"}},
    {"image": "robot_voltio.png", "start": 410,
     "keys": {"left": "left", "right": "right", "jump": "up", "down": "down", "light": "k", "strong": "l"}},
]
state = "fight"   # "fight" o "over"
robots = []
winner = None
freeze = 0.0      # parón breve al golpear, para que el golpe se note


def load():
    global images, quads, big_font, font
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    images = [px.graphics.new_sprite(f"assets/{p['image']}") for p in PLAYERS]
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
        robot = {"number": number, "stocks": STOCKS, "facing": 1 if number == 0 else -1}
        spawn(robot)
        robots.append(robot)
    state, winner, freeze = "fight", None, 0.0


def spawn(robot):
    """Coloca el robot sobre la plataforma principal, con el porcentaje a cero."""
    robot.update(rect=px.Rect(PLAYERS[robot["number"]]["start"], 40, 18, 28), vx=0.0, vy=0.0,
                 on_ground=False, jumps=1, percent=0, attack=None, hitstun=0.0, drop=0.0, respawn=RESPAWN)


def keypressed(key):
    if key == "escape":
        px.quit()
    elif state == "over" and key == "return":
        new_game()
    elif state != "fight":
        return
    for number, player in enumerate(PLAYERS):
        for what in ("jump", "light", "strong"):
            if key == player["keys"][what]:
                action(number, what)


def action(number, what):
    robot = robots[number]
    if robot["stocks"] == 0 or robot["hitstun"] > 0:
        return
    if what == "jump":
        jump(robot)
    elif robot["attack"] is None:
        robot["attack"] = {"kind": what, "time": 0.0, "hit": set(), "data": ATTACKS[what]}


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


def axis(number):
    keys = PLAYERS[number]["keys"]
    return px.keyboard.is_down(keys["right"]) - px.keyboard.is_down(keys["left"])


def update(dt):
    global freeze
    if state != "fight":
        return
    if freeze > 0:
        freeze -= dt
        return
    for robot in robots:
        if robot["stocks"] > 0:
            move(robot, dt)
    for robot in robots:
        if robot["stocks"] > 0:
            check_hits(robot)


def attack_length(attack):
    data = attack["data"]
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
        direction = axis(number)
        if robot["on_ground"]:
            robot["vx"] = 0.0 if attack else direction * RUN  # en el suelo, golpear te planta
            if px.keyboard.is_down(PLAYERS[number]["keys"]["down"]) and any(standing_on(robot, ledge) for ledge in LEDGES):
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
    speed = data["base"] + data["growth"] * target["percent"]
    angle = math.radians(data["angle"])
    target["vx"] = math.cos(angle) * speed * direction
    target["vy"] = -math.sin(angle) * speed
    target["hitstun"] = min(speed / 1200, 1.2)
    target["attack"] = None
    target["on_ground"] = False
    freeze = max(freeze, data["stop"])


def lose_stock(robot):
    global state, winner
    robot["stocks"] -= 1
    if robot["stocks"] > 0:
        spawn(robot)
        return
    robot["attack"] = None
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
    if robot["hitstun"] > 0:
        frame = 4
    elif attack is not None:
        if attack["kind"] == "light":
            frame = 1
        elif attack["time"] >= attack["data"]["startup"]:
            frame = 2
    rect = robot["rect"]
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images[robot["number"]], rect.x + rect.width / 2, rect.bottom, quad=quads[frame],
                     flip_x=robot["facing"] < 0, origin_x=16, origin_y=32)


def percent_color(percent):
    """Blanco a cero; cada vez más rojo cuanto más daño."""
    heat = min(percent / 150, 1)
    return 1, 1 - 0.75 * heat, 1 - 0.8 * heat


def draw_hud():
    for robot in robots:
        x = 150 + 230 * robot["number"]
        px.graphics.set_color(1, 1, 1)
        for life in range(robot["stocks"]):
            px.graphics.circle("fill", x + 6 + 14 * life, 340, 5)
        px.graphics.set_font(big_font)
        px.graphics.set_color(*percent_color(robot["percent"]))
        px.graphics.printf(f"{robot['percent']}%", x + 40, 310, 90, "right")



def draw_over():
    px.graphics.set_color(0.05, 0.04, 0.08, 0.85)
    px.graphics.rectangle("fill", 40, 90, WIDTH - 80, 90)
    px.graphics.set_color(1, 0.82, 0.3)
    px.graphics.set_font(big_font)
    text = "¡Empate!" if winner is None else f"¡Gana el jugador {winner + 1}!"
    px.graphics.printf(text, 0, 105, WIDTH, "center")
    px.graphics.set_color(1, 1, 1)
    px.graphics.set_font(font)
    px.graphics.printf("Enter: revancha · Escape: salir", 0, 150, WIDTH, "center")


px.run("Noche de titanes · paso 3", WIDTH, HEIGHT)
