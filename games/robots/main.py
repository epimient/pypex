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
AIR_CONTROL = 1200  # px/s² para cambiar de dirección en el aire
MAX_FALL = 650
STOCKS = 3         # vidas de cada robot
RESPAWN = 1.5      # segundos sin recibir golpes al volver
DROP = 0.25        # segundos que se atraviesan las plataformas finas al bajar
KNOCK_DRAG = 2.5   # cuánto frena en el aire un robot lanzado por un golpe

FLOOR = px.Rect(130, 270, 380, 26)   # plataforma principal, maciza
LEDGES = [px.Rect(180, 205, 90, 6), px.Rect(370, 205, 90, 6), px.Rect(275, 145, 90, 6)]
# Arenas: la plataforma maciza, las finas, el cielo y los colores. Cada una
# tiene su truco: en la azotea, la fina de arriba es un andamio que va y
# viene; en la fundición, dos chorros de vapor salen del suelo por turnos.
# FLOOR y LEDGES son los de la arena en juego (set_arena).
ARENAS = {
    "Desguace": {"floor": (130, 270, 380, 26), "ledges": [(180, 205, 90, 6), (370, 205, 90, 6), (275, 145, 90, 6)],
                 "sky": (0.08, 0.07, 0.11), "ground": ((0.42, 0.44, 0.5), (0.3, 0.31, 0.36)),
                 "ledge": (0.55, 0.57, 0.63)},
    "Azotea": {"floor": (160, 262, 320, 26), "ledges": [(195, 195, 80, 6), (365, 195, 80, 6), (280, 128, 80, 6)],
               "sky": (0.05, 0.07, 0.15), "ground": ((0.55, 0.56, 0.6), (0.33, 0.34, 0.4)),
               "ledge": (0.75, 0.6, 0.3), "moving": {"range": 120, "period": 6.0}},
    "Fundición": {"floor": (110, 276, 420, 26), "ledges": [(165, 205, 85, 6), (390, 205, 85, 6)],
                  "sky": (0.13, 0.05, 0.05), "ground": ((0.36, 0.27, 0.24), (0.22, 0.16, 0.15)),
                  "ledge": (0.5, 0.38, 0.32), "vents": [268, 348]},
}
# Chorro de vapor: cada «every» segundos sale uno, avisando antes; lanza hacia arriba.
VENT = {"every": 5.0, "warn": 1.2, "blast": 0.5, "width": 24, "height": 110,
        "damage": 8, "base": 420, "growth": 2.5, "angle": 90, "stop": 0.06}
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
# Lo que grita cada titán al usar su poder (una al azar).
PHRASES = {
    "tuerca": ["¡A toda máquina!", "¡Abran paso!", "¡Sin frenos!"],
    "voltio": ["¡Alto voltaje!", "¡Siente la chispa!", "¡Cortocircuito!"],
    "yunque": ["¡Peso pesado!", "¡Al suelo!", "¡Aplastado!"],
    "helice": ["¡Despegue!", "¡A volar!", "¡Turbo hélice!"],
}
CUTIN = 0.9        # segundos que dura la presentación del poder
CUTIN_STOP = 0.45  # de ellos, los que el juego se queda quieto
# Onomatopeyas de cómic al golpear.
WORDS = {"light": ["¡PAF!", "¡TOC!", "¡PUM!", "¡CLINK!"], "strong": ["¡CLANK!", "¡CRASH!", "¡BLAM!", "¡KRAK!"]}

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
# Objetos que caen del cielo. Se cogen al pasar por encima y cambian los golpes:
# la espada alarga el brazo y pega más; la pistola dispara rayos; la bomba se
# lanza y explota. Cada uno se gasta con sus usos.
ITEMS = {
    "sword": {"uses": 10, "reach": 18, "damage": 3},
    "laser": {"uses": 8, "speed": 520, "damage": 5, "base": 90, "growth": 1.5, "angle": 20, "stop": 0.03},
    "bomb": {"uses": 1, "fuse": 2.0, "radius": 52, "damage": 16, "base": 230, "growth": 5.0, "angle": 55, "stop": 0.12},
}
ITEM_EVERY = (6.0, 10.0)  # segundos entre un objeto y el siguiente
ITEM_LIFE = 12.0          # lo que dura en el suelo si nadie lo coge
PAD = {"a": "jump", "x": "light", "b": "strong", "y": "power"}  # botón del mando → acción

# Pantallas: "title" (portada), "menu", "controls", "select" (elegir robot),
# "fight", "pause" y "over".
state = "title"
players = 1       # 1: contra la máquina; 2: dos personas
choice = 0        # opción marcada en el menú que se ve
page = 0          # página de «Cómo se juega»
MENUS = {
    "menu": ["1 JUGADOR", "2 JUGADORES", "DIFICULTAD", "ARENA", "OBJETOS", "TEMBLOR", "PRESENTACIÓN",
             "CÓMO SE JUEGA", "SALIR"],
    "pause": ["SEGUIR", "REVANCHA", "ELEGIR ROBOT", "MENÚ PRINCIPAL"],
    "over": ["REVANCHA", "ELEGIR ROBOT", "MENÚ PRINCIPAL"],
}
# La máquina espera tras cada golpe (segundos) y a veces elige el fuerte.
LEVELS = {
    "Fácil": {"wait": (0.55, 0.9), "heavy": 0.05},
    "Normal": {"wait": (0.25, 0.5), "heavy": 0.15},
    "Difícil": {"wait": (0.08, 0.2), "heavy": 0.3},
}
difficulty = "Normal"
arena = "Desguace"  # opción del menú: una de ARENAS o "Al azar"
arena_now = "Desguace"  # la arena en juego
arena_time = 0.0  # segundos de pelea en esta arena: mueven el andamio y los chorros
vent_hits = set()  # (chorro, robot) ya lanzados, para que cada chorro golpee una vez
items_on = True   # opción del menú: si caen objetos
shake_on = True   # opción del menú: temblor de pantalla (se puede quitar si marea)
cutins_on = True  # opción del menú: presentación en grande al usar un poder
cutin = None      # la presentación que se ve ahora: {"robot", "time", "phrase"}
view = {"x": WIDTH / 2, "y": HEIGHT / 2, "zoom": 1.0}  # la cámara: se acerca si los robots están juntos
ZOOM_MAX = 1.25
popups = []       # onomatopeyas en pantalla
picks = [0, 1]    # robot elegido por cada jugador (índice en ROBOTS)
ready = [False, False]
items = []        # objetos en el escenario
shots = []        # rayos láser en vuelo
bombs = []        # bombas lanzadas
item_timer = 0.0
sticks = {}       # última posición de cada palanca, para moverse por el menú
robots = []
winner = None
freeze = 0.0      # parón breve al golpear, para que el golpe se note
trauma = 0.0      # «energía» del temblor: sube con los golpes y baja sola


def load():
    global images, item_images, quads, sounds, blows, sparks, metal, glints, dust, title_font, big_font, font, small_font, pop_font, pop_big_font
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    images = [px.graphics.new_sprite(f"assets/robot_{robot['id']}.png") for robot in ROBOTS]
    item_images = {kind: px.graphics.new_sprite(f"assets/{kind}.png") for kind in ITEMS}
    # Fotogramas: quieto, golpe, golpe fuerte, poder y golpeado.
    quads = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(5)]
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav") for name in ("jump", "punch", "smash", "ko", "win", "pickup", "laser", "boom", "zap", "whoosh")}
    # Golpes con tres tonos y del lado de la pantalla donde ocurren (PyPex 0.10):
    # así no suenan siempre iguales.
    blows = {name: [pitched(f"sounds/{name}.wav", pitch) for pitch in (0.88, 1.0, 1.15)] for name in ("punch", "smash")}
    sparks = px.graphics.new_particle_system(
        colors=[(1, 0.95, 0.5), (1, 0.6, 0.15), (1, 1, 1)], speed=(60, 260), life=(0.15, 0.45), size=(2, 3))
    # Chispas de metal: saltan hacia donde va el golpe, en arco, y caen.
    metal = {side: px.graphics.new_particle_system(
        colors=[(1, 1, 0.9), (1, 0.95, 0.55), (1, 0.8, 0.35)], speed=(90, 280), life=(0.25, 0.55),
        size=(2, 3), gravity=600, direction=spread, limit=400) for side, spread in ((1, (-60, 15)), (-1, (165, 240)))}
    glints = px.graphics.new_particle_system(  # el destello blanco en el punto del golpe
        colors=[(1, 1, 1)], speed=(0, 8), life=(0.04, 0.08), size=(5, 8))
    dust = px.graphics.new_particle_system(
        colors=[(0.55, 0.55, 0.62), (0.4, 0.4, 0.48)], speed=(20, 70), direction=(200, 340),
        gravity=150, life=(0.2, 0.4), size=(2, 3))
    title_font = px.graphics.new_font(size=44)
    big_font = px.graphics.new_font(size=32)
    font = px.graphics.new_font(size=14)
    small_font = px.graphics.new_font(size=10)
    pop_font = px.graphics.new_font(size=20)
    pop_big_font = px.graphics.new_font(size=30)
    set_arena("Desguace")


