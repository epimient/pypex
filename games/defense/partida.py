"""Escena de la partida: un mapa, sus torres, sus enemigos y sus oleadas.

``px.scene.switch(partida, 1)`` empieza el mapa 1. Tiene dos fases: «build»
(preparación: se construye y se ve el camino) y «wave» (salen enemigos). La
pausa, «mapa superado» y el resultado son escenas que se ponen encima con
``px.scene.push``: mientras tanto esta queda congelada debajo, y se sigue
viendo.
"""

import math

import estado
import interfaz
import mapa_superado
import pausa
import pypex as px
import recursos
import resultado
from datos import (
    BLOCKED, CASTLE_LIVES, ENEMIES, HEIGHT, HP_FACTOR, MAPS, PANEL_Y, POINTS_PER_LIFE,
    SPAWN_EVERY, START_GOLD, TILE, TOWERS, WAVE_BONUS, WAVES, WAVES_PER_MAP, WIDTH,
)

# --- Escena ------------------------------------------------------------------------


def load():
    """Una sola vez, la primera vez que se usa la escena."""
    global effects, panel_buttons, fast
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
    fast = False
    panel_buttons = [
        tower_button("ballesta", 6),
        tower_button("bombarda", 118),
        interfaz.new_button("Empezar oleada", 470, PANEL_Y + 10, 124, 44, start_wave,
                            enabled=lambda: phase == "build"),
        interfaz.new_button("×2", 600, PANEL_Y + 10, 34, 44, toggle_fast),
    ]
    panel_buttons[3]["selected"] = lambda: fast


def enter(number):
    """Cada vez que se cambia a la partida: empieza el mapa ``number``."""
    start_map(number)


def pause():
    """Otra escena se ha puesto encima: sin vista previa ni botones del panel."""
    global covered
    covered = True


def resume():
    global covered
    covered = False


