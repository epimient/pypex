# Paso 6: panel, botones y oleadas.
import math

import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
PANEL_Y = 13 * TILE           # el mapa ocupa 20×13 casillas; debajo, el panel
BLOCKED = "#~T"               # no se pasa: roca, agua y torres
WAVES_PER_MAP = 5
START_GOLD = 60
WAVE_BONUS = 10
CASTLE_LIVES = 10
SPAWN_EVERY = 1.2             # s entre enemigo y enemigo

TOWERS = {
    "ballesta": {"name": "Ballesta", "cost": 20, "range": 96, "reload": 0.6, "damage": 2, "speed": 400},
    "bombarda": {"name": "Bombarda", "cost": 40, "range": 128, "reload": 1.6, "damage": 3, "speed": 200,
                 "blast": 40},
}

ENEMIES = {
    "caracol": {"hp": 6, "speed": 40, "gold": 5, "harm": 1, "points": 10, "color": (0.9, 0.5, 0.15)},
    "liebre": {"hp": 3, "speed": 85, "gold": 4, "harm": 1, "points": 10, "color": (0.6, 0.6, 0.65)},
    "jabali": {"hp": 20, "speed": 30, "gold": 15, "harm": 3, "points": 30, "color": (0.4, 0.25, 0.15)},
}

# Las cinco oleadas del mapa 1: (cuántos, de qué tipo), en orden de salida.
WAVES = [[(6, "caracol")],
         [(8, "caracol"), (2, "liebre")],
         [(10, "liebre")],
         [(8, "caracol"), (2, "jabali")],
         [(6, "caracol"), (6, "liebre"), (4, "jabali")]]

state = "build"  # "build", "wave", "won" o "lost"


def load():
    global font, images, tiles, frames, sounds, effects, panel_buttons, pressed
    font = px.graphics.new_font(size=16)
    px.graphics.set_font(font)
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in (
        "grass", "rock", "water1", "water2", "exit", "castle", "ballesta", "bombarda",
        "caracol", "liebre", "jabali", "bolt", "ball")}
    # Qué imagen lleva cada carácter del mapa; las torres van encima de la hierba.
    tiles = {".": images["grass"], "#": images["rock"], "S": images["exit"],
             "C": images["castle"], "T": images["grass"]}
    frames = [px.graphics.new_quad(0, 0, 24, 24), px.graphics.new_quad(24, 0, 24, 24)]
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav")
              for name in ("place", "sell", "deny", "shoot", "boom", "castle", "wave")}
    effects = {
        "boom": px.graphics.new_particle_system(
            colors=[(1, 0.55, 0.1), (1, 0.85, 0.25), (0.95, 0.3, 0.05)],
            speed=(60, 200), life=(0.4, 0.7), size=(2, 5)),
        "sparks": px.graphics.new_particle_system(
            colors=[(1, 1, 1), (1, 0.3, 0.3)], speed=(80, 160), life=0.3, size=2),
        "build": px.graphics.new_particle_system(
            colors=[(0.55, 0.4, 0.25), (0.45, 0.3, 0.18)], speed=(30, 80),
            direction=(200, 340), gravity=400, life=0.3, size=(2, 3)),
    }
    for kind, enemy in ENEMIES.items():  # polvo del color de cada enemigo
        effects[kind] = px.graphics.new_particle_system(
            colors=[enemy["color"]], speed=(15, 45), life=(0.3, 0.5), size=(2, 4))
    pressed = None
    panel_buttons = [
        tower_button("ballesta", 6),
        tower_button("bombarda", 118),
        new_button("Empezar oleada", 470, PANEL_Y + 10, 124, 44, start_wave,
                   enabled=lambda: state == "build"),
    ]
    start_map()


def start_map():
    """Empieza el mapa: oro, vidas y oleadas de nuevo."""
    global level, castle, towers, enemies, shots, floating, routes
    global gold, lives, wave, to_spawn, spawn_timer, chosen, message, clock, state
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    enemies = []    # diccionarios; ver spawn_enemy
    shots = []      # virotes y balas en vuelo
    floating = []   # textos «+5» que suben y se desvanecen
    gold, lives, wave = START_GOLD, CASTLE_LIVES, 1
    to_spawn, spawn_timer, clock = [], 0.0, 0.0
    chosen, message = "ballesta", "Elige una torre y haz clic en la hierba."
    routes = find_routes()
    state = "build"


