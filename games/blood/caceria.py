"""La cacería: el cazador, la horda sin fin, las rachas, los puntos y el HUD.

Controles (§5.1):
- Moverse: WASD o flechas. Apuntar: ratón.
- Espada de plata: clic izquierdo. Ballesta: clic derecho; R recarga.
- Esquivar: espacio. Pausa: Esc.

Con mando, la palanca izquierda mueve, la derecha apunta (quieta, se apunta
hacia donde se camina), el gatillo derecho corta, el izquierdo dispara, A esquiva, X recarga y Start pausa.

Una eliminación sigue siempre el mismo orden (§19.3, en ``kill``): se
confirma una sola vez, se suma a la racha, se calculan los puntos con el
multiplicador nuevo, se suelta la experiencia y se anuncia.
"""

import math
import os
import random
from datetime import datetime, timezone

import pypex as px

import estado
import animacion
import interfaz
import mundo
import recursos
import reglas
import registro
from datos import (ASH, BLOOD, BLOOD_MOON, EMBER, ENEMIES, FIRE, GOLD, GROUP, HEIGHT, HUNTER, IVORY, RULES_VERSION,
                   SCENARIOS, SILVER, SPAWN, SURVIVAL_BONUS, SURVIVAL_PHRASES, WEAPONS, WIDTH, xp_for_level)

GRID = 32  # celdas de la rejilla que reparte a las criaturas para no compararlas todas
MAX_GEMS = 220
rng = random.Random()

# Estado de la cacería; ``enter`` lo pone todo a cero.
hunter = {}
enemies = []
bolts = []
gems = []
vials = []
slashes = []
numbers = []
stains = []
corpses = []  # criaturas cayendo: se hunden y desaparecen
grid = {}
camera = [0.0, 0.0]
run = {}
combo = reglas.new_combo()
announcer = reglas.new_announcer()
dark = None
blood = sparks = dust = None


def load():
    global dark, blood, sparks, dust
    mundo.build()
    dark = px.graphics.new_canvas(WIDTH, HEIGHT)
    blood = px.graphics.new_particle_system(colors=[(0.45, 0.03, 0.06), (0.62, 0.06, 0.09), (0.3, 0.02, 0.04)],
                                            speed=(30, 120), life=(0.25, 0.6), size=(1, 3), gravity=90, limit=900)
    sparks = px.graphics.new_particle_system(colors=[(1, 0.85, 0.45), (1, 0.95, 0.75)], speed=(60, 170),
                                             life=(0.1, 0.3), size=(1, 2), limit=300)
    dust = px.graphics.new_particle_system(colors=[(0.4, 0.4, 0.45), (0.3, 0.3, 0.34)], speed=(10, 40),
                                           life=(0.3, 0.6), size=(1, 3), limit=200)


def enter(scenario="black_hollow", name="Cazador", seed=None):
    """Una cacería nueva: todo vuelve a empezar; el Salón y los ajustes se conservan (§4.4)."""
    global combo, announcer
    rng.seed(seed)
    hunter.clear()
    hunter.update(x=800.0, y=505.0, health=HUNTER["health"], max_health=HUNTER["health"],
                  stamina=HUNTER["stamina"], max_stamina=HUNTER["stamina"], stamina_wait=0.0,
                  aim=0.0, facing=1, pose="sword", swing=0.0, sword_cd=0.0, bow_cd=0.0,
                  ammo=WEAPONS["crossbow"]["magazine"], reload=0.0, dodge=0.0, dodge_dir=(1.0, 0.0),
                  invulnerable=0.0, flash=0.0, walk=0.0, moving=False, upgrades={}, xp=0, level=1,
                  pending=0, dead=0.0, low_warned=False, shot=0.0, hurt=0.0, hurt_side=1)
    for group in (enemies, bolts, gems, vials, slashes, numbers, stains, corpses):
        group.clear()
    for system in (blood, sparks, dust):
        system.clear()
    combo, announcer = reglas.new_combo(), reglas.new_announcer()
    camera[:] = [hunter["x"] - WIDTH / 2, hunter["y"] - HEIGHT / 2]
    run.clear()
    run.update(id=os.urandom(16).hex(), scenario=scenario, name=name, seed=seed, time=0.0, score=0, kills=0,
               elites=0, spawn_debt=0.0, next_id=0, minute=0, moon=0.0, next_moon=BLOOD_MOON["first"] * 60,
               next_elite=SPAWN["elite_first"] * 60, shake=0.0, stop=0.0, red=0.0, finished=False,
               first_blood=False, last_kill_sound=-1.0, saved=None)
    info = SCENARIOS[scenario]
    reglas.announce(announcer, 0.0, info["name"].upper(), 2, info["entry"])
    px.audio.stop()
    recursos.music.play()


# --- Ayudas ---------------------------------------------------------------------------


def minutes():
    return run["time"] / 60


def moon_active():
    return run["moon"] > 0


def add_shake(amount):
    if estado.settings["shake"]:
        run["shake"] = min(1.0, run["shake"] + amount)


def pan_of(x):
    return (x - camera[0]) / WIDTH * 2 - 1


def say(title, priority, line="", color=None):
    if priority == 0 and not estado.settings["messages"]:
        return
    reglas.announce(announcer, run["time"], title, priority, line, color)