def set_arena(name):
    """Pone la plataforma maciza, las finas y el cielo de una arena."""
    global FLOOR, LEDGES, arena_now, arena_time
    data = ARENAS[name]
    FLOOR = px.Rect(*data["floor"])
    LEDGES = [px.Rect(*ledge) for ledge in data["ledges"]]
    arena_now, arena_time = name, 0.0
    vent_hits.clear()
    px.graphics.set_background_color(*data["sky"])


def new_game():
    global state, robots, winner, freeze, trauma, item_timer, cutin
    robots = []
    set_arena(random.choice(list(ARENAS)) if arena == "Al azar" else arena)
    items.clear()
    shots.clear()
    bombs.clear()
    item_timer = random.uniform(*ITEM_EVERY) / 2
    for number in range(len(PLAYERS)):
        robot = {"number": number, "kind": picks[number], "stocks": STOCKS, "facing": 1 if number == 0 else -1,
                 "cpu": {"move": 0, "down": False, "wait": 0.5} if number >= players else None}
        spawn(robot)
        robots.append(robot)
    state, winner, freeze, trauma, cutin = "fight", None, 0.0, 0.0, None
    view.update(x=WIDTH / 2, y=HEIGHT / 2, zoom=1.0)
    popups.clear()


def spawn(robot):
    """Coloca el robot sobre la plataforma principal, con el porcentaje a cero."""
    robot.update(rect=px.Rect(PLAYERS[robot["number"]]["start"], 40, 18, 28), vx=0.0, vy=0.0,
                 on_ground=False, jumps=stats(robot)["air_jumps"], percent=0, attack=None, hitstun=0.0, drop=0.0,
                 respawn=RESPAWN, item=None, power=None, cool=0.0, flash=0.0, squash=[1.0, 1.0])


def stats(robot):
    return ROBOTS[robot["kind"]]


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
    if robot["power"] is not None:
        return
    if what == "jump":
        jump(robot)
    elif what == "power":
        use_power(robot)
    elif robot["attack"] is None:
        attack(robot, what)


def attack(robot, kind):
    """Empieza un golpe; con un objeto, el golpe lo usa."""
    data = dict(ATTACKS[kind])
    data["damage"] = round(data["damage"] * stats(robot)["strength"])
    item = robot["item"]
    if item is not None and item["kind"] == "laser":
        fire(robot, big=kind == "strong")
        data.update(startup=0.0, active=0.0, recovery=0.25 if kind == "strong" else 0.18)
    elif item is not None and item["kind"] == "bomb":
        throw(robot)
        data.update(startup=0.0, active=0.0, recovery=0.2)
    elif item is not None:  # espada
        data["width"] += ITEMS["sword"]["reach"]
        data["damage"] += ITEMS["sword"]["damage"] + (2 if kind == "strong" else 0)
        use_item(robot)
    robot["attack"] = {"kind": kind, "time": 0.0, "hit": set(), "data": data}


def use_item(robot):
    robot["item"]["uses"] -= 1
    if robot["item"]["uses"] <= 0:
        robot["item"] = None


def fire(robot, big):
    rect = robot["rect"]
    data = dict(ITEMS["laser"])
    if big:  # el rayo grande hace más daño y empuja más
        data.update(damage=9, base=150, growth=3.0)
    x = rect.right if robot["facing"] > 0 else rect.left - 14
    shots.append({"rect": px.Rect(x, rect.y + 11, 14, 4 if not big else 6), "vx": data["speed"] * robot["facing"],
                  "owner": robot, "data": data})
    sounds["laser"].play()
    use_item(robot)


def throw(robot):
    rect = robot["rect"]
    bombs.append({"rect": px.Rect(rect.x + 3, rect.y - 6, 12, 12), "vx": 300 * robot["facing"] + robot["vx"] / 2,
                  "vy": -260.0, "fuse": ITEMS["bomb"]["fuse"], "owner": robot, "age": 0.0})
    use_item(robot)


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
    robot["squash"] = [0.8, 1.22]  # se estira al saltar
    rect = robot["rect"]
    dust.emit(4, rect.x + rect.width / 2, rect.bottom)
    sounds["jump"].play()


def go(screen):
    global state, choice, page
    state, choice, page = screen, 0, 0


def turn_page(step):
    global page
    page = max(0, min(len(PAGES) - 1, page + step))


def move_choice(step):
    global choice
    choice = (choice + step) % len(MENUS[state])


def change_difficulty(step):
    global difficulty
    names = list(LEVELS)
    difficulty = names[(names.index(difficulty) + step) % len(names)]


def change_arena(step):
    global arena
    names = [*ARENAS, "Al azar"]
    arena = names[(names.index(arena) + step) % len(names)]
    if arena in ARENAS:
        set_arena(arena)  # el menú la enseña de fondo


def toggle_cutins():
    global cutins_on
    cutins_on = not cutins_on


def toggle_shake():
    global shake_on
    shake_on = not shake_on


def to_select():
    """Pantalla de elegir robot; la máquina elige al empezar la pelea."""
    go("select")
    ready[:] = [False] * len(PLAYERS)


def select_move(slot, step):
    if state == "select" and slot < players and not ready[slot]:
        picks[slot] = (picks[slot] + step) % len(ROBOTS)


def select_confirm(slot):
    if state != "select" or slot >= players:
        return
    ready[slot] = True
    if all(ready[:players]):
        for slot in range(players, len(PLAYERS)):  # la máquina elige otro robot al azar
            picks[slot] = random.choice([i for i in range(len(ROBOTS)) if i != picks[0]])
        new_game()


def toggle_items():
    global items_on
    items_on = not items_on


def confirm():
    """Enter, Espacio, A o Start: aceptar en la pantalla que se ve."""
    global players, state
    if state == "controls" and page < len(PAGES) - 1:
        turn_page(1)  # Enter o A pasan de página; en la última, vuelven al menú
        return
    if state in ("title", "controls"):
        go("menu")
        return
    option = MENUS[state][choice]
    if option in ("1 JUGADOR", "2 JUGADORES"):
        players = 1 if option == "1 JUGADOR" else 2
        to_select()
    elif option == "ELEGIR ROBOT":
        to_select()
    elif option == "TEMBLOR":
        toggle_shake()
    elif option == "PRESENTACIÓN":
        toggle_cutins()
    elif option == "DIFICULTAD":
        change_difficulty(1)
    elif option == "ARENA":
        change_arena(1)
    elif option == "OBJETOS":
        toggle_items()
    elif option == "CÓMO SE JUEGA":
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
    elif state in ("controls", "over", "select"):
        go("menu")
    else:
        px.quit()


def navigate(direction):
    """Flechas, WASD, cruceta o palanca en un menú."""
    if state == "select" and direction in ("left", "right"):
        select_move(0, -1 if direction == "left" else 1)
        return
    if state == "controls" and direction in ("left", "right"):
        turn_page(-1 if direction == "left" else 1)
        return
    if state not in MENUS:
        return
    if direction in ("up", "down"):
        move_choice(-1 if direction == "up" else 1)
    elif MENUS[state][choice] == "DIFICULTAD":
        change_difficulty(-1 if direction == "left" else 1)
    elif MENUS[state][choice] == "ARENA":
        change_arena(-1 if direction == "left" else 1)
    elif MENUS[state][choice] == "OBJETOS":
        toggle_items()
    elif MENUS[state][choice] == "TEMBLOR":
        toggle_shake()
    elif MENUS[state][choice] == "PRESENTACIÓN":
        toggle_cutins()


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
                for what in ("jump", "light", "strong", "power"):
                    if key == keys[what]:
                        action(number, what)
    elif state == "select" and players == 2 and key in ("left", "right", "k"):
        if key == "k":
            select_confirm(1)
        else:
            select_move(1, -1 if key == "left" else 1)
    elif state == "select" and key in ("g", "return", "space"):
        select_confirm(0)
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
    elif state == "select":
        slot = gamepad - 1
        if button in ("a", "start"):
            select_confirm(slot)
        elif button in ("b", "back"):
            back()
        elif button in ("dpleft", "dpright"):
            select_move(slot, -1 if button == "dpleft" else 1)
    elif button in ("a", "start"):
        confirm()
    elif button in ("b", "back"):
        back()
    elif button.startswith("dp"):
        navigate(button[2:])