def find_routes():
    """Camino de cada salida hasta el castillo, o None si alguna está cerrada."""
    found = [level.find_path(exit_, castle, solid=BLOCKED) for exit_ in level.find("S")]
    return None if None in found else found


def say(text):
    global message
    message = text


def new_button(label, x, y, width, height, action, enabled=lambda: True):
    return {"label": label, "rect": px.Rect(x, y, width, height), "action": action, "enabled": enabled}


def tower_button(kind, x):
    tower = TOWERS[kind]
    button = new_button(f"{tower['name']}\n{tower['cost']} de oro", x, PANEL_Y + 10, 108, 44,
                        lambda: choose(kind), enabled=lambda: gold >= tower["cost"])
    button["selected"] = lambda: chosen == kind
    button["icon"] = kind
    return button


def mousepressed(x, y, button):
    global pressed
    playing = state in ("build", "wave")
    if button == 2 and playing and y < PANEL_Y:
        sell_tower(*level.cell_at(x, y))
    if button != 1:
        return
    pressed = next((b for b in panel_buttons if b["rect"].contains(x, y) and b["enabled"]()), None)
    if pressed is None and playing and y < PANEL_Y:
        place_tower(*level.cell_at(x, y))


def mousereleased(x, y, button):
    global pressed
    if button == 1 and pressed is not None:
        if pressed["rect"].contains(x, y) and pressed["enabled"]():
            pressed["action"]()
        pressed = None


def keypressed(key):
    if key in ("1", "2"):
        choose(("ballesta", "bombarda")[int(key) - 1])
    elif key == "space":
        start_wave()


def choose(kind):
    global chosen
    chosen = kind


def enemy_cells():
    """Casillas en las que hay un enemigo o hacia las que se dirige."""
    cells = set()
    for enemy in enemies:
        cells.add(level.cell_at(enemy["x"], enemy["y"]))
        cells.add(enemy["path"][0])
    return cells


def why_not(col, row):
    """Motivo por el que no se puede construir en la casilla, o None si se puede."""
    if not level.inside(col, row):
        return "Fuera del mapa."
    if level.get(col, row) == "T" or (col, row) in enemy_cells():
        return "Casilla ocupada."
    if level.get(col, row) != ".":
        return "Solo se construye sobre la hierba."
    if gold < TOWERS[chosen]["cost"]:
        return "No hay oro suficiente."
    # Si la casilla no está en el camino de nadie, todos los caminos siguen
    # libres: no hace falta buscar.
    starts = level.find("S") + [enemy["path"][0] for enemy in enemies]
    used = {cell for route in routes for cell in route}
    used.update(cell for enemy in enemies for cell in enemy["path"])
    if (col, row) not in used:
        return None
    # Si no, se prueba a poner la torre: si deja sin camino a una salida o a
    # un enemigo, se quita. Cada casilla de salida se busca una sola vez.
    level.set(col, row, "T")
    closed = any(level.find_path(start, castle, solid=BLOCKED) is None for start in set(starts))
    level.set(col, row, ".")
    return "Bloquearía el camino." if closed else None


def place_tower(col, row):
    global gold
    reason = why_not(col, row)
    if reason:
        say(reason)
        sounds["deny"].play()
        return
    level.set(col, row, "T")
    towers[(col, row)] = {"kind": chosen, "reload": 0.0, "flip": False}
    gold -= TOWERS[chosen]["cost"]
    map_changed()
    x, y = cell_center(col, row)
    effects["build"].emit(10, x, y + 8)
    sounds["place"].play()
    say(f"{TOWERS[chosen]['name']} colocada.")


def sell_tower(col, row):
    global gold
    tower = towers.pop((col, row), None)
    if tower is None:
        return
    level.set(col, row, ".")
    refund = TOWERS[tower["kind"]]["cost"] // 2
    gold += refund
    map_changed()
    sounds["sell"].play()
    say(f"{TOWERS[tower['kind']]['name']} vendida por {refund}.")