def stat(name):
    """Los atributos del cazador con sus mejoras (§14)."""
    levels = hunter["upgrades"]
    if name == "damage":
        return 1 + 0.2 * levels.get("silver", 0)
    if name == "reach":
        return WEAPONS["sword"]["reach"] * (1 + 0.15 * levels.get("wide", 0))
    if name == "arc":
        return math.radians(WEAPONS["sword"]["arc"] + 12 * levels.get("wide", 0))
    if name == "sword_interval":
        return WEAPONS["sword"]["interval"] * (1 - 0.12 * levels.get("quick", 0))
    if name == "magazine":
        return WEAPONS["crossbow"]["magazine"] + 3 * levels.get("quiver", 0)
    if name == "reload":
        return WEAPONS["crossbow"]["reload"] * (1 - 0.15 * levels.get("quiver", 0))
    if name == "speed":
        return HUNTER["speed"] * (1 + 0.08 * levels.get("feet", 0))
    if name == "crit":
        return HUNTER["crit"] + 0.05 * levels.get("crit", 0)
    if name == "stamina_regen":
        return HUNTER["stamina_regen"] * (1 + 0.2 * levels.get("breath", 0))
    raise KeyError(name)


def apply_upgrade(key):
    levels = hunter["upgrades"]
    if key == "fallback":
        hunter["health"] = min(hunter["max_health"], hunter["health"] + 30)
        return
    levels[key] = levels.get(key, 0) + 1
    if key == "vigor":
        hunter["max_health"] += 20
        hunter["health"] = min(hunter["max_health"], hunter["health"] + 20)
    elif key == "breath":
        hunter["max_stamina"] += 25
    elif key == "quiver":
        hunter["ammo"] = stat("magazine")