def start_map(number):
    """Empieza un mapa: oro, vidas y oleadas de nuevo."""
    global level, castle, towers, enemies, shots, floating, routes, phase, covered
    global gold, lives, wave, to_spawn, spawn_timer, spawned, chosen, message, clock
    estado.map_number = number
    estado.score_at_start, estado.defeated_at_start = estado.score, estado.defeated
    level = px.tilemap.load(f"maps/{number}.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    enemies = []    # diccionarios; ver spawn_enemy
    shots = []      # virotes y balas en vuelo
    floating = []   # textos «+5» que suben y se desvanecen
    for effect in effects.values():
        effect.clear()
    gold, lives, wave = START_GOLD, CASTLE_LIVES, 1
    to_spawn, spawn_timer, spawned, clock = [], 0.0, 0, 0.0
    chosen, message = "ballesta", "Elige una torre y haz clic en la hierba."
    phase, covered = "build", False
    routes = find_routes()


def say(text):
    global message
    message = text


def find_routes():
    """Camino de cada salida hasta el castillo, o None si alguna está cerrada."""
    found = [level.find_path(exit_, castle, solid=BLOCKED) for exit_ in level.find("S")]
    return None if None in found else found


# --- Entrada ----------------------------------------------------------------------


def tower_button(kind, x):
    tower = TOWERS[kind]
    button = interfaz.new_button(f"{tower['name']}\n{tower['cost']} de oro", x, PANEL_Y + 10, 108, 44,
                                 lambda: choose(kind), enabled=lambda: gold >= tower["cost"])
    button["selected"] = lambda: chosen == kind
    button["icon"] = kind
    return button


def mousepressed(x, y, button):
    if button == 2 and y < PANEL_Y:
        sell_tower(*level.cell_at(x, y))
    if button == 1 and not interfaz.mousepressed(panel_buttons, x, y) and y < PANEL_Y:
        place_tower(*level.cell_at(x, y))


def mousereleased(x, y, button):
    if button == 1:
        interfaz.mousereleased(x, y)


def keypressed(key):
    if key == "escape":
        px.scene.push(pausa)
    elif key in ("1", "2"):
        choose(("ballesta", "bombarda")[int(key) - 1])
    elif key == "space":
        start_wave()
    elif key == "f":
        toggle_fast()


def gamepadpressed(gamepad, button):
    # A y B son los clics (main.py); el resto, atajos como los del teclado.
    if button == "start":
        keypressed("escape")
    elif button == "x":
        keypressed("space")
    elif button == "y":
        keypressed("f")
    elif button == "leftshoulder":
        keypressed("1")
    elif button == "rightshoulder":
        keypressed("2")


def choose(kind):
    global chosen
    chosen = kind


def toggle_fast():
    global fast
    fast = not fast


# --- Torres ----------------------------------------------------------------------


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
        recursos.sounds["deny"].play()
        return
    level.set(col, row, "T")
    towers[(col, row)] = {"kind": chosen, "reload": 0.0, "flip": False}
    gold -= TOWERS[chosen]["cost"]
    map_changed()
    x, y = cell_center(col, row)
    effects["build"].emit(10, x, y + 8)
    recursos.sounds["place"].play()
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
    recursos.sounds["sell"].play()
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
            recursos.sounds["shoot"].play()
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
    recursos.sounds["boom"].play()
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


# --- Enemigos y oleadas --------------------------------------------------------


def start_wave():
    global to_spawn, spawn_timer, spawned, phase
    if phase != "build":
        return
    to_spawn = [kind for count, kind in WAVES[estado.map_number][wave - 1] for _ in range(count)]
    spawn_timer, spawned = 0.0, 0
    phase = "wave"
    recursos.sounds["wave"].play()
    say(f"¡Oleada {wave}!")


def spawn_enemy(kind):
    """Saca un enemigo por una salida; con varias salidas, por turnos."""
    global spawned
    exits = level.find("S")
    exit_ = exits[spawned % len(exits)]
    spawned += 1
    hp = ENEMIES[kind]["hp"] * HP_FACTOR[estado.map_number]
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
                recursos.sounds["castle"].play()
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
    estado.score += info["points"]
    estado.defeated += 1
    effects[enemy["kind"]].emit(12, enemy["x"], enemy["y"])
    floating.append({"text": f"+{info['gold']}", "x": enemy["x"], "y": enemy["y"] - 10, "t": 0.0})


def wave_over():
    """Sin enemigos por salir ni en el mapa: preparación, mapa superado o victoria."""
    global wave, gold, phase
    shots.clear()
    if wave < WAVES_PER_MAP:
        wave += 1
        gold += WAVE_BONUS
        phase = "build"
        say(f"Oleada superada: +{WAVE_BONUS} de oro.")
        return
    estado.score += lives * POINTS_PER_LIFE
    if estado.map_number < MAPS:
        px.scene.push(mapa_superado)
    else:
        px.scene.push(resultado, won=True)


# --- Bucle -----------------------------------------------------------------------


def update(dt):
    for _ in range(2 if fast else 1):   # ×2: el mismo paso, dos veces
        if not covered:                 # si el primer paso abrió otra escena, para
            step(dt)


def step(dt):
    global clock, spawn_timer
    clock += dt
    if phase == "wave":
        spawn_timer -= dt
        if to_spawn and spawn_timer <= 0:
            spawn_enemy(to_spawn.pop(0))
            spawn_timer += SPAWN_EVERY
        update_enemies(dt)
        update_towers(dt)
        update_shots(dt)
        if lives <= 0:
            px.scene.push(resultado, won=False)
            return
        if not to_spawn and not enemies:
            wave_over()
    for effect in effects.values():
        effect.update(dt)
    for text in floating[:]:
        text["t"] += dt
        text["y"] -= 30 * dt
        if text["t"] >= 0.8:
            floating.remove(text)


# --- Dibujo ------------------------------------------------------------------------


def cell_center(col, row):
    cell = level.cell_rect(col, row)
    return cell.x + TILE / 2, cell.y + TILE / 2


def draw():
    px.graphics.set_font(recursos.font)
    draw_map()
    if not covered:
        draw_preview()
    draw_enemies()
    for shot in shots:
        image = recursos.images["bolt" if shot["kind"] == "bolt" else "ball"]
        px.graphics.draw(image, shot["x"] - 4, shot["y"] - 4)
    for effect in effects.values():
        px.graphics.draw(effect)
    for text in floating:
        px.graphics.set_color(1, 0.85, 0.35, 1 - text["t"] / 0.8)
        px.graphics.printf(text["text"], text["x"] - 20, text["y"], 40, "center")
    draw_panel()
    if not covered:
        interfaz.draw_buttons(panel_buttons)


def draw_map():
    tiles = recursos.tiles
    tiles["~"] = recursos.images["water1" if int(clock * 2) % 2 == 0 else "water2"]
    level.draw(tiles)
    for (col, row), tower in towers.items():
        cell = level.cell_rect(col, row)
        px.graphics.draw(recursos.images[tower["kind"]], cell.x, cell.y, flip_x=tower["flip"])
    if phase == "build" and not covered:
        # En preparación se ve el camino que seguirán los enemigos.
        px.graphics.set_color(1, 0.9, 0.4, 0.5)
        for route in routes or []:
            for a, b in zip(route, route[1:]):
                px.graphics.line(*cell_center(*a), *cell_center(*b))


def draw_enemies():
    frame = recursos.frames[int(clock * 6) % 2]
    for enemy in enemies:
        px.graphics.draw(recursos.images[enemy["kind"]], enemy["x"] - 12, enemy["y"] - 12,
                         quad=frame, flip_x=enemy["flip"])
        if enemy["hp"] < enemy["max_hp"]:   # barra de vida solo si ha recibido daño
            left, top = enemy["x"] - 12, enemy["y"] - 17
            px.graphics.set_color(0.2, 0.05, 0.05)
            px.graphics.rectangle("fill", left, top, 24, 3)
            px.graphics.set_color(0.35, 0.9, 0.35)
            px.graphics.rectangle("fill", left, top, 24 * enemy["hp"] / enemy["max_hp"], 3)


def draw_preview():
    """Torre y su alcance bajo el puntero, en verde o en rojo con el motivo."""
    x, y = interfaz.pointer()
    if y >= PANEL_Y:
        return
    col, row = level.cell_at(x, y)
    cx, cy = cell_center(col, row)
    if (col, row) in towers:  # sobre una torre propia: su alcance y lo que da venderla
        kind = TOWERS[towers[(col, row)]["kind"]]
        px.graphics.set_color(1, 1, 1, 0.7)
        px.graphics.circle("line", cx, cy, kind["range"])
        px.graphics.rectangle("line", cx - 16, cy - 16, 32, 32)
        say(f"{kind['name']}: clic derecho o B, vender por {kind['cost'] // 2}.")
        return
    reason = why_not(col, row)
    color = (0.3, 1, 0.4) if reason is None else (1, 0.3, 0.3)
    if reason is None:
        px.graphics.draw(recursos.images[chosen], cx - 16, cy - 16)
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