def stick_menu():
    """La palanca también mueve por el menú: un paso cada vez que se inclina."""
    for pad in range(1, px.gamepad.get_count() + 1):
        for axis_name, negative, positive in (("lefty", "up", "down"), ("leftx", "left", "right")):
            value = px.gamepad.get_axis(axis_name, pad)
            before = sticks.get((pad, axis_name), 0.0)
            if abs(value) > 0.6 >= abs(before):
                if state == "select" and axis_name == "leftx":
                    select_move(pad - 1, 1 if value > 0 else -1)
                else:
                    navigate(positive if value > 0 else negative)
            sticks[(pad, axis_name)] = value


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
    # Va a por un objeto si no lleva ninguno y lo tiene más cerca que al rival.
    goal_x, goal_dy = dx, dy
    loose = [i for i in items if robot["item"] is None and i["rect"].top > 0]
    if loose:
        item = min(loose, key=lambda i: abs(i["rect"].x + 7 - center))
        item_dx = item["rect"].x + 7 - center
        if abs(item_dx) < abs(dx) or target["respawn"] > 0:
            goal_x, goal_dy = item_dx, item["rect"].bottom - rect.bottom
    elif target["respawn"] > 0:
        goal_x, goal_dy = WIDTH / 2 - center, 0  # espera en el centro a que pueda recibir golpes
    if abs(goal_x) > (6 if goal_x != dx else 30):
        brain["move"] = 1 if goal_x > 0 else -1
        on_floor = standing_on(robot, FLOOR)
        if on_floor and ((brain["move"] < 0 and rect.left < FLOOR.left + 8)
                         or (brain["move"] > 0 and rect.right > FLOOR.right - 8)):
            brain["move"] = 0  # no se tira por el borde detrás del rival
    vent, phase = vent_state()
    if phase is not None and robot["on_ground"]:
        x = ARENAS[arena_now]["vents"][vent] + VENT["width"] / 2
        if abs(center - x) < 26:
            brain["move"] = 1 if center >= x else -1  # se aparta del chorro que va a salir
    if brain["wait"] > 0 or robot["attack"] is not None:
        return
    if goal_dy < -40 and robot["on_ground"] and abs(goal_x) < 70:
        jump(robot)
        brain["wait"] = 0.4
        return
    if goal_dy > 40 and robot["on_ground"] and abs(goal_x) < 70:
        brain["down"] = True
        return
    if target["respawn"] > 0:
        return
    kind = robot["item"]["kind"] if robot["item"] else None
    level = LEVELS[difficulty]
    if kind == "laser":
        ready = abs(dy) < 14 and abs(dx) < 320
    elif kind == "bomb":
        ready = 50 < abs(dx) < 170 and abs(dy) < 40
    else:
        ready = abs(dx) <= 32 + (ITEMS["sword"]["reach"] if kind == "sword" else 0) and abs(dy) < 24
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
            brain["wait"] = random.uniform(*level["wait"])
            return
    if ready:
        robot["facing"] = 1 if dx > 0 else -1
        heavy = target["percent"] >= 80 and random.random() < 0.6 or random.random() < level["heavy"]
        action(robot["number"], "strong" if heavy else "light")
        brain["wait"] = random.uniform(*level["wait"])


# --- Simulación --------------------------------------------------------------


def update(dt):
    global freeze, trauma
    sparks.update(dt)
    dust.update(dt)
    glints.update(dt)
    for system in metal.values():
        system.update(dt)
    trauma = max(0.0, trauma - 1.6 * dt)  # baja también durante el parón
    follow(dt)
    if state != "fight":
        stick_menu()
        return
    update_effects(dt)
    if freeze > 0:
        freeze -= dt
        return
    update_arena(dt)
    for robot in robots:
        if robot["stocks"] > 0:
            if robot["cpu"] is not None:
                think(robot, dt)
            move(robot, dt)
    for robot in robots:
        if robot["stocks"] > 0:
            check_hits(robot)
            check_power(robot)
    update_items(dt)