def rebuild_grid():
    grid.clear()
    for enemy in enemies:
        grid.setdefault((int(enemy["x"]) // GRID, int(enemy["y"]) // GRID), []).append(enemy)


def near(x, y, radius):
    """Las criaturas de las celdas que tocan el círculo: se compara con pocas, no con todas."""
    found = []
    for gy in range(int(y - radius) // GRID, int(y + radius) // GRID + 1):
        for gx in range(int(x - radius) // GRID, int(x + radius) // GRID + 1):
            found.extend(grid.get((gx, gy), ()))
    return found


# --- Criaturas --------------------------------------------------------------------------


def spawn(kind, x, y):
    data = ENEMIES[kind]
    health = data["health"] * reglas.health_scale(minutes())
    run["next_id"] += 1
    enemies.append({"id": run["next_id"], "kind": kind, "x": x, "y": y, "health": health, "max": health,
                    "speed": data["speed"] * rng.uniform(0.9, 1.1), "flash": 0.0, "kx": 0.0, "ky": 0.0,
                    "state": "chase", "timer": rng.uniform(2.0, 4.0), "phase": rng.uniform(0, math.tau),
                    "side": rng.choice((-1, 1)), "dead": False, "tx": 0.0, "ty": 0.0, "hit_swing": -1})


def spawn_horde(dt):
    """El director de hordas (§9): nunca hay una última oleada."""
    moon = BLOOD_MOON["spawn"] if moon_active() else 1.0
    run["spawn_debt"] += reglas.spawn_rate(minutes(), moon) * dt
    limit = reglas.max_alive(minutes())
    while run["spawn_debt"] >= 1 and len(enemies) < limit:
        kind = reglas.pick_weighted(reglas.horde_weights(minutes()), rng)
        point = mundo.spawn_point(hunter["x"], hunter["y"], rng)
        if point is None:
            return
        low, high = GROUP[kind]
        size = min(rng.randint(low, high), limit - len(enemies))
        for _ in range(size):
            x, y = point[0] + rng.uniform(-18, 18), point[1] + rng.uniform(-18, 18)
            if ENEMIES[kind].get("flying") or not mundo.blocked(x, y):
                spawn(kind, x, y)
        run["spawn_debt"] -= size
    run["spawn_debt"] = min(run["spawn_debt"], 8.0)  # con la horda llena no se acumula una avalancha
    if run["time"] >= run["next_elite"]:
        point = mundo.spawn_point(hunter["x"], hunter["y"], rng)
        if point:
            spawn("baron", *point)
            run["next_elite"] += SPAWN["elite_every"] * 60
            say("UN NOBLE DESPIERTA", 2, reglas.phrase(announcer, "elite", rng), EMBER)
            recursos.play("toll")


def hurt_hunter(amount, source_x):
    if hunter["invulnerable"] > 0 or hunter["dodge"] > 0 or hunter["dead"]:
        return
    hunter["health"] = max(0, hunter["health"] - amount)
    hunter["invulnerable"] = HUNTER["invulnerable_after_hit"]
    hunter["flash"] = hunter["hurt"] = animacion.LENGTH["hurt"]
    hunter["hurt_side"] = 1 if source_x > hunter["x"] else -1
    run["red"] = 0.35 if estado.settings["flashes"] else 0.15
    add_shake(0.35)
    recursos.play("hurt", pan_of(source_x))
    if hunter["health"] <= 0:
        hunter["dead"] = 0.001
        recursos.play("death")
        say("LA NOCHE TE HA RECLAMADO", 3, reglas.phrase(announcer, "death", rng), EMBER)
    elif hunter["health"] < hunter["max_health"] * 0.25 and not hunter["low_warned"]:
        hunter["low_warned"] = True
        say("SALUD CRÍTICA", 2, reglas.phrase(announcer, "low_health", rng), EMBER)
    elif hunter["health"] >= hunter["max_health"] * 0.5:
        hunter["low_warned"] = False


def update_enemy(enemy, dt):
    data = ENEMIES[enemy["kind"]]
    dx, dy = hunter["x"] - enemy["x"], hunter["y"] - enemy["y"]
    distance = math.hypot(dx, dy) or 1
    enemy["flash"] = max(0.0, enemy["flash"] - dt)
    enemy["hurt"] = max(0.0, enemy.get("hurt", 0.0) - dt)
    enemy["phase"] += dt * 9
    vx = vy = 0.0
    state = enemy["state"]
    if state == "chase":
        tx, ty = dx / distance, dy / distance
        if data.get("flank") and distance > 70:  # el acechador busca el costado
            tx, ty = tx + -ty * enemy["side"] * 0.9, ty + tx * enemy["side"] * 0.9
            norm = math.hypot(tx, ty)
            tx, ty = tx / norm, ty / norm
        if data.get("flying"):  # zigzag del murciélago
            wave = math.sin(enemy["phase"] * 0.5) * 0.8
            tx, ty = tx - ty * wave, ty + tx * wave
        vx, vy = tx * enemy["speed"], ty * enemy["speed"]
        enemy["timer"] -= dt
        if data.get("slam") and distance < 44:
            enemy["state"], enemy["timer"], enemy["windup"] = "windup", 0.75, 0.75
        elif data.get("dash") and distance < 230 and enemy["timer"] <= 0:
            enemy["state"], enemy["timer"], enemy["windup"] = "windup", 0.6, 0.6
            enemy["tx"], enemy["ty"] = dx / distance, dy / distance
    elif state == "windup":  # se prepara: el aviso que deja esquivar (§5.3)
        enemy["timer"] -= dt
        if enemy["timer"] <= 0:
            if data.get("slam"):
                enemy["state"], enemy["timer"] = "recover", 0.6
                add_shake(0.25)
                dust.emit(18, enemy["x"], enemy["y"])
                recursos.play("heavy", pan_of(enemy["x"]))
                if distance < 40:
                    hurt_hunter(data["damage"], enemy["x"])
            else:
                enemy["state"], enemy["timer"] = "dash", 0.45
                recursos.play("dodge", pan_of(enemy["x"]))
    elif state == "dash":
        vx, vy = enemy["tx"] * 330, enemy["ty"] * 330
        enemy["timer"] -= dt
        if enemy["timer"] <= 0:
            enemy["state"], enemy["timer"] = "recover", 0.5
    elif state == "recover":
        enemy["timer"] -= dt
        if enemy["timer"] <= 0:
            enemy["state"], enemy["timer"] = "chase", rng.uniform(3.5, 5.0)
    for other in near(enemy["x"], enemy["y"], 16):  # se separan: la horda no se apila en un punto
        if other is not enemy:
            ox, oy = enemy["x"] - other["x"], enemy["y"] - other["y"]
            d2 = ox * ox + oy * oy
            if 0 < d2 < 196:
                d = math.sqrt(d2)
                push = (14 - d) * 6
                vx += ox / d * push
                vy += oy / d * push
    vx += enemy["kx"]
    vy += enemy["ky"]
    enemy["kx"] *= max(0.0, 1 - 8 * dt)
    enemy["ky"] *= max(0.0, 1 - 8 * dt)
    if data.get("flying"):
        enemy["x"] = min(mundo.WORLD_W - 30, max(30, enemy["x"] + vx * dt))
        enemy["y"] = min(mundo.WORLD_H - 30, max(30, enemy["y"] + vy * dt))
    else:
        enemy["x"], enemy["y"] = mundo.move(enemy["x"], enemy["y"], vx * dt, vy * dt, data["radius"] * 0.7)
    if distance < data["radius"] + HUNTER["radius"] and state != "windup":
        hurt_hunter(data["damage"], enemy["x"])


def damage(enemy, amount, from_x, from_y, knockback):
    """Un golpe a una criatura. Devuelve si la ha matado."""
    if enemy["dead"]:
        return False
    critical = rng.random() < stat("crit")
    amount = amount * stat("damage") * (2 if critical else 1)
    enemy["health"] -= amount
    enemy["flash"] = 0.08
    enemy["hurt"], enemy["hurt_side"] = animacion.LENGTH["hurt"], 1 if from_x > enemy["x"] else -1
    dx, dy = enemy["x"] - from_x, enemy["y"] - from_y
    d = math.hypot(dx, dy) or 1
    weight = 0.35 if ENEMIES[enemy["kind"]].get("heavy") else 1.0
    enemy["kx"], enemy["ky"] = dx / d * knockback * weight, dy / d * knockback * weight
    blood.emit(4, enemy["x"], enemy["y"] - 8)
    if len(numbers) < 40:
        numbers.append({"x": enemy["x"], "y": enemy["y"] - 22, "text": str(round(amount)), "time": 0.5,
                        "crit": critical})
    if enemy["health"] <= 0:
        kill(enemy)
        return True
    if run["time"] - run["last_kill_sound"] > 0.05:
        recursos.play("hit", pan_of(enemy["x"]))
    return False


def kill(enemy):
    """Una eliminación: confirmar → racha → puntos → experiencia → avisos (§19.3)."""
    if enemy["dead"]:
        return
    enemy["dead"] = True
    data = ENEMIES[enemy["kind"]]
    if len(corpses) < 60:
        corpses.append({"sprite": data["sprite"], "x": enemy["x"], "y": enemy["y"], "time": 0.0,
                        "facing": -1 if enemy["x"] > hunter["x"] else 1, "flying": data.get("flying", False)})
    rank = reglas.combo_kill(combo)
    event = BLOOD_MOON["points"] if moon_active() else 1.0
    run["score"] += reglas.kill_points(data["points"], reglas.multiplier(combo), event)
    run["kills"] += 1
    if len(gems) < MAX_GEMS:
        gems.append({"x": enemy["x"], "y": enemy["y"] - 4, "xp": data["xp"], "pull": False})
    else:
        gain_xp(data["xp"])
    if data.get("heavy") and rng.random() < (1.0 if data.get("elite") else 0.25):
        vials.append({"x": enemy["x"] + 8, "y": enemy["y"], "time": 25.0})
    blood.emit(14 if data.get("heavy") else 8, enemy["x"], enemy["y"] - 8)
    if len(stains) > 70:
        stains.pop(0)
    stains.append((enemy["x"], enemy["y"], rng.uniform(4, 9)))
    if data.get("heavy"):
        run["stop"] = 0.06  # una pausa mínima: el golpe pesa
        add_shake(0.3)
        recursos.play("heavy", pan_of(enemy["x"]))
    elif run["time"] - run["last_kill_sound"] > 0.05:
        recursos.play("kill", pan_of(enemy["x"]))
    run["last_kill_sound"] = run["time"]
    if data.get("elite"):
        run["elites"] += 1
        say("NOBLE ABATIDO", 2, reglas.phrase(announcer, "elite_down", rng), GOLD)
    elif rank:
        say(rank, 2, f"×{reglas.multiplier(combo):g} PUNTUACIÓN · " + reglas.phrase(announcer, "rank", rng), GOLD)
        recursos.play("announce")
    elif not run["first_blood"]:
        say("PRIMERA SANGRE", 1, reglas.phrase(announcer, "first_blood", rng))
    run["first_blood"] = True


def gain_xp(amount):
    hunter["xp"] += amount
    while hunter["xp"] >= xp_for_level(hunter["level"]):
        hunter["xp"] -= xp_for_level(hunter["level"])
        hunter["level"] += 1
        hunter["pending"] += 1


# --- El cazador -------------------------------------------------------------------------


pad_aim = None  # ángulo del último apuntado con mando; None mientras manda el ratón


def aim_point():
    """Dónde apunta: la palanca derecha; si está quieta, hacia donde camina con la
    izquierda; si tampoco, hacia lo último apuntado con mando. El ratón manda en
    cuanto se mueve."""
    global pad_aim
    for x_axis, y_axis in (("rightx", "righty"), ("leftx", "lefty")):
        x, y = px.gamepad.get_axis(x_axis), px.gamepad.get_axis(y_axis)
        if x * x + y * y > 0.15:
            pad_aim = math.atan2(y, x)
            break
    if pad_aim is not None:
        return hunter["x"] + math.cos(pad_aim) * 100, hunter["y"] - 8 + math.sin(pad_aim) * 100
    mx, my = px.mouse.get_position()
    return mx + camera[0], my + camera[1]


def swing():
    """Espada: un arco delante del cazador; cada criatura recibe un solo golpe por tajo."""
    weapon = WEAPONS["sword"]
    hunter["pose"], hunter["swing"], hunter["sword_cd"] = "sword", 0.16, stat("sword_interval")
    reach, half = stat("reach"), stat("arc") / 2
    x, y, aim = hunter["x"], hunter["y"] - 8, hunter["aim"]
    slashes.append({"x": x + math.cos(aim) * reach * 0.55, "y": y + math.sin(aim) * reach * 0.55, "angle": aim,
                    "time": 0.14, "scale": reach / WEAPONS["sword"]["reach"]})
    recursos.play("slash")
    killed = 0
    for enemy in near(x, y, reach + 14):
        dx, dy = enemy["x"] - x, enemy["y"] - 6 - y
        distance = math.hypot(dx, dy)
        difference = (math.atan2(dy, dx) - aim + math.pi) % math.tau - math.pi
        if distance <= reach + ENEMIES[enemy["kind"]]["radius"] and (abs(difference) <= half or distance < 12):
            sparks.emit(3, enemy["x"], enemy["y"] - 8)
            killed += damage(enemy, weapon["damage"], hunter["x"], hunter["y"], weapon["knockback"])
    if killed >= 5:
        say(f"¡{killed} DE UN TAJO!", 0, reglas.phrase(announcer, "multi", rng), IVORY)


def shoot():
    weapon = WEAPONS["crossbow"]
    if hunter["reload"] > 0:
        return
    if hunter["ammo"] <= 0:
        start_reload()
        return
    hunter["pose"], hunter["bow_cd"], hunter["shot"] = "crossbow", weapon["interval"], animacion.LENGTH["shoot"]
    hunter["ammo"] -= 1
    count = 1 + hunter["upgrades"].get("double", 0)
    for i in range(count):
        angle = hunter["aim"] + (i - (count - 1) / 2) * 0.12
        bolts.append({"x": hunter["x"] + math.cos(angle) * 12, "y": hunter["y"] - 10 + math.sin(angle) * 12,
                      "vx": math.cos(angle) * weapon["speed"], "vy": math.sin(angle) * weapon["speed"],
                      "angle": angle, "left": weapon["range"], "pierce": weapon["pierce"] +
                      hunter["upgrades"].get("pierce", 0), "hit": set()})
    recursos.play("bolt")
    if hunter["ammo"] == 0:
        start_reload()


def start_reload():
    if hunter["reload"] <= 0 and hunter["ammo"] < stat("magazine"):
        hunter["reload"] = stat("reload")
        recursos.play("reload")


def dodge():
    if hunter["dodge"] > 0 or hunter["stamina"] < HUNTER["dodge_cost"] or hunter["dead"]:
        return
    mx, my = move_input()
    if mx == my == 0:
        mx, my = math.cos(hunter["aim"]), math.sin(hunter["aim"])
    hunter["dodge"], hunter["dodge_dir"] = HUNTER["dodge_time"], (mx, my)
    hunter["stamina"] -= HUNTER["dodge_cost"]
    hunter["stamina_wait"] = HUNTER["stamina_wait"]
    dust.emit(8, hunter["x"], hunter["y"])
    recursos.play("dodge")


def move_input():
    k = px.keyboard
    mx = (k.is_down("d") or k.is_down("right")) - (k.is_down("a") or k.is_down("left"))
    my = (k.is_down("s") or k.is_down("down")) - (k.is_down("w") or k.is_down("up"))
    mx += px.gamepad.get_axis("leftx")
    my += px.gamepad.get_axis("lefty")
    length = math.hypot(mx, my)
    if length > 1:  # en diagonal no se va más rápido (§22.1)
        mx, my = mx / length, my / length
    return mx, my


def update_hunter(dt):
    h = hunter
    for key in ("sword_cd", "bow_cd", "swing", "invulnerable", "flash", "shot", "hurt"):
        h[key] = max(0.0, h[key] - dt)
    ax, ay = aim_point()
    h["aim"] = math.atan2(ay - (h["y"] - 8), ax - h["x"])
    h["facing"] = 1 if math.cos(h["aim"]) >= 0 else -1
    if h["reload"] > 0:
        h["reload"] -= dt
        if h["reload"] <= 0:
            h["reload"], h["ammo"] = 0.0, stat("magazine")
    if h["dodge"] > 0:
        h["dodge"] -= dt
        dx, dy = h["dodge_dir"]
        h["x"], h["y"] = mundo.move(h["x"], h["y"], dx * HUNTER["dodge_speed"] * dt,
                                    dy * HUNTER["dodge_speed"] * dt, HUNTER["radius"])
    else:
        mx, my = move_input()
        speed = stat("speed")
        h["moving"] = bool(mx or my)
        h["x"], h["y"] = mundo.move(h["x"], h["y"], mx * speed * dt, my * speed * dt, HUNTER["radius"])
        if h["moving"]:
            h["walk"] += dt * 10
    h["stamina_wait"] = max(0.0, h["stamina_wait"] - dt)
    if h["stamina_wait"] == 0:
        h["stamina"] = min(h["max_stamina"], h["stamina"] + stat("stamina_regen") * dt)
    if (px.mouse.is_down(1) or px.gamepad.get_axis("triggerright") > 0.5) and h["sword_cd"] == 0:
        swing()
    if (px.mouse.is_down(2) or px.gamepad.get_axis("triggerleft") > 0.5) and h["bow_cd"] == 0:
        shoot()


# --- Proyectiles, recogidas y acontecimientos ---------------------------------------------


def update_bolts(dt):
    for bolt in bolts:
        step = math.hypot(bolt["vx"], bolt["vy"]) * dt
        bolt["x"] += bolt["vx"] * dt
        bolt["y"] += bolt["vy"] * dt
        bolt["left"] -= step
        if mundo.blocked(bolt["x"], bolt["y"] + 8):
            bolt["left"] = 0
            sparks.emit(4, bolt["x"], bolt["y"])
            continue
        for enemy in near(bolt["x"], bolt["y"] + 8, 14):
            if enemy["id"] in bolt["hit"] or enemy["dead"]:
                continue
            if math.hypot(enemy["x"] - bolt["x"], enemy["y"] - 8 - bolt["y"]) < ENEMIES[enemy["kind"]]["radius"] + 4:
                bolt["hit"].add(enemy["id"])
                damage(enemy, WEAPONS["crossbow"]["damage"], bolt["x"] - bolt["vx"], bolt["y"] - bolt["vy"],
                       WEAPONS["crossbow"]["knockback"])
                bolt["pierce"] -= 1
                if bolt["pierce"] <= 0:
                    bolt["left"] = 0
                    break
    bolts[:] = [b for b in bolts if b["left"] > 0]


def update_pickups(dt):
    for gem in gems:
        dx, dy = hunter["x"] - gem["x"], hunter["y"] - 6 - gem["y"]
        distance = math.hypot(dx, dy) or 1
        if distance < 46:
            gem["pull"] = True
        if gem["pull"]:
            gem["x"] += dx / distance * 260 * dt
            gem["y"] += dy / distance * 260 * dt
        if distance < 9:
            gem["xp"], value = 0, gem["xp"]
            gain_xp(value)
            recursos.play("gem")
    gems[:] = [g for g in gems if g["xp"] > 0]
    for vial in vials:
        vial["time"] -= dt
        if math.hypot(hunter["x"] - vial["x"], hunter["y"] - vial["y"]) < 12:
            vial["time"] = 0
            hunter["health"] = min(hunter["max_health"], hunter["health"] + 25)
            say("AGUA BENDITA", 0, "La muerte tendrá que esperar.", (0.6, 0.8, 1.0))
            recursos.play("levelup")
    vials[:] = [v for v in vials if v["time"] > 0]


def update_events(dt):
    """Luna de Sangre, bono por minuto y frases de supervivencia (§10, §12, §13)."""
    if run["moon"] > 0:
        run["moon"] -= dt
        if run["moon"] <= 0:
            say("LA LUNA SE OCULTA", 1, "La noche sigue. Tu acero también.")
    elif run["time"] >= run["next_moon"]:
        run["moon"] = BLOOD_MOON["length"]
        run["next_moon"] = run["time"] + BLOOD_MOON["length"] + rng.uniform(*BLOOD_MOON["every"]) * 60
        say("— LA LUNA DE SANGRE —", 3, "Los muertos reclaman la noche. PUNTUACIÓN ×2", EMBER)
        recursos.play("toll")
    whole = int(run["time"] // 60)
    if whole > run["minute"]:
        run["minute"] = whole
        run["score"] += SURVIVAL_BONUS  # sin multiplicador: no se premia quedarse quieto
        if whole in SURVIVAL_PHRASES:
            say(f"{whole} MINUTOS CON VIDA", 1, SURVIVAL_PHRASES[whole], IVORY)


# --- Bucle ---------------------------------------------------------------------------------


def update(dt):
    if hunter["dead"]:
        hunter["dead"] += dt
        run["time_dead"] = hunter["dead"]
        for system in (blood, sparks, dust):
            system.update(dt * 0.4)
        reglas.announcer_tick(announcer, dt)
        if hunter["dead"] > 2.2 and not run["finished"]:
            finish("completed")
        return
    if run["stop"] > 0:  # pausa de impacto
        run["stop"] -= dt
        return
    run["time"] += dt
    update_hunter(dt)
    rebuild_grid()
    for enemy in enemies:
        update_enemy(enemy, dt)
    update_bolts(dt)
    enemies[:] = [e for e in enemies if not e["dead"]]
    update_pickups(dt)
    broken = reglas.combo_tick(combo, dt)
    if broken >= 10:
        say("RACHA ROTA", 0, reglas.phrase(announcer, "broken", rng), (0.6, 0.58, 0.56))
    update_events(dt)
    spawn_horde(dt)
    for slash in slashes:
        slash["time"] -= dt
    slashes[:] = [s for s in slashes if s["time"] > 0]
    for corpse in corpses:
        corpse["time"] += dt
    corpses[:] = [c for c in corpses if c["time"] < CORPSE_TIME]
    for number in numbers:
        number["time"] -= dt
        number["y"] -= 26 * dt
    numbers[:] = [n for n in numbers if n["time"] > 0]
    for system in (blood, sparks, dust):
        system.update(dt)
    reglas.announcer_tick(announcer, dt)
    run["shake"] = max(0.0, run["shake"] - 1.6 * dt)
    run["red"] = max(0.0, run["red"] - dt)
    tx, ty = hunter["x"] - WIDTH / 2, hunter["y"] - 8 - HEIGHT / 2
    camera[0] += (tx - camera[0]) * min(1, 10 * dt)
    camera[1] += (ty - camera[1]) * min(1, 10 * dt)
    camera[0] = max(0, min(mundo.WORLD_W - WIDTH, camera[0]))
    camera[1] = max(0, min(mundo.WORLD_H - HEIGHT, camera[1]))
    if hunter["pending"] > 0:
        import mejora  # aquí para no importarse en círculo: mejora vuelve a esta escena
        px.scene.push(mejora)


def finish(status):
    """Cierra la cacería una sola vez y la guarda en el Salón (§20.4)."""
    if run["finished"]:
        return run["saved"]
    run["finished"] = True
    record = {
        "run_id": run["id"], "player_name": run["name"], "scenario_id": run["scenario"],
        "score": int(run["score"]), "survival_ms": int(run["time"] * 1000), "kills": run["kills"],
        "bosses_defeated": run["elites"], "level_reached": hunter["level"], "max_combo": combo["best"],
        "title_id": reglas.title_for(run["score"]),
        "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "rules_version": RULES_VERSION, "status": status, "seed": run["seed"],
    }
    runs_before = registro.load_runs()
    record["saved"] = registro.save_run(record)
    record["record"] = registro.records_beaten(runs_before, record) if status == "completed" else None
    run["saved"] = record
    if status == "completed":
        import resultado
        px.scene.push(resultado, record)
    return record


def keypressed(key):
    if key == "escape":
        import pausa
        px.scene.push(pausa)
    elif key == "space":
        dodge()
    elif key == "r":
        start_reload()


def mousemoved(x, y, dx, dy):
    global pad_aim
    pad_aim = None


def gamepadpressed(gamepad, button):
    if button == "start":
        import pausa
        px.scene.push(pausa)
    elif button == "a":
        dodge()
    elif button == "x":
        start_reload()


# --- Dibujo ----------------------------------------------------------------------------


CORPSE_TIME = 1.1  # cae (0,6 s) y se hunde en el suelo


def draw_corpse(corpse):
    t = corpse["time"]
    sink = 1.0 if t < 0.6 else max(0.05, 1 - (t - 0.6) / (CORPSE_TIME - 0.6))
    y = corpse["y"] - (max(0.0, 6 - t * 20) if corpse["flying"] else 0)  # el murciélago cae al suelo
    animacion.draw(corpse["sprite"], "dead", t, corpse["x"], y, corpse["facing"], sink=sink)


def draw_enemy(enemy):
    data = ENEMIES[enemy["kind"]]
    facing = -1 if enemy["x"] > hunter["x"] else 1
    direction = animacion.direction_of(math.atan2(hunter["y"] - enemy["y"], hunter["x"] - enemy["x"]))
    lift = 6 + abs(math.sin(enemy["phase"] * 0.5)) * 1.5 if data.get("flying") else 0
    if enemy.get("hurt", 0) > 0:
        action, time = "hurt", animacion.LENGTH["hurt"] - enemy["hurt"]
    elif enemy["state"] == "windup":  # se prepara antes de golpear: el aviso
        action, time = "windup", (1 - enemy["timer"] / enemy["windup"]) * animacion.LENGTH["windup"]
    elif enemy["state"] == "dash":
        action, time = "dash", animacion.LENGTH["dash"] - enemy["timer"]
    elif data.get("flying"):
        action, time = "idle", enemy["phase"] / 2
    else:
        action, time = "walk", enemy["phase"] / 10 * enemy["speed"] / 40
    animacion.draw(data["sprite"], action, time, enemy["x"], enemy["y"] - lift, facing, enemy["flash"] > 0,
                   direction, enemy.get("hurt_side", 1))


def draw_floor():
    """Lo que queda bajo la oscuridad: el suelo, la sangre derramada y las sombras."""
    mundo.draw()
    px.graphics.set_color(0.25, 0.02, 0.04, 0.55)
    for x, y, r in stains:
        px.graphics.ellipse("fill", x, y, r, r * 0.5)
    px.graphics.set_color(0, 0, 0, 0.45)
    for enemy in enemies:
        r = ENEMIES[enemy["kind"]]["radius"]
        lift = 10 if ENEMIES[enemy["kind"]].get("flying") else 0
        px.graphics.ellipse("fill", enemy["x"], enemy["y"] + lift, r, r * 0.4)
    px.graphics.ellipse("fill", hunter["x"], hunter["y"], 9, 3.5)


def draw_world():
    """Encima de la oscuridad, para que el combate se lea siempre (§6.2): figuras,
    avisos de peligro, recogidas y efectos."""
    t = run["time"]
    mundo.draw_flames(t)
    for vial in vials:
        bob = math.sin(t * 4) * 1.5
        px.graphics.set_color(0.55, 0.75, 1.0)
        px.graphics.rectangle("fill", vial["x"] - 3, vial["y"] - 8 + bob, 6, 7)
        px.graphics.set_color(0.9, 0.9, 1.0)
        px.graphics.rectangle("fill", vial["x"] - 1, vial["y"] - 11 + bob, 2, 3)
    for gem in gems:
        size = 2 + min(3, gem["xp"])
        px.graphics.set_color(0.85, 0.08, 0.15)
        px.graphics.polygon("fill", [(gem["x"], gem["y"] - size), (gem["x"] + size * 0.7, gem["y"]),
                                     (gem["x"], gem["y"] + size), (gem["x"] - size * 0.7, gem["y"])])
    for enemy in enemies:  # avisos de los golpes pesados
        if enemy["state"] == "windup":
            alpha = 0.25 + 0.35 * (1 - enemy["timer"] / 0.75)
            px.graphics.set_color(0.8, 0.05, 0.08, alpha)
            if ENEMIES[enemy["kind"]].get("slam"):
                px.graphics.ellipse("fill", enemy["x"], enemy["y"], 40, 26)
            else:
                px.graphics.line(enemy["x"], enemy["y"], enemy["x"] + enemy["tx"] * 140, enemy["y"] + enemy["ty"] * 140)
    for corpse in corpses:
        draw_corpse(corpse)
    figures = sorted(enemies, key=lambda e: e["y"])
    hunter_drawn = False
    px.graphics.set_color(1, 1, 1)
    for enemy in figures:
        if not hunter_drawn and enemy["y"] > hunter["y"]:
            draw_hunter()
            hunter_drawn = True
        draw_enemy(enemy)
    if not hunter_drawn:
        draw_hunter()
    px.graphics.set_blend_mode("add")
    for slash in slashes:
        grow = 1 + (0.14 - slash["time"]) * 3
        image = recursos.images["slash"]
        px.graphics.draw(image, slash["x"], slash["y"], angle=slash["angle"], scale_x=grow * slash["scale"],
                         origin_x=image.width / 2, origin_y=image.height / 2)
    for bolt in bolts:
        image = recursos.images["bolt"]
        px.graphics.draw(image, bolt["x"], bolt["y"], angle=bolt["angle"], origin_x=image.width - 4,
                         origin_y=image.height / 2)
    px.graphics.draw(sparks)
    px.graphics.set_blend_mode("alpha")
    px.graphics.draw(blood)
    px.graphics.draw(dust)
    for number in numbers:
        interfaz.text(number["text"], number["x"] - 8, number["y"], 10,
                      GOLD if number["crit"] else IVORY, "center", 16, min(1, number["time"] * 3))


def hunter_action(h):
    """Qué está haciendo el cazador y desde cuándo: (acción, segundos)."""
    if h["dead"]:
        return "dead", h["dead"]
    if h["hurt"] > 0:
        return "hurt", animacion.LENGTH["hurt"] - h["hurt"]
    if h["dodge"] > 0:
        return "dodge", HUNTER["dodge_time"] - h["dodge"]
    if h["swing"] > 0:
        return "attack", animacion.LENGTH["attack"] - h["swing"]
    if h["shot"] > 0:
        return "shoot", animacion.LENGTH["shoot"] - h["shot"]
    if h["moving"]:
        return "walk", h["walk"] / 10
    return "idle", run["time"]


def draw_hunter():
    h = hunter
    if not h["dead"] and h["invulnerable"] > 0 and int(h["invulnerable"] * 20) % 2 and h["flash"] == 0:
        return  # parpadeo mientras no puede recibir daño
    action, time = hunter_action(h)
    animacion.draw("hunter_" + h["pose"], action, time, h["x"], h["y"], h["facing"], h["flash"] > 0,
                   animacion.direction_of(h["aim"]), h["hurt_side"])


def draw_light():
    """Oscuridad con la luz de las antorchas, las ventanas y el cazador (PyPex 0.10: canvas)."""
    moon = moon_active()
    ambient = (0.5, 0.3, 0.33) if moon else (0.38, 0.38, 0.5)
    dark.clear(*ambient, 1)
    px.graphics.set_canvas(dark)
    px.graphics.set_blend_mode("add")
    light = recursos.images["light"]
    t = run["time"]
    for i, (x, y, radius, rgb) in enumerate(mundo.lights):
        sx, sy = x - camera[0], y - camera[1]
        if -radius < sx < WIDTH + radius and -radius < sy < HEIGHT + radius:
            flicker = 1 + 0.06 * math.sin(t * 9 + i * 2.1)
            scale = radius / 64 * flicker
            px.graphics.draw(light, sx, sy, scale_x=scale, origin_x=64, origin_y=64)
    px.graphics.draw(light, hunter["x"] - camera[0], hunter["y"] - 10 - camera[1], scale_x=1.9, origin_x=64, origin_y=64)
    for slash in slashes:
        px.graphics.draw(light, slash["x"] - camera[0], slash["y"] - camera[1], scale_x=0.5, origin_x=64, origin_y=64)
    px.graphics.set_blend_mode("alpha")
    px.graphics.set_canvas()
    px.graphics.set_blend_mode("multiply")
    px.graphics.draw(dark)
    px.graphics.set_blend_mode("alpha")


def draw():
    shake = run["shake"] ** 2 * 6
    ox = math.sin(run["time"] * 47) * shake
    oy = math.cos(run["time"] * 39) * shake
    px.graphics.push()
    px.graphics.translate(-round(camera[0] + ox), -round(camera[1] + oy))
    draw_floor()
    px.graphics.pop()
    draw_light()
    px.graphics.push()
    px.graphics.translate(-round(camera[0] + ox), -round(camera[1] + oy))
    draw_world()
    px.graphics.pop()
    if run["red"] > 0:
        px.graphics.set_color(0.7, 0.0, 0.05, run["red"] * 0.6)
        px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    if hunter["dead"]:
        interfaz.veil(min(0.6, hunter["dead"] * 0.3))
    draw_hud()


def draw_hud():
    h = hunter
    t = run["time"]
    # Arriba a la izquierda: retrato, salud y resistencia.
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(recursos.images["portrait"], 4, 4)
    low = 0 < h["health"] < 0.25 * h["max_health"]
    if low:  # el borde se ve sin apartar la vista del combate; late solo si hay destellos
        beat = 0.75 + 0.25 * math.sin(t * 6) if estado.settings["flashes"] else 0.75
        interfaz.color(BLOOD, 0.7 * beat)
        for x, y, width, height in ((0, 0, WIDTH, 4), (0, HEIGHT - 4, WIDTH, 4), (0, 4, 4, HEIGHT - 8),
                                    (WIDTH - 4, 4, 4, HEIGHT - 8)):
            px.graphics.rectangle("fill", x, y, width, height)
        interfaz.text("SALUD CRÍTICA", 50, 31, 10, EMBER)
    interfaz.bar(50, 10, 120, 9, h["health"] / h["max_health"], BLOOD)
    interfaz.text(f"{math.ceil(h['health'])} / {h['max_health']}", 50, 9, 10, IVORY, "center", 120)
    interfaz.bar(50, 22, 90, 5, h["stamina"] / h["max_stamina"], FIRE if h["stamina"] >= HUNTER["dodge_cost"] else ASH)
    interfaz.color(IVORY)  # la marca de lo que cuesta esquivar
    px.graphics.rectangle("fill", 50 + 90 * HUNTER["dodge_cost"] / h["max_stamina"], 21, 1, 7)
    # Arriba en el centro: tiempo y noche.
    interfaz.panel(WIDTH / 2 - 42, 3, 84, 30, 0.7)
    interfaz.text(interfaz.clock(t), WIDTH / 2 - 42, 5, 18, IVORY, "center", 84)
    interfaz.text("LUNA DE SANGRE" if moon_active() else f"NOCHE {1 + int(t // 300)}",
                  WIDTH / 2 - 42, 23, 10, EMBER if moon_active() else SILVER, "center", 84)
    # Arriba a la derecha: escenario, eliminaciones y puntos.
    interfaz.text(SCENARIOS[run["scenario"]]["name"].upper(), WIDTH - 206, 5, 12, IVORY, "right", 200)
    px.graphics.set_color(1, 1, 1)
    recursos.font(12)
    kills = str(run["kills"])
    px.graphics.draw(recursos.images["icon_skull"], WIDTH - 24 - recursos.fonts[12].measure(kills)[0], 21)
    interfaz.text(kills, WIDTH - 106, 21, 12, IVORY, "right", 100)
    interfaz.text(f"{interfaz.number(run['score'])} PTS", WIDTH - 206, 37, 14, GOLD, "right", 200)
    if moon_active():
        interfaz.text(f"×2  {interfaz.clock(run['moon'])}", WIDTH - 206, 55, 12, EMBER, "right", 200)
    # La racha, arriba en el centro y pequeña: nunca tapa al cazador (§11.4).
    if combo["count"] >= 2:
        y = 40
        interfaz.text(f"{combo['count']} COMBO", WIDTH / 2 - 60, y, 14, IVORY, "center", 120)
        interfaz.text(f"×{reglas.multiplier(combo):g}", WIDTH / 2 - 60, y + 15, 12, GOLD, "center", 120)
        interfaz.bar(WIDTH / 2 - 30, y + 30, 60, 3, combo["timer"] / 4.0, GOLD)
    # Abajo a la izquierda: armas. Abajo en el centro: nivel.
    for i, (icon, key, active) in enumerate((("icon_sword", "IZQ" if pad_aim is None else "RT", h["pose"] == "sword"),
                                             ("icon_crossbow", "DER" if pad_aim is None else "LT",
                                              h["pose"] == "crossbow"))):
        x = 6 + i * 32
        px.graphics.set_color(1, 1, 1)
        px.graphics.draw(recursos.images[icon], x, HEIGHT - 32)
        if active:
            interfaz.color(GOLD, 0.8)
            px.graphics.rectangle("line", x - 1, HEIGHT - 33, 28, 28)
        interfaz.text(key, x, HEIGHT - 44, 10, SILVER, "center", 26)
    if h["reload"] > 0:
        interfaz.text("RECARGANDO", 70, HEIGHT - 24, 12, GOLD)
    else:
        interfaz.text(f"{h['ammo']}/{stat('magazine')} virotes", 70, HEIGHT - 24, 12, IVORY)
    interfaz.bar(WIDTH / 2 - 110, HEIGHT - 14, 220, 7, h["xp"] / xp_for_level(h["level"]), (0.45, 0.2, 0.6))
    interfaz.text(f"NIVEL {h['level']}", WIDTH / 2 - 110, HEIGHT - 28, 12, IVORY, "center", 220)
    draw_announcements()


def draw_announcements():
    """Banda principal arriba y secundaria debajo, sin tapar el centro (§12.3)."""
    for band, y in (("main", 86), ("second", 120)):
        shown = announcer[band]
        if not shown:
            continue
        fade = min(1.0, shown["time"] * 3, (shown["length"] - shown["time"]) * 8 + 0.2)
        rgb = shown["color"] or IVORY
        big = 18 if band == "main" and shown["priority"] >= 2 else 14
        interfaz.color(ASH, 0.0)
        interfaz.text(f"— {shown['title']} —" if shown["priority"] >= 2 else shown["title"],
                      0, y, big, rgb, "center", WIDTH, fade)
        if shown["line"]:
            interfaz.text(shown["line"], 0, y + big + 4, 10, IVORY, "center", WIDTH, fade * 0.9)
