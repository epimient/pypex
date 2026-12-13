# Paso 5: partículas y sonido.
import math

import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
PANEL_Y = 13 * TILE           # el mapa ocupa 20×13 casillas; debajo, el panel
BLOCKED = "#~T"               # no se pasa: roca, agua y torres
START_GOLD = 60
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

# Un grupo de enemigos de prueba; las oleadas de verdad llegan en el paso 6.
GROUP = ["caracol"] * 6 + ["liebre"] * 4 + ["jabali"] * 2


def load():
    global images, tiles, frames, level, castle, towers, enemies, shots, routes, sounds, effects, floating
    global gold, lives, chosen, message, to_spawn, spawn_timer, clock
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
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    enemies = []    # diccionarios; ver spawn_enemy
    shots = []      # virotes y balas en vuelo
    floating = []   # textos «+5» que suben y se desvanecen
    routes = find_routes()
    gold, lives = START_GOLD, CASTLE_LIVES
    chosen, message = "ballesta", "Haz clic en la hierba."
    to_spawn, spawn_timer, clock = list(GROUP), 0.0, 0.0


def find_routes():
    """Camino de cada salida hasta el castillo, o None si alguna está cerrada."""
    found = [level.find_path(exit_, castle, solid=BLOCKED) for exit_ in level.find("S")]
    return None if None in found else found


def say(text):
    global message
    message = text


def mousepressed(x, y, button):
    if y >= PANEL_Y:
        return
    if button == 1:
        place_tower(*level.cell_at(x, y))
    elif button == 2:
        sell_tower(*level.cell_at(x, y))


def keypressed(key):
    if key in ("1", "2"):
        choose(("ballesta", "bombarda")[int(key) - 1])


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


def update(dt):
    global clock, spawn_timer
    clock += dt
    spawn_timer -= dt
    if to_spawn and spawn_timer <= 0:
        spawn_enemy(to_spawn.pop(0))
        spawn_timer += SPAWN_EVERY
    update_enemies(dt)
    update_towers(dt)
    update_shots(dt)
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
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Oro: {gold}    Castillo: {lives}    {message}", 8, PANEL_Y + 20)


def draw_map():
    tiles["~"] = images["water1" if int(clock * 2) % 2 == 0 else "water2"]
    level.draw(tiles)
    for (col, row), tower in towers.items():
        cell = level.cell_rect(col, row)
        px.graphics.draw(images[tower["kind"]], cell.x, cell.y, flip_x=tower["flip"])
    px.graphics.set_color(1, 0.9, 0.4, 0.5)
    for route in routes:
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


px.run("Paso 5: partículas y sonido", WIDTH, HEIGHT)