def update_arena(dt):
    """El truco de la arena: el andamio que va y viene y los chorros de vapor."""
    global arena_time
    before = vent_state()[1]
    arena_time += dt
    data = ARENAS[arena_now]
    if "moving" in data:
        ledge = LEDGES[-1]
        moving = data["moving"]
        x = data["ledges"][-1][0] + moving["range"] * math.sin(2 * math.pi * arena_time / moving["period"])
        riders = [thing for thing in [*robots, *items, *bombs] if standing_on(thing, ledge)]
        for thing in riders:  # lo que está encima viaja con él
            thing["rect"].x += x - ledge.x
        ledge.x = x
    vent, phase = vent_state()
    if phase != "blast":
        return
    if before != "blast":
        sounds["whoosh"].play()
        add_trauma(0.3)
    x = data["vents"][vent]
    column = px.Rect(x, FLOOR.top - VENT["height"], VENT["width"], VENT["height"])
    cycle = int(arena_time // VENT["every"])
    for robot in robots:
        if (robot["stocks"] > 0 and robot["respawn"] == 0 and (cycle, robot["number"]) not in vent_hits
                and robot["rect"].overlaps(column)):
            vent_hits.add((cycle, robot["number"]))
            hurt(robot, VENT, 1, word="¡FSSSH!")


def vent_state():
    """Qué chorro toca y si avisa ("warn"), sopla ("blast") o nada (``None``)."""
    vents = ARENAS[arena_now].get("vents", [])
    if not vents:
        return None, None
    cycle, moment = divmod(arena_time, VENT["every"])
    left = VENT["every"] - moment
    phase = "blast" if left <= VENT["blast"] else "warn" if left <= VENT["blast"] + VENT["warn"] else None
    return int(cycle) % len(vents), phase


def follow(dt):
    """La cámara mira al punto medio de los robots y se acerca si están juntos."""
    target = (WIDTH / 2, HEIGHT / 2, 1.0)
    alive = [r["rect"] for r in robots if r["stocks"] > 0 and r["respawn"] == 0
             and -40 < r["rect"].x < WIDTH + 40 and -40 < r["rect"].y < HEIGHT + 40]
    if state in ("fight", "pause") and alive and shake_on:  # sin temblor, tampoco zoom
        left, right = min(r.x for r in alive), max(r.x + r.width for r in alive)
        top, bottom = min(r.y for r in alive), max(r.y + r.height for r in alive)
        zoom = min(ZOOM_MAX, WIDTH / (right - left + 360), HEIGHT / (bottom - top + 220))
        zoom = max(1.0, zoom)
        # Sin enseñar nada fuera de la pantalla: el centro no se acerca al borde.
        half_w, half_h = WIDTH / 2 / zoom, HEIGHT / 2 / zoom
        target = (min(WIDTH - half_w, max(half_w, (left + right) / 2)),
                  min(HEIGHT - half_h, max(half_h, (top + bottom) / 2 + 20)), zoom)
    ease = min(1.0, 3 * dt)  # se mueve con suavidad, sin tirones
    for key, value in zip(("x", "y", "zoom"), target):
        view[key] += (value - view[key]) * ease


def update_effects(dt):
    """La presentación del poder y las onomatopeyas, que siguen durante el parón."""
    global cutin
    if cutin is not None:
        cutin["time"] += dt
        if cutin["time"] >= CUTIN:
            cutin = None
    for word in popups[:]:
        word["time"] += dt
        if word["time"] >= 0.7:
            popups.remove(word)


def pop_word(text, x, y, big):
    """Una onomatopeya de cómic donde ha pasado algo."""
    popups.append({"text": text, "x": x + random.uniform(-6, 6), "y": y, "time": 0.0, "big": big})


def pitched(path, pitch):
    source = px.audio.new_source(path)
    source.set_pitch(pitch)
    return source


def play_at(name, x):
    """Un golpe con uno de sus tonos, que suena más del lado de la pantalla donde ocurre."""
    source = random.choice(blows[name])
    source.set_pan(max(-0.8, min(0.8, x / WIDTH * 2 - 1)))
    source.play()


def rumble(robot, strength, duration):
    """Hace vibrar el mando de quien lo maneja; la máquina no tiene mando."""
    if robot["number"] < players:
        px.gamepad.vibrate(strength, duration, robot["number"] + 1)


def add_trauma(amount):
    """Temblor de pantalla: los golpes suman energía; se ve como energía²."""
    global trauma
    if shake_on:
        trauma = min(1.0, trauma + amount)


def attack_length(attack):
    data = attack["data"]
    return data["startup"] + data["active"] + data["recovery"]


def move(robot, dt):
    number = robot["number"]
    for timer in ("hitstun", "drop", "respawn", "cool", "flash"):
        robot[timer] = max(0.0, robot[timer] - dt)
    squash = robot["squash"]
    for i in (0, 1):  # vuelve a su forma poco a poco
        squash[i] += (1.0 - squash[i]) * min(1.0, 14 * dt)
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
    falling = robot["vy"]
    rect.y += robot["vy"] * dt
    was_on_ground = robot["on_ground"]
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
    if robot["on_ground"] and not was_on_ground and falling > 250:
        robot["squash"] = [1.25, 0.78]  # se aplasta al caer
        dust.emit(6, rect.x + rect.width / 2, rect.bottom)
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
    hurt(target, attack["data"], attacker["facing"], heavy=attack["kind"] == "strong")


def hurt(target, data, direction, heavy=False, word=None):
    """Sube el porcentaje y lanza al robot; más lejos cuanto más alto.

    ``word`` es la onomatopeya; ``None`` elige una según el golpe y ``""``
    no pone ninguna (cuando quien golpea ya puso la suya).
    """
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
    target["flash"] = 0.1
    freeze = max(freeze, data["stop"])
    rect = target["rect"]
    x = rect.x + rect.width / 2 - 6 * direction  # el lado por el que llega el golpe
    metal[1 if direction >= 0 else -1].emit(14 + 3 * data["damage"], x, rect.y + 12)
    if word is None:
        word = random.choice(WORDS["strong" if heavy else "light"])
    if word:
        pop_word(word, x, rect.y - 4, heavy)
    glints.emit(2 if not heavy else 4, x, rect.y + 12)
    if heavy:
        add_trauma(0.5)
        play_at("smash", x)
        rumble(target, 0.6, 0.2)
    else:
        add_trauma(0.2)
        play_at("punch", x)


# --- Poderes -----------------------------------------------------------------


def use_power(robot):
    """El botón de poder: cada robot tiene el suyo y luego tiene que recargar."""
    if robot["cool"] > 0 or robot["attack"] is not None:
        return
    name = stats(robot)["power"]
    robot["power"] = {"name": name, "time": 0.0, "hit": set()}
    robot["cool"] = POWERS[name]["cooldown"]
    rect = robot["rect"]
    if name == "pound" and robot["on_ground"]:
        robot["vy"] = -POWERS["pound"]["hop"]  # salta y luego cae en picado
        robot["on_ground"] = False
    elif name == "spin":
        robot["jumps"] = 0
    if name == "shock":
        sounds["zap"].play()
    else:
        sounds["whoosh"].play()
    sparks.emit(8, rect.x + rect.width / 2, rect.y + 14)
    if cutins_on:
        start_cutin(robot)


def start_cutin(robot):
    """El titán sale en grande con el nombre de su poder y una frase; el juego para un momento."""
    global cutin, freeze
    cutin = {"robot": robot, "time": 0.0, "phrase": random.choice(PHRASES[stats(robot)["id"]])}
    freeze = max(freeze, CUTIN_STOP)
    add_trauma(0.25)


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
                    hurt(target, data, 1 if dx >= 0 else -1, heavy=True, word="")
            dust.emit(24, center, rect.bottom)
            pop_word("¡CATAPLUM!", center, rect.bottom - 40, True)
            sparks.emit(12, center, rect.bottom)
            add_trauma(0.6)
            sounds["boom"].play()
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
                hurt(target, data, direction, heavy=power["name"] == "shock",
                     word={"dash": "¡ZOOM!", "shock": "¡BZZZT!", "spin": "¡FIUUU!"}[power["name"]])
    if power["time"] >= data["time"]:
        robot["power"] = None
        if power["name"] == "dash":  # frena al acabar; si no, se pasaría del borde
            robot["vx"] = robot["facing"] * stats(robot)["run"] * 0.4


def rivals_of(robot):
    return [r for r in robots if r is not robot and r["stocks"] > 0 and r["respawn"] == 0]


# --- Objetos -----------------------------------------------------------------


def update_items(dt):
    """Caen objetos, se cogen, vuelan los rayos y explotan las bombas."""
    global item_timer
    if items_on:
        item_timer -= dt
        if item_timer <= 0 and len(items) < 2:
            item_timer = random.uniform(*ITEM_EVERY)
            kind = random.choice(list(ITEMS))
            items.append({"kind": kind, "rect": px.Rect(random.uniform(FLOOR.left + 20, FLOOR.right - 34), -20, 14, 14),
                          "vy": 0.0, "life": ITEM_LIFE})
    for item in items[:]:
        item["life"] -= dt
        fall(item, dt)
        taker = next((r for r in robots if r["stocks"] > 0 and r["item"] is None and r["hitstun"] == 0
                      and r["rect"].overlaps(item["rect"])), None)
        if taker is not None:
            taker["item"] = {"kind": item["kind"], "uses": ITEMS[item["kind"]]["uses"]}
            sounds["pickup"].play()
        if taker is not None or item["life"] <= 0 or item["rect"].top > HEIGHT:
            items.remove(item)
    for shot in shots[:]:
        shot["rect"].x += shot["vx"] * dt
        target = next((r for r in robots if r is not shot["owner"] and r["stocks"] > 0 and r["respawn"] == 0
                       and r["rect"].overlaps(shot["rect"])), None)
        if target is not None:
            hurt(target, shot["data"], 1 if shot["vx"] > 0 else -1, word="¡ZIUM!")
        if target is not None or shot["rect"].overlaps(FLOOR) or not shot["rect"].overlaps(BLAST):
            shots.remove(shot)
    for bomb in bombs[:]:
        bomb["fuse"] -= dt
        bomb["age"] += dt
        bomb["vx"] *= math.exp(-0.5 * dt)
        bomb["rect"].x += bomb["vx"] * dt
        landed = fall(bomb, dt)
        touched = any(r["stocks"] > 0 and r["rect"].overlaps(bomb["rect"])
                      and (r is not bomb["owner"] or bomb["age"] > 0.3) for r in robots)
        if bomb["fuse"] <= 0 or touched or landed:
            explode(bomb)
        elif bomb["rect"].top > HEIGHT:
            bombs.remove(bomb)


def fall(thing, dt):
    """Gravedad para objetos y bombas; ``True`` si acaba de tocar una plataforma."""
    rect = thing["rect"]
    previous_bottom = rect.bottom
    thing["vy"] = min(thing["vy"] + GRAVITY * dt, MAX_FALL)
    rect.y += thing["vy"] * dt
    for platform in [FLOOR, *LEDGES]:
        if (previous_bottom <= platform.top + 0.5 and rect.bottom >= platform.top
                and rect.right > platform.left and rect.left < platform.right):
            rect.y = platform.top - rect.height
            hit = thing["vy"] > 0
            thing["vy"] = 0.0
            return hit
    return False


def explode(bomb):
    bombs.remove(bomb)
    data = ITEMS["bomb"]
    cx, cy = bomb["rect"].x + 6, bomb["rect"].y + 6
    for robot in robots:
        rect = robot["rect"]
        dx = rect.x + rect.width / 2 - cx
        if robot["stocks"] > 0 and robot["respawn"] == 0 and math.hypot(dx, rect.y + 14 - cy) < data["radius"]:
            hurt(robot, data, 1 if dx >= 0 else -1, heavy=True, word="")
    sparks.emit(60, cx, cy)
    pop_word("¡KABOOM!", cx, cy - 20, True)
    add_trauma(0.8)
    sounds["boom"].play()


def lose_stock(robot):
    global winner
    robot["stocks"] -= 1
    sounds["ko"].play()
    add_trauma(0.7)
    rumble(robot, 1.0, 0.45)
    rect = robot["rect"]
    sparks.emit(40, max(8, min(WIDTH - 8, rect.x)), max(8, min(HEIGHT - 8, rect.y)))
    if robot["stocks"] > 0:
        spawn(robot)  # el objeto que llevaba se pierde
        return
    robot.update(attack=None, item=None)
    alive = [r for r in robots if r["stocks"] > 0]
    if len(alive) <= 1:
        go("over")  # el menú del final empieza en «REVANCHA»
        winner = alive[0]["number"] if alive else None
        sounds["win"].play()


# --- Dibujo ------------------------------------------------------------------


def draw():
    px.graphics.push()
    if view["zoom"] > 1.001:  # la cámara (desde PyPex 0.10): todo el escenario se acerca
        px.graphics.translate(WIDTH / 2, HEIGHT / 2)
        px.graphics.scale(view["zoom"])
        px.graphics.translate(-view["x"], -view["y"])
    draw_background()
    if trauma > 0:
        # Senos a ritmos distintos: un vaivén suave, no un salto al azar cada fotograma.
        strength = 10 * trauma * trauma
        moment = px.timer.get_time() * 30
        px.graphics.translate(strength * math.sin(moment * 1.7), strength * math.sin(moment * 2.3))
    draw_stage()
    fighting = state in ("fight", "pause", "over")
    if fighting:
        draw_items()
        for robot in robots:
            draw_robot(robot)
    elif state == "title":
        for i in range(len(ROBOTS)):  # los cuatro titanes, frente a frente
            px.graphics.set_color(1, 1, 1)
            px.graphics.draw(images[i], 176 + 76 * i, FLOOR.top - 64, quad=quads[0], flip_x=i >= 2, scale_x=2)
    px.graphics.draw(dust)
    px.graphics.set_blend_mode("add")  # chispas que brillan sobre cualquier fondo
    px.graphics.draw(sparks)
    for system in metal.values():
        px.graphics.draw(system)
    px.graphics.draw(glints)
    px.graphics.set_blend_mode("alpha")
    if fighting:
        draw_popups()
    px.graphics.pop()
    if fighting:
        draw_hud()
        if state == "fight" and arena_time < 1.5:  # el nombre de la arena al empezar
            px.graphics.set_color(1, 0.82, 0.3, min(1.0, 3 * (1.5 - arena_time)))
            centered(arena_now.upper(), 24, big_font)
        if cutin is not None:
            draw_cutin()
    {"title": draw_title, "menu": draw_menu, "controls": draw_controls, "select": draw_select,
     "pause": draw_pause, "over": draw_over}.get(state, lambda: None)()


def draw_background():
    {"Desguace": draw_junkyard, "Azotea": draw_rooftop, "Fundición": draw_foundry}[arena_now]()


def draw_junkyard():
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


def draw_rooftop():
    """Una azotea en la ciudad: edificios con ventanas encendidas y una antena."""
    px.graphics.set_color(0.85, 0.88, 1)
    for x, y in ((40, 24), (130, 60), (230, 18), (330, 44), (450, 28), (520, 70), (610, 40)):
        px.graphics.rectangle("fill", x, y, 1, 1)
    px.graphics.set_color(0.95, 0.95, 0.88)
    px.graphics.circle("fill", 90, 70, 16)  # luna llena
    for i, (x, width, height) in enumerate(((0, 70, 170), (60, 60, 230), (125, 90, 140), (220, 70, 200),
                                            (300, 100, 160), (410, 60, 250), (475, 85, 180), (565, 75, 215))):
        px.graphics.set_color(0.09, 0.11, 0.2)
        px.graphics.rectangle("fill", x, HEIGHT - height, width, height)
        px.graphics.set_color(0.95, 0.8, 0.35, 0.7)
        for wx in range(x + 6, x + width - 6, 12):
            for wy in range(HEIGHT - height + 10, HEIGHT - 10, 16):
                if (wx * 7 + wy * 3 + i) % 5 == 0:  # unas ventanas sí y otras no, siempre las mismas
                    px.graphics.rectangle("fill", wx, wy, 4, 6)
    px.graphics.set_color(0.2, 0.22, 0.3)
    px.graphics.rectangle("fill", 437, HEIGHT - 300, 2, 50)  # antena
    if int(px.timer.get_time() * 1.5) % 2:
        px.graphics.set_color(1, 0.2, 0.2)
        px.graphics.circle("fill", 438, HEIGHT - 300, 2)


def draw_foundry():
    """Una fundición: chimeneas, humo y el resplandor del metal fundido abajo."""
    now = px.timer.get_time()
    px.graphics.set_color(0.2, 0.08, 0.07)
    for x, width, height in ((20, 30, 230), (90, 26, 190), (520, 34, 250), (590, 24, 200)):
        px.graphics.rectangle("fill", x, HEIGHT - height, width, height)  # chimeneas
        for k in range(2):  # humo que sube y se deshace
            rise = (now * 10 + 60 * k) % 120
            px.graphics.set_color(0.24, 0.13, 0.12, 1 - rise / 120)
            px.graphics.circle("fill", x + width / 2 + 5 * math.sin(now + k), HEIGHT - height - 6 - rise, 5 + rise / 15)
        px.graphics.set_color(0.2, 0.08, 0.07)
    px.graphics.set_blend_mode("add")
    for k in range(3):  # resplandor naranja desde abajo
        px.graphics.set_color(0.07, 0.025, 0.0)
        px.graphics.rectangle("fill", 0, HEIGHT - 20 - 20 * k, WIDTH, 20 + 20 * k)
    px.graphics.set_color(1, 0.55, 0.15)
    for k in range(12):  # chispas que suben
        y = HEIGHT - (now * 40 + 53 * k) % 260
        px.graphics.rectangle("fill", (97 * k + 13 * math.sin(now + k)) % WIDTH, y, 1, 1)
    px.graphics.set_blend_mode("alpha")


def draw_stage():
    data = ARENAS[arena_now]
    top, body = data["ground"]
    px.graphics.set_color(*top)
    px.graphics.rectangle("fill", FLOOR.x, FLOOR.y, FLOOR.width, FLOOR.height)
    px.graphics.set_color(*body)
    px.graphics.rectangle("fill", FLOOR.x, FLOOR.y + 8, FLOOR.width, FLOOR.height - 8)
    if arena_now == "Desguace":
        for x in range(int(FLOOR.x), int(FLOOR.right) - 10, 20):  # franjas de aviso
            px.graphics.set_color(0.95, 0.75, 0.15) if (x // 20) % 2 else px.graphics.set_color(0.15, 0.15, 0.18)
            px.graphics.rectangle("fill", x, FLOOR.y, 20, 4)
    elif arena_now == "Azotea":
        px.graphics.set_color(0.7, 0.72, 0.78)
        px.graphics.rectangle("fill", FLOOR.x, FLOOR.y, FLOOR.width, 3)  # el borde del muro
        for x in (FLOOR.left + 4, FLOOR.right - 8):  # luces de aviso en las esquinas
            px.graphics.set_color(1, 0.25, 0.2) if int(px.timer.get_time() * 2) % 2 else px.graphics.set_color(0.4, 0.1, 0.1)
            px.graphics.rectangle("fill", x, FLOOR.y - 3, 4, 3)
    else:
        px.graphics.set_color(0.95, 0.45, 0.1)
        px.graphics.rectangle("fill", FLOOR.x, FLOOR.y, FLOOR.width, 2)  # el borde caliente
        draw_vents()
    px.graphics.set_color(body[0] * 0.7, body[1] * 0.7, body[2] * 0.7)
    for x in range(int(FLOOR.x) + 10, int(FLOOR.right), 40):
        px.graphics.circle("fill", x, FLOOR.y + 17, 2)
    for ledge in LEDGES:
        if "moving" in data and ledge is LEDGES[-1]:
            px.graphics.set_color(0.3, 0.32, 0.38)  # el andamio cuelga de dos cables
            px.graphics.line(ledge.x + 4, 0, ledge.x + 4, ledge.y)
            px.graphics.line(ledge.right - 4, 0, ledge.right - 4, ledge.y)
        px.graphics.set_color(*data["ledge"])
        px.graphics.rectangle("fill", ledge.x, ledge.y, ledge.width, ledge.height)
        px.graphics.set_color(*body)
        px.graphics.rectangle("fill", ledge.x, ledge.y + ledge.height - 2, ledge.width, 2)


def draw_vents():
    """Las rejillas de los chorros; la que va a soplar brilla y luego echa vapor."""
    vent, phase = vent_state()
    for i, x in enumerate(ARENAS[arena_now]["vents"]):
        px.graphics.set_color(0.1, 0.07, 0.07)
        px.graphics.rectangle("fill", x, FLOOR.y, VENT["width"], 5)
        px.graphics.set_color(0.35, 0.25, 0.22)
        for k in range(4, VENT["width"], 5):
            px.graphics.rectangle("fill", x + k, FLOOR.y + 1, 2, 3)
        if i != vent or phase is None:
            continue
        px.graphics.set_blend_mode("add")
        if phase == "warn":  # aviso: brilla cada vez más deprisa
            pulse = 0.5 + 0.5 * math.sin(px.timer.get_time() * 18)
            px.graphics.set_color(0.6 * pulse, 0.25 * pulse, 0.05)
            px.graphics.rectangle("fill", x - 2, FLOOR.y - 6, VENT["width"] + 4, 8)
        else:  # el chorro: nubes de vapor que suben y se abren
            center = x + VENT["width"] / 2
            for k in range(9):
                rise = (arena_time * 260 + 14 * k) % VENT["height"]
                px.graphics.set_color(0.22, 0.17, 0.14)
                px.graphics.circle("fill", center + 3 * math.sin(rise / 9 + k), FLOOR.top - rise, 6 + rise / 14)
        px.graphics.set_blend_mode("alpha")


def outlined(text, x, y, width, text_font, color, align="center", alpha=1.0):
    """Texto de cómic: contorno oscuro de 2 píxeles y relleno de color."""
    px.graphics.set_font(text_font)
    px.graphics.set_color(0.12, 0.04, 0.1, alpha)
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-2, -2), (2, -2), (-2, 2), (2, 2)):
        px.graphics.printf(text, x + dx, y + dy, width, align)
    px.graphics.set_color(*color, alpha)
    px.graphics.printf(text, x, y, width, align)