def map_changed():
    """Tras poner o quitar una torre, todos vuelven a buscar el camino.

    Cada enemigo lo busca desde la casilla hacia la que va, así que nunca da
    media vuelta en mitad de una casilla.
    """
    global routes
    routes = find_routes()
    for enemy in enemies:
        enemy["path"] = level.find_path(enemy["path"][0], castle, solid=BLOCKED)


def update_towers(dt):
    for (col, row), tower in towers.items():
        tower["reload"] -= dt
        if tower["reload"] > 0:
            continue
        kind = TOWERS[tower["kind"]]
        x, y = cell_center(col, row)
        target = pick_target(x, y, kind["range"])
        if target is None:
            tower["reload"] = 0.0     # lista para disparar en cuanto llegue alguien
            continue
        tower["reload"] = kind["reload"]
        tower["flip"] = target["x"] < x
        if tower["kind"] == "ballesta":
            # El virote persigue a su enemigo.
            shots.append({"kind": "bolt", "x": x, "y": y, "target": target})
            sounds["shoot"].play()
        else:
            # La bala va al punto donde estaba el enemigo al disparar.
            shots.append({"kind": "ball", "x": x, "y": y, "tx": target["x"], "ty": target["y"]})


def pick_target(x, y, reach):
    """El enemigo al alcance más avanzado: al que le queda menos camino."""
    in_range = [e for e in enemies if math.hypot(e["x"] - x, e["y"] - y) <= reach]
    return min(in_range, key=distance_left, default=None)


def distance_left(enemy):
    tx, ty = cell_center(*enemy["path"][0])
    return math.hypot(tx - enemy["x"], ty - enemy["y"]) + (len(enemy["path"]) - 1) * TILE


def update_shots(dt):
    for shot in shots[:]:
        target = shot.get("target")
        if shot["kind"] == "bolt":
            if target not in enemies:      # su enemigo ya no está: desaparece
                shots.remove(shot)
                continue
            tx, ty, speed = target["x"], target["y"], TOWERS["ballesta"]["speed"]
        else:
            tx, ty, speed = shot["tx"], shot["ty"], TOWERS["bombarda"]["speed"]
        if move_towards(shot, tx, ty, speed * dt):
            shots.remove(shot)
            if shot["kind"] == "bolt":
                hurt(target, TOWERS["ballesta"]["damage"])
            else:
                explode(tx, ty)


def explode(x, y):
    effects["boom"].emit(30, x, y)
    sounds["boom"].play()
    blast = TOWERS["bombarda"]["blast"]
    for enemy in [e for e in enemies if math.hypot(e["x"] - x, e["y"] - y) <= blast]:
        hurt(enemy, TOWERS["bombarda"]["damage"])


def move_towards(thing, tx, ty, step):
    """Acerca ``thing`` a ``(tx, ty)``; devuelve True si ha llegado."""
    dx, dy = tx - thing["x"], ty - thing["y"]
    distance = math.hypot(dx, dy)
    if distance <= step:
        thing["x"], thing["y"] = tx, ty
        return True
    thing["x"] += dx / distance * step
    thing["y"] += dy / distance * step
    return False


def start_wave():
    global to_spawn, spawn_timer, state
    if state != "build":
        return
    to_spawn = [kind for count, kind in WAVES[wave - 1] for _ in range(count)]
    spawn_timer = 0.0
    state = "wave"
    sounds["wave"].play()
    say(f"¡Oleada {wave}!")


def spawn_enemy(kind):
    """Saca un enemigo por la salida."""
    exit_ = level.find("S")[0]
    hp = ENEMIES[kind]["hp"]
    x, y = cell_center(*exit_)
    enemies.append({
        "kind": kind, "hp": hp, "max_hp": hp, "x": x, "y": y, "flip": False,
        # path[0] es la casilla hacia la que va; la última, el castillo.
        "path": level.find_path(exit_, castle, solid=BLOCKED)[1:],
    })