def draw_popups():
    """Las onomatopeyas suben un poco y se apagan; al salir, dan un saltito."""
    for word in popups:
        t = word["time"]
        alpha = 1.0 if t < 0.5 else max(0.0, (0.7 - t) / 0.2)
        jump = -4 if t < 0.06 else 0
        text_font = pop_big_font if word["big"] else pop_font
        color = (1, 0.72, 0.15) if word["big"] else (1, 0.96, 0.6)
        outlined(word["text"], word["x"] - 100, word["y"] - 22 * t + jump - 16, 200, text_font, color, alpha=alpha)


def draw_cutin():
    """La presentación del poder: una franja cruza la pantalla con el titán en grande."""
    t = cutin["time"]
    robot = cutin["robot"]
    data = stats(robot)
    color = data["color"]
    side = 1 if robot["number"] == 0 else -1  # entra por el lado de su jugador
    arrive = 1 - (1 - min(1.0, t / 0.15)) ** 3  # entra rápido y frena
    leave = max(0.0, (t - (CUTIN - 0.15)) / 0.15) ** 2  # sale acelerando
    offset = (arrive - 1) * WIDTH * side + leave * WIDTH * side
    y, height = 118, 92
    px.graphics.set_color(0, 0, 0, 0.4 * (1 - leave))
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    px.graphics.set_color(0.04, 0.03, 0.07, 0.94)
    px.graphics.rectangle("fill", offset, y, WIDTH, height)
    px.graphics.set_color(*color)
    px.graphics.rectangle("fill", offset, y, WIDTH, 4)
    px.graphics.rectangle("fill", offset, y + height - 4, WIDTH, 4)
    px.graphics.set_blend_mode("add")
    for k in range(10):  # líneas de velocidad
        px.graphics.set_color(color[0] * 0.35, color[1] * 0.35, color[2] * 0.35)
        lx = (k * 97 + t * 900 * side) % (WIDTH + 120) - 60
        px.graphics.rectangle("fill", offset + lx, y + 9 + 8 * k, 40 + 20 * (k % 3), 1)
    px.graphics.set_blend_mode("alpha")
    # El titán, cuatro veces más grande y en pose de poder: la cabeza asoma por encima.
    x = offset + (40 if side > 0 else WIDTH - 40 - 128)
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images[robot["kind"]], x, y + height - 120, quad=quads[3], flip_x=side < 0,
                     scale_x=4, scale_y=4)
    title = "¡" + data["power_name"].split(":")[0].upper() + "!"
    text_x, align = (offset + 190, "left") if side > 0 else (offset + 30, "right")
    outlined(title, text_x, y + 10, WIDTH - 220, title_font, (1, 0.82, 0.3), align)
    outlined(f"{data['name']}: «{cutin['phrase']}»", text_x, y + 60, WIDTH - 220, pop_font, color, align)


def draw_robot(robot):
    if robot["stocks"] == 0 or (robot["respawn"] > 0 and int(robot["respawn"] * 12) % 2):
        return  # parpadea al volver
    attack = robot["attack"]
    power = robot["power"]
    frame = 0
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
    flip = robot["facing"] < 0
    center = rect.x + rect.width / 2
    if power is not None:
        draw_power(robot, power, center)
    # El dibujo mide 32×32, con el cuerpo centrado en la columna 16 y el suelo
    # abajo: se dibuja desde ese punto para aplastarlo y estirarlo sin que flote.
    sx, sy = robot["squash"]
    image = images[robot["kind"]]
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(image, center, rect.bottom, quad=quads[frame], flip_x=flip,
                     scale_x=sx, scale_y=sy, origin_x=16, origin_y=32)
    if robot["flash"] > 0:  # destello al recibir un golpe: el mismo dibujo, sumado
        px.graphics.set_blend_mode("add")
        px.graphics.draw(image, center, rect.bottom, quad=quads[frame], flip_x=flip,
                         scale_x=sx, scale_y=sy, origin_x=16, origin_y=32)
        px.graphics.set_blend_mode("alpha")
    draw_held(robot, frame)
    if attack is not None and attack["kind"] == "strong" and frame == 0:
        px.graphics.set_color(1, 1, 0.6, 0.6)  # cargando el golpe fuerte
        px.graphics.circle("line", center, rect.y + 14, 18 - 40 * attack["time"])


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
        grow = max(0.05, min(1.0, power["time"] / data["startup"]))  # nunca radio 0: aún no ha empezado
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


def draw_held(robot, frame):
    """El objeto en la mano; la espada avanza al golpear."""
    item = robot["item"]
    if item is None:
        return
    rect = robot["rect"]
    flip = robot["facing"] < 0
    image = item_images[item["kind"]]
    if item["kind"] == "bomb":
        x, y = rect.x + 3, rect.y - 10  # sobre la cabeza
    else:
        reach = 8 if frame else 0
        x = rect.right - 4 + reach if not flip else rect.left + 4 - reach - image.width
        y = rect.y + 10
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(image, x, y, flip_x=flip)


def draw_items():
    px.graphics.set_blend_mode("add")
    for item in items:  # un brillo para que se vean
        px.graphics.set_color(0.35, 0.3, 0.1)
        px.graphics.circle("fill", item["rect"].x + 7, item["rect"].y + 7, 11)
    for bomb in bombs:
        px.graphics.set_color(0.45, 0.18, 0.05)
        px.graphics.circle("fill", bomb["rect"].x + 6, bomb["rect"].y + 6, 10)
    for shot in shots:
        px.graphics.set_color(0.3, 1, 0.35)
        px.graphics.rectangle("fill", shot["rect"].x, shot["rect"].y, shot["rect"].width, shot["rect"].height)
    px.graphics.set_blend_mode("alpha")
    px.graphics.set_color(1, 1, 1)
    for item in items:
        if item["life"] > 2 or int(item["life"] * 10) % 2:  # parpadea antes de desaparecer
            image = item_images[item["kind"]]
            px.graphics.draw(image, item["rect"].x + 7 - image.width / 2, item["rect"].y + 7 - image.height / 2)
    for bomb in bombs:
        px.graphics.draw(item_images["bomb"], bomb["rect"].x, bomb["rect"].y)
        if int(bomb["fuse"] * 8) % 2:
            px.graphics.set_color(1, 0.4, 0.1)
            px.graphics.circle("fill", bomb["rect"].x + 10, bomb["rect"].y, 2)
            px.graphics.set_color(1, 1, 1)


def percent_color(percent):
    """Blanco a cero; cada vez más rojo cuanto más daño."""
    heat = min(percent / 150, 1)
    return 1, 1 - 0.75 * heat, 1 - 0.8 * heat


def name(number):
    robot = ROBOTS[picks[number]]["name"]
    return f"{robot} (máquina)" if number >= players else robot


def draw_hud():
    """Una tarjeta por jugador abajo: retrato, nombre, vidas, objeto, % y poder."""
    for robot in robots:
        draw_card(robot, WIDTH / 2 - 214 + 228 * robot["number"], 300)