def update_enemies(dt):
    global lives
    for enemy in enemies[:]:
        step = ENEMIES[enemy["kind"]]["speed"] * dt
        while step > 0:
            tx, ty = cell_center(*enemy["path"][0])
            if tx != enemy["x"]:
                enemy["flip"] = tx < enemy["x"]   # mira hacia donde va
            before = math.hypot(tx - enemy["x"], ty - enemy["y"])
            if not move_towards(enemy, tx, ty, step):
                break
            step -= before                # lo que sobra se usa en la casilla siguiente
            if enemy["path"][0] == castle:
                enemies.remove(enemy)
                lives = max(0, lives - ENEMIES[enemy["kind"]]["harm"])
                effects["sparks"].emit(16, tx, ty)
                sounds["castle"].play()
                break
            enemy["path"].pop(0)


def hurt(enemy, damage):
    global gold
    if enemy not in enemies:
        return
    enemy["hp"] -= damage
    if enemy["hp"] > 0:
        return
    enemies.remove(enemy)
    info = ENEMIES[enemy["kind"]]
    gold += info["gold"]
    effects[enemy["kind"]].emit(12, enemy["x"], enemy["y"])
    floating.append({"text": f"+{info['gold']}", "x": enemy["x"], "y": enemy["y"] - 10, "t": 0.0})


def wave_over():
    """Sin enemigos por salir ni en el mapa: preparación, o fin del mapa."""
    global wave, gold, state
    shots.clear()
    if wave == WAVES_PER_MAP:
        state = "won"
        return
    wave += 1
    gold += WAVE_BONUS
    state = "build"
    say(f"Oleada superada: +{WAVE_BONUS} de oro.")


def update(dt):
    global clock, spawn_timer, state
    if state not in ("build", "wave"):
        return
    clock += dt
    if state == "wave":
        spawn_timer -= dt
        if to_spawn and spawn_timer <= 0:
            spawn_enemy(to_spawn.pop(0))
            spawn_timer += SPAWN_EVERY
        update_enemies(dt)
        update_towers(dt)
        update_shots(dt)
        if lives <= 0:
            state = "lost"
        elif not to_spawn and not enemies:
            wave_over()
    for effect in effects.values():
        effect.update(dt)
    for text in floating[:]:
        text["t"] += dt
        text["y"] -= 30 * dt
        if text["t"] >= 0.8:
            floating.remove(text)


def cell_center(col, row):
    cell = level.cell_rect(col, row)
    return cell.x + TILE / 2, cell.y + TILE / 2


def draw():
    draw_map()
    if state in ("build", "wave"):
        draw_preview()
    draw_enemies()
    for shot in shots:
        image = images["bolt" if shot["kind"] == "bolt" else "ball"]
        px.graphics.draw(image, shot["x"] - 4, shot["y"] - 4)
    for effect in effects.values():
        px.graphics.draw(effect)
    for text in floating:
        px.graphics.set_color(1, 0.85, 0.35, 1 - text["t"] / 0.8)
        px.graphics.printf(text["text"], text["x"] - 20, text["y"], 40, "center")
    draw_panel()
    for button in panel_buttons:
        draw_button(button)
    if state in ("won", "lost"):
        px.graphics.set_color(1, 0.85, 0.35)
        px.graphics.printf("¡Has ganado!" if state == "won" else "El castillo ha caído", 0, 180, WIDTH, "center")


def draw_map():
    tiles["~"] = images["water1" if int(clock * 2) % 2 == 0 else "water2"]
    level.draw(tiles)
    for (col, row), tower in towers.items():
        cell = level.cell_rect(col, row)
        px.graphics.draw(images[tower["kind"]], cell.x, cell.y, flip_x=tower["flip"])
    if state == "build":
        # En preparación se ve el camino que seguirán los enemigos.
        px.graphics.set_color(1, 0.9, 0.4, 0.5)
        for route in routes or []:
            for a, b in zip(route, route[1:]):
                px.graphics.line(*cell_center(*a), *cell_center(*b))