def draw_card(robot, x, y):
    data = stats(robot)
    color = data["color"]
    width, height = 200, 54
    px.graphics.set_color(0.04, 0.03, 0.07, 0.8)  # fondo oscuro: el texto se lee sobre cualquier arena
    px.graphics.rectangle("fill", x, y, width, height)
    px.graphics.set_color(*color)
    px.graphics.rectangle("fill", x, y, width, 2)
    # Retrato: el mismo dibujo del robot, también cuando le dan.
    px.graphics.set_color(0.12, 0.11, 0.17)
    px.graphics.rectangle("fill", x + 5, y + 7, 34, 34)
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images[robot["kind"]], x + 6, y + 8, quad=quads[4 if robot["hitstun"] > 0 else 0])
    # Quién es: «J1», «J2» o «CPU», y su nombre.
    tag = "CPU" if robot["cpu"] is not None else f"J{robot['number'] + 1}"
    px.graphics.set_color(*color)
    px.graphics.set_font(small_font)
    tag_width = small_font.measure(tag)[0] + 6
    px.graphics.rectangle("fill", x + 44, y + 6, tag_width, 12)
    px.graphics.set_color(0.05, 0.04, 0.08)
    px.graphics.print(tag, x + 47, y + 6)
    px.graphics.set_color(*color)
    px.graphics.set_font(font)
    px.graphics.print(data["name"], x + 48 + tag_width, y + 3)
    # Vidas y objeto.
    for life in range(STOCKS):
        px.graphics.set_color(*color) if life < robot["stocks"] else px.graphics.set_color(0.25, 0.24, 0.3)
        px.graphics.circle("fill", x + 49 + 12 * life, y + 28, 4)
    if robot["item"] is not None:
        px.graphics.set_color(1, 1, 1)
        image = item_images[robot["item"]["kind"]]
        px.graphics.draw(image, x + 86, y + 28 - image.height / 2)
        if robot["item"]["uses"] > 1:
            px.graphics.set_font(small_font)
            px.graphics.print(f"x{robot['item']['uses']}", x + 88 + image.width, y + 22)
    # Porcentaje grande, con sombra; tiembla un instante al recibir un golpe.
    jolt = 2 * math.sin(robot["flash"] * 120) if robot["flash"] > 0 else 0
    px.graphics.set_font(big_font)
    px.graphics.set_color(0, 0, 0, 0.8)
    px.graphics.printf(f"{robot['percent']}%", x + 2 + jolt, y + 4, width - 8, "right")
    px.graphics.set_color(*percent_color(robot["percent"]))
    px.graphics.printf(f"{robot['percent']}%", x + jolt, y + 2, width - 8, "right")
    # Poder: barra de recarga y, cuando está listo, la palabra (no solo el color).
    full = 1 - robot["cool"] / POWERS[data["power"]]["cooldown"]
    ready = full >= 1
    if ready and int(px.timer.get_time() * 4) % 2:
        px.graphics.set_color(1, 1, 1)
    else:
        px.graphics.set_color(*color) if ready else px.graphics.set_color(0.6, 0.6, 0.66)
    px.graphics.set_font(small_font)
    px.graphics.print("¡PODER LISTO!" if ready else "PODER", x + 44, y + 38)
    bar_x = x + 120
    px.graphics.set_color(0.2, 0.2, 0.26)
    px.graphics.rectangle("fill", bar_x, y + 42, width - 128, 6)
    px.graphics.set_color(*color) if ready else px.graphics.set_color(0.55, 0.55, 0.6)
    px.graphics.rectangle("fill", bar_x, y + 42, (width - 128) * full, 6)


def centered(text, y, size_font):
    px.graphics.set_font(size_font)
    px.graphics.printf(text, 0, y, WIDTH, "center")


def panel(y, height):
    px.graphics.set_color(0.05, 0.04, 0.08, 0.92)
    px.graphics.rectangle("fill", 40, y, WIDTH - 80, height)


def draw_logo(y):
    px.graphics.set_color(0.95, 0.35, 0.15)
    centered("NOCHE DE TITANES", y + 2, title_font)  # sombra
    px.graphics.set_color(1, 0.82, 0.3)
    centered("NOCHE DE TITANES", y, title_font)


# Lo que hace cada opción, debajo del menú.
HELP = {
    "1 JUGADOR": "Tú contra la máquina.",
    "2 JUGADORES": "Dos personas en el mismo PC, con teclado o mando.",
    "DIFICULTAD": "Lo rápido que reacciona la máquina.",
    "ARENA": "Dónde se pelea. Cada arena tiene su truco.",
    "OBJETOS": "Espadas, pistolas láser y bombas que caen del cielo.",
    "TEMBLOR": "Quita el temblor y el zoom de la cámara si te marean.",
    "PRESENTACIÓN": "El titán sale en grande al usar su poder (el juego para medio segundo).",
    "CÓMO SE JUEGA": "Objetivo, controles, titanes, objetos y arenas.",
    "SALIR": "Cerrar el juego.",
    "SEGUIR": "Volver a la pelea.",
    "REVANCHA": "Otra pelea con los mismos titanes.",
    "ELEGIR ROBOT": "Cambiar de titán.",
    "MENÚ PRINCIPAL": "Volver al menú.",
}


def option_value(option):
    """El valor de una opción que se cambia con izquierda y derecha, o ``None``."""
    return {"DIFICULTAD": difficulty, "ARENA": arena, "OBJETOS": "Sí" if items_on else "No",
            "TEMBLOR": "Sí" if shake_on else "No", "PRESENTACIÓN": "Sí" if cutins_on else "No"}.get(option)


def draw_options(screen, y, left=190, right=450):
    """Una fila por opción; la elegida, con franja y flechas si su valor cambia."""
    for i, option in enumerate(MENUS[screen]):
        row = y + 22 * i
        value = option_value(option)
        label = {"TEMBLOR": "TEMBLOR DE PANTALLA", "PRESENTACIÓN": "PRESENTACIÓN DEL PODER"}.get(option, option)
        focused = i == choice
        if focused:
            px.graphics.set_color(1, 0.82, 0.3, 0.16)
            px.graphics.rectangle("fill", left - 12, row - 2, right - left + 24, 20)
            px.graphics.set_color(1, 0.82, 0.3)
            px.graphics.rectangle("fill", left - 12, row - 2, 3, 20)
        else:
            px.graphics.set_color(0.72, 0.72, 0.78)
        px.graphics.set_font(font)
        if value is None:
            px.graphics.printf(label, left, row, right - left, "center")
        else:
            px.graphics.print(label, left, row)
            px.graphics.printf(f"< {value} >" if focused else value, left, row, right - left, "right")
    px.graphics.set_color(0.8, 0.8, 0.86)
    centered(HELP[MENUS[screen][choice]], y + 22 * len(MENUS[screen]) + 4, font)


def keycap(label, x, y):
    """Una tecla o botón dibujado; devuelve su ancho."""
    width = max(14, small_font.measure(label)[0] + 8)
    px.graphics.set_color(0.2, 0.2, 0.27)
    px.graphics.rectangle("fill", x, y, width, 14)
    px.graphics.set_color(0.1, 0.1, 0.14)
    px.graphics.rectangle("fill", x, y + 12, width, 2)
    px.graphics.set_color(0.55, 0.56, 0.64)
    px.graphics.rectangle("line", x, y, width, 14)
    px.graphics.set_color(1, 1, 1)
    if label in "↑↓←→":  # la fuente no trae flechas: un triángulo de píxeles
        cx, cy = x + width // 2, y + 6
        for k in range(3):
            if label in "↑↓":
                row = cy - 1 + k if label == "↑" else cy + 1 - k
                px.graphics.rectangle("fill", cx - k, row, 2 * k + 1, 1)
            else:
                column = cx - 1 + k if label == "←" else cx + 1 - k
                px.graphics.rectangle("fill", column, cy - k, 1, 2 * k + 1)
        return width
    px.graphics.set_font(small_font)
    px.graphics.printf(label, x, y + 1, width, "center")
    return width


def prompts(items, y):
    """Indicaciones centradas: teclas y botones seguidos de lo que hacen."""
    def width_of(keys, text):
        return sum(max(14, small_font.measure(k)[0] + 8) + 3 for k in keys) + small_font.measure(text)[0] + 14

    x = (WIDTH - sum(width_of(keys, text) for keys, text in items)) / 2
    for keys, text in items:
        for key in keys:
            x += keycap(key, x, y) + 3
        px.graphics.set_color(0.78, 0.78, 0.84)
        px.graphics.set_font(small_font)
        px.graphics.print(text, x + 1, y + 1)
        x += small_font.measure(text)[0] + 14


MENU_PROMPTS = [(["↑", "↓"], "elegir"), (["←", "→"], "cambiar"), (["Enter", "A"], "aceptar"), (["Esc", "B"], "volver")]


def draw_title():
    panel(35, 100)
    draw_logo(48)
    px.graphics.set_color(0.8, 0.8, 0.86)
    centered("Robots de chatarra se pelean en el desguace", 105, font)
    if int(px.timer.get_time() * 2) % 2 == 0:  # parpadea
        prompts([(["Enter", "Start"], "empezar")], 306)


def draw_menu():
    panel(14, 292)
    draw_logo(22)
    draw_options("menu", 78)
    prompts(MENU_PROMPTS, 332)


def draw_controls():
    """«Cómo se juega», en páginas que se pasan con izquierda y derecha."""
    panel(10, 318)
    title, draw_page = PAGES[page]
    px.graphics.set_color(1, 0.82, 0.3)
    centered(title, 16, big_font)
    draw_page()
    for i in range(len(PAGES)):  # puntos: en qué página estás
        px.graphics.set_color(1, 0.82, 0.3) if i == page else px.graphics.set_color(0.35, 0.35, 0.42)
        px.graphics.circle("fill", WIDTH / 2 - 9 * (len(PAGES) - 1) + 18 * i, 316, 3)
    prompts([(["←", "→"], "página"), (["Enter", "A"], "siguiente" if page < len(PAGES) - 1 else "menú"),
             (["Esc", "B"], "volver")], 338)


def text_lines(lines, x, y, width=WIDTH - 2 * 70):
    px.graphics.set_font(font)
    for i, line in enumerate(lines):
        px.graphics.printf(line, x, y + 22 * i, width, "left")


def page_goal():
    px.graphics.set_color(1, 1, 1)
    text_lines(["Saca a tu rival de la pantalla. Quien sale pierde una vida;",
                "gana el último robot con vidas."], 70, 60)
    for i, percent in enumerate((0, 50, 100, 150)):  # el % se calienta
        px.graphics.set_color(*percent_color(percent))
        px.graphics.set_font(big_font)
        px.graphics.printf(f"{percent}%", 110 + 110 * i, 116, 90, "center")
    px.graphics.set_color(0.85, 0.85, 0.9)
    text_lines(["Cada golpe sube su porcentaje. Cuanto más alto, más lejos vuela:",
                "el golpe fuerte saca de la pantalla a partir de un 100 % o más.",
                "Si te lanzan, vuelve con el doble salto o con tu poder.",
                "Al volver parpadeas un momento: no te pueden golpear."], 70, 172)


def page_controls():
    rows = [("Moverse", ["A", "D"], ["←", "→"], ["Palanca"]), ("Saltar (2 veces)", ["W"], ["↑"], ["A"]),
            ("Bajar de una fina", ["S"], ["↓"], ["↓"]), ("Golpe", ["G"], ["K"], ["X"]),
            ("Golpe fuerte", ["H"], ["L"], ["B"]), ("Poder", ["Y"], ["O"], ["Y"]),
            ("Pausa", ["Esc"], ["Esc"], ["Start"])]
    columns = (250, 370, 490)
    px.graphics.set_font(small_font)
    px.graphics.set_color(1, 0.82, 0.3)
    for x, head in zip(columns, ("JUGADOR 1", "JUGADOR 2", "MANDO")):
        px.graphics.print(head, x, 56)
    for i, (action, *keys) in enumerate(rows):
        y = 74 + 26 * i
        px.graphics.set_color(1, 1, 1)
        px.graphics.set_font(font)
        px.graphics.print(action, 80, y - 2)
        for x, labels in zip(columns, keys):
            for label in labels:
                x += keycap(label, x, y) + 3
    px.graphics.set_color(0.8, 0.8, 0.86)
    centered("Solo contra la máquina, valen las teclas de los dos.", 260, font)
    centered("Mando de Switch: salta con el botón de abajo (pone B). F11: pantalla completa.", 280, font)


def page_titans():
    for i, robot in enumerate(ROBOTS):
        y = 54 + 62 * i
        px.graphics.set_color(0.12, 0.11, 0.17)
        px.graphics.rectangle("fill", 70, y, 52, 52)
        px.graphics.set_color(1, 1, 1)
        px.graphics.draw(images[i], 80, y + 10, quad=quads[3])  # en pose de poder
        px.graphics.set_color(*robot["color"])
        px.graphics.set_font(font)
        px.graphics.print(f"{robot['name']} · {robot['about']}", 134, y + 6)
        px.graphics.set_color(0.85, 0.85, 0.9)
        px.graphics.print(f"{robot['power_name']} ({POWERS[robot['power']]['cooldown']:g} s)", 134, y + 26)


def page_items_and_arenas():
    lines = [("sword", "Espada: brazo más largo y más daño."),
             ("laser", "Pistola láser: dispara rayos (el fuerte, más grande)."),
             ("bomb", "Bomba: se lanza y explota al tocar algo.")]
    for i, (kind, text) in enumerate(lines):
        y = 58 + 26 * i
        px.graphics.set_color(1, 1, 1)
        image = item_images[kind]
        px.graphics.draw(image, 92 - image.width / 2, y + 7 - image.height / 2)
        px.graphics.set_font(font)
        px.graphics.print(text, 120, y - 1)
    px.graphics.set_color(0.8, 0.8, 0.86)
    px.graphics.set_font(font)
    px.graphics.print("Se cogen al pasar y se gastan. Si te sacan, lo pierdes.", 120, 134)
    arenas = [("Desguace", "La clásica: una plataforma ancha y tres finas."),
              ("Azotea", "El andamio de arriba va y viene, y te lleva."),
              ("Fundición", "Una rejilla brilla y luego suelta vapor: apártate.")]
    for i, (arena_name, text) in enumerate(arenas):
        y = 168 + 30 * i
        px.graphics.set_color(*ARENAS[arena_name]["ledge"])
        px.graphics.rectangle("fill", 70, y + 4, 40, 8)
        px.graphics.set_color(1, 0.82, 0.3)
        px.graphics.set_font(font)
        px.graphics.print(arena_name, 120, y)
        px.graphics.set_color(1, 1, 1)
        px.graphics.print(text, 210, y)


PAGES = [("OBJETIVO", page_goal), ("CONTROLES", page_controls), ("TITANES", page_titans),
         ("OBJETOS Y ARENAS", page_items_and_arenas)]


def draw_select():
    """Elegir robot: cada jugador mueve su marco; la máquina elige al empezar."""
    panel(12, 336)
    px.graphics.set_color(1, 0.82, 0.3)
    centered("ELIGE TU TITÁN", 20, big_font)
    for i, robot in enumerate(ROBOTS):
        x = 104 + 112 * i
        px.graphics.set_color(0.12, 0.11, 0.17)
        px.graphics.rectangle("fill", x, 70, 96, 100)
        px.graphics.set_color(1, 1, 1)
        px.graphics.draw(images[i], x + 16, 82, quad=quads[0], scale_x=2)
        px.graphics.set_color(*robot["color"])
        px.graphics.set_font(font)
        px.graphics.printf(robot["name"], x, 150, 96, "center")
    for slot in range(players):
        x = 104 + 112 * picks[slot]
        px.graphics.set_color(*((1, 0.82, 0.3) if slot == 0 else (0.5, 0.85, 1)))
        px.graphics.set_line_width(2)
        px.graphics.rectangle("line", x - 3 + 2 * slot, 67 + 2 * slot, 102 - 4 * slot, 106 - 4 * slot)
        px.graphics.set_line_width(1)
        px.graphics.set_font(font)
        px.graphics.print(f"J{slot + 1}" + (" ¡LISTO!" if ready[slot] else ""), x + 2, 52 if slot == 0 else 176)
        robot = ROBOTS[picks[slot]]
        y = 200 + 56 * slot
        px.graphics.set_color(*robot["color"])
        centered(f"J{slot + 1} · {robot['name']}: {robot['about']}", y, font)
        px.graphics.set_color(0.85, 0.85, 0.9)
        centered(robot["power_name"], y + 20, font)
    if players == 1:
        px.graphics.set_color(0.7, 0.7, 0.76)
        centered("La máquina elegirá otro titán", 262, font)
    if players == 1:
        prompts([(["←", "→"], "elegir"), (["Enter", "A"], "listo"), (["Esc", "B"], "volver")], 330)
    else:
        prompts([(["A", "D"], "J1 elige"), (["G", "Enter"], "J1 listo"), (["←", "→"], "J2 elige"),
                 (["K"], "J2 listo"), (["Esc", "B"], "volver")], 330)


def draw_pause():
    px.graphics.set_color(0, 0, 0, 0.6)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    panel(60, 200)
    px.graphics.set_color(1, 1, 1)
    centered("PAUSA", 72, big_font)
    draw_options("pause", 124)
    prompts([(["↑", "↓"], "elegir"), (["Enter", "A"], "aceptar"), (["Esc", "Start"], "seguir")], 240)


def draw_over():
    px.graphics.set_color(0.05, 0.04, 0.08, 0.88)
    px.graphics.rectangle("fill", 0, 95, WIDTH, 182)
    if winner is None:
        px.graphics.set_color(1, 1, 1)
        centered("¡Empate!", 105, big_font)
    else:
        px.graphics.set_color(*ROBOTS[picks[winner]]["color"])
        centered(f"¡Gana {name(winner)}!", 105, big_font)
    draw_options("over", 160)
    prompts([(["↑", "↓"], "elegir"), (["Enter", "A"], "aceptar")], 258)


if __name__ == "__main__":
    px.run("Noche de titanes", WIDTH, HEIGHT)