def draw_enemies():
    frame = frames[int(clock * 6) % 2]
    for enemy in enemies:
        px.graphics.draw(images[enemy["kind"]], enemy["x"] - 12, enemy["y"] - 12,
                         quad=frame, flip_x=enemy["flip"])
        if enemy["hp"] < enemy["max_hp"]:   # barra de vida solo si ha recibido daño
            left, top = enemy["x"] - 12, enemy["y"] - 17
            px.graphics.set_color(0.2, 0.05, 0.05)
            px.graphics.rectangle("fill", left, top, 24, 3)
            px.graphics.set_color(0.35, 0.9, 0.35)
            px.graphics.rectangle("fill", left, top, 24 * enemy["hp"] / enemy["max_hp"], 3)


def draw_preview():
    """Torre y su alcance bajo el puntero, en verde o en rojo con el motivo."""
    x, y = px.mouse.get_position()
    if y >= PANEL_Y:
        return
    col, row = level.cell_at(x, y)
    reason = why_not(col, row)
    cx, cy = cell_center(col, row)
    color = (0.3, 1, 0.4) if reason is None else (1, 0.3, 0.3)
    if reason is None:
        px.graphics.draw(images[chosen], cx - 16, cy - 16)
    px.graphics.set_color(*color, 0.15)
    px.graphics.circle("fill", cx, cy, TOWERS[chosen]["range"])
    px.graphics.rectangle("fill", cx - 16, cy - 16, 32, 32)
    px.graphics.set_color(*color, 0.7)
    px.graphics.circle("line", cx, cy, TOWERS[chosen]["range"])
    px.graphics.rectangle("line", cx - 16, cy - 16, 32, 32)
    if reason is not None and reason != "Fuera del mapa.":
        say(reason)


def draw_panel():
    px.graphics.set_color(0.16, 0.16, 0.22)
    px.graphics.rectangle("fill", 0, PANEL_Y, WIDTH, HEIGHT - PANEL_Y)
    px.graphics.set_color(1, 0.85, 0.35)
    px.graphics.print(f"Oro: {gold}", 234, PANEL_Y + 5)
    px.graphics.set_color(1, 0.55, 0.55)
    px.graphics.print(f"Castillo: {lives}", 234, PANEL_Y + 24)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Oleada {wave} de {WAVES_PER_MAP}", 234, PANEL_Y + 43)
    px.graphics.set_color(0.8, 0.85, 1)
    px.graphics.printf(message, 346, PANEL_Y + 6, 120, "left")


def draw_button(button):
    rect = button["rect"]
    enabled = button["enabled"]()
    if not enabled:
        fill, text = (0.22, 0.22, 0.27), (0.5, 0.5, 0.55)
    elif button is pressed:
        fill, text = (0.95, 0.75, 0.3), (0.1, 0.1, 0.15)
    elif rect.contains(*px.mouse.get_position()) or button.get("selected", lambda: False)():
        fill, text = (0.4, 0.45, 0.62), (1, 1, 1)
    else:
        fill, text = (0.28, 0.3, 0.4), (1, 1, 1)
    px.graphics.set_color(*fill)
    px.graphics.rectangle("fill", rect.x, rect.y, rect.width, rect.height)
    left, width = rect.x, rect.width
    if "icon" in button:   # botón de torre: dibujo a la izquierda, texto a la derecha
        px.graphics.draw(images[button["icon"]], rect.x + 2, rect.y + 6)
        if not enabled:    # apagado: un velo del color del botón encima del dibujo
            px.graphics.set_color(*fill, 0.6)
            px.graphics.rectangle("fill", rect.x + 2, rect.y + 6, 32, 32)
        left, width = rect.x + 32, rect.width - 34
    px.graphics.set_color(0.08, 0.08, 0.12)
    px.graphics.rectangle("line", rect.x, rect.y, rect.width, rect.height)
    px.graphics.set_color(*text)
    # Alto del texto: el de una línea por el número de líneas.
    text_height = font.measure("Ag")[1] * (button["label"].count("\n") + 1)
    px.graphics.printf(button["label"], left, rect.y + (rect.height - text_height) / 2, width, "center")


px.run("Paso 6: panel", WIDTH, HEIGHT)
