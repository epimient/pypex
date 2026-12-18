"""The Blood Hunt, paso 6: la noche. Oscuridad con luces y la Luna de Sangre.

WASD o flechas: moverse. Ratón: apuntar. Clic izquierdo: espada.
Clic derecho: ballesta. 1, 2 o 3: elegir mejora. R: otra cacería. Esc: salir.
"""

import math
import random

import pypex as px

WIDTH, HEIGHT = 640, 360
MAP_W, MAP_H = 1280, 720   # la plaza es mayor que la pantalla: la cámara sigue al cazador
TILE = 32

HUNTER = {"health": 100, "speed": 105, "radius": 7, "invulnerable_after_hit": 0.7}
VILLAGER = {"health": 22, "speed": 40, "damage": 8, "radius": 7, "points": 10, "xp": 1}
SWORD = {"damage": 15, "interval": 0.36, "reach": 34, "arc": 120, "knockback": 150}
CROSSBOW = {"damage": 20, "interval": 0.28, "speed": 430, "range": 330, "knockback": 70}
SPAWN = {"rate": 2.0, "rate_growth": 0.4, "alive": 45, "alive_growth": 10, "alive_max": 100}

COMBO_WINDOW = 4.0  # segundos sin eliminar antes de que se rompa
COMBO_RANKS = [  # (eliminaciones, multiplicador, anuncio)
    (0, 1.0, ""),
    (5, 1.2, "LA CACERÍA HA COMENZADO"),
    (10, 1.5, "SED DE JUSTICIA"),
    (25, 2.0, "VERDUGO DE LA NOCHE"),
    (50, 3.0, "FRENESÍ CARMESÍ"),
    (100, 5.0, "MASACRE SAGRADA"),
]

UPGRADES = {
    "silver": {"name": "Plata afilada", "text": "+20 % de daño con todas las armas.", "max": 5},
    "wide": {"name": "Corte amplio", "text": "La espada llega un 15 % más lejos.", "max": 4},
    "quick": {"name": "Mano rápida", "text": "La espada ataca un 12 % más rápido.", "max": 4},
    "double": {"name": "Virote doble", "text": "La ballesta dispara un virote más.", "max": 2},
    "vigor": {"name": "Vigor", "text": "+20 de salud máxima y cura 20.", "max": 5},
    "feet": {"name": "Pies ligeros", "text": "+8 % de velocidad.", "max": 3},
}

MOON = {"first": 60, "every": 90, "length": 30, "points": 2.0, "spawn": 1.5}  # segundos; antes que en el juego
TORCHES = [(420, 250), (860, 250), (420, 470), (860, 470), (640, 140), (640, 580)]


def load():
    global hunter_image, villager, villager_flash, slash, bolt, light, dark, big, small
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    px.graphics.set_background_color(0.035, 0.043, 0.07)
    hunter_image = px.graphics.new_sprite("assets/hunter_sword.png")
    villager = px.graphics.new_sprite("assets/villager.png")
    villager_flash = px.graphics.new_sprite("assets/villager_flash.png")  # la misma figura, en blanco
    slash = px.graphics.new_sprite("assets/slash.png")
    bolt = px.graphics.new_sprite("assets/bolt.png")
    light = px.graphics.new_sprite("assets/light.png")
    dark = px.graphics.new_canvas(WIDTH, HEIGHT)
    big, small = px.graphics.new_font(size=28), px.graphics.new_font()
    new_game()


def new_game():
    global hunter, enemies, bolts, gems, combo, run, camera
    hunter = {"x": MAP_W / 2, "y": MAP_H / 2, "aim": 0.0, "health": HUNTER["health"],
              "max_health": HUNTER["health"], "invulnerable": 0.0, "sword_cd": 0.0, "bow_cd": 0.0,
              "swing": 0.0, "xp": 0, "level": 1, "upgrades": {}}
    enemies, bolts, gems = [], [], []
    combo = {"count": 0, "timer": 0.0, "rank": 0}
    run = {"state": "hunt", "time": 0.0, "debt": 0.0, "score": 0, "kills": 0, "banner": "",
           "banner_time": 0.0, "choices": [], "moon": 0.0, "next_moon": MOON["first"]}
    camera = [0.0, 0.0]


def keypressed(key):
    if key == "escape":
        px.quit()
    elif run["state"] == "upgrade" and key in ("1", "2", "3") and int(key) <= len(run["choices"]):
        choose(int(key) - 1)
    elif run["state"] == "over" and key == "r":
        new_game()


# --- El cazador -------------------------------------------------------------------------


def move_input():
    k = px.keyboard
    mx = (k.is_down("d") or k.is_down("right")) - (k.is_down("a") or k.is_down("left"))
    my = (k.is_down("s") or k.is_down("down")) - (k.is_down("w") or k.is_down("up"))
    length = math.hypot(mx, my)
    if length > 1:  # en diagonal no se va más rápido
        mx, my = mx / length, my / length
    return mx, my


def stat(name):
    """Una cifra del cazador con sus mejoras."""
    level = hunter["upgrades"]
    if name == "damage":
        return 1 + 0.2 * level.get("silver", 0)
    if name == "reach":
        return SWORD["reach"] * (1 + 0.15 * level.get("wide", 0))
    if name == "sword_interval":
        return SWORD["interval"] * 0.88 ** level.get("quick", 0)
    if name == "speed":
        return HUNTER["speed"] * 1.08 ** level.get("feet", 0)
    raise ValueError(name)


def update_hunter(dt):
    for key in ("invulnerable", "sword_cd", "bow_cd", "swing"):
        hunter[key] = max(0.0, hunter[key] - dt)
    mx, my = move_input()
    hunter["x"] = min(max(hunter["x"] + mx * stat("speed") * dt, 16), MAP_W - 16)
    hunter["y"] = min(max(hunter["y"] + my * stat("speed") * dt, 24), MAP_H - 8)
    mouse_x, mouse_y = px.mouse.get_position()  # en la pantalla; el mundo está desplazado por la cámara
    hunter["aim"] = math.atan2(mouse_y + camera[1] - (hunter["y"] - 8), mouse_x + camera[0] - hunter["x"])
    if px.mouse.is_down(1) and hunter["sword_cd"] == 0:
        swing()
    if px.mouse.is_down(2) and hunter["bow_cd"] == 0:
        shoot()


def hurt_hunter(amount):
    if hunter["invulnerable"] > 0:
        return
    hunter["health"] -= amount
    hunter["invulnerable"] = HUNTER["invulnerable_after_hit"]
    if hunter["health"] <= 0:
        hunter["health"] = 0
        run["state"] = "over"


def follow_camera():
    # la cámara centra al cazador sin salirse de la plaza
    camera[0] = min(max(hunter["x"] - WIDTH / 2, 0), MAP_W - WIDTH)
    camera[1] = min(max(hunter["y"] - HEIGHT / 2, 0), MAP_H - HEIGHT)


# --- Armas ------------------------------------------------------------------------------


def swing():
    """Espada: un arco delante del cazador."""
    hunter["sword_cd"], hunter["swing"] = stat("sword_interval"), 0.12
    x, y, aim = hunter["x"], hunter["y"] - 8, hunter["aim"]
    half = math.radians(SWORD["arc"]) / 2
    for enemy in enemies:
        dx, dy = enemy["x"] - x, enemy["y"] - 6 - y
        distance = math.hypot(dx, dy)
        difference = (math.atan2(dy, dx) - aim + math.pi) % math.tau - math.pi
        if distance <= stat("reach") + VILLAGER["radius"] and (abs(difference) <= half or distance < 12):
            damage(enemy, SWORD["damage"], SWORD["knockback"])


def shoot():
    hunter["bow_cd"] = CROSSBOW["interval"]
    count = 1 + hunter["upgrades"].get("double", 0)
    for i in range(count):  # en abanico: 0,12 rad entre virotes
        angle = hunter["aim"] + (i - (count - 1) / 2) * 0.12
        bolts.append({"x": hunter["x"], "y": hunter["y"] - 10, "angle": angle, "left": CROSSBOW["range"]})


def update_bolts(dt):
    for shot in bolts:
        step = CROSSBOW["speed"] * dt
        shot["x"] += math.cos(shot["angle"]) * step
        shot["y"] += math.sin(shot["angle"]) * step
        shot["left"] -= step
        for enemy in enemies:
            if enemy["health"] > 0 and math.hypot(enemy["x"] - shot["x"], enemy["y"] - 8 - shot["y"]) < 10:
                damage(enemy, CROSSBOW["damage"], CROSSBOW["knockback"])
                shot["left"] = 0
                break
    bolts[:] = [shot for shot in bolts if shot["left"] > 0]


def damage(enemy, amount, knockback):
    if enemy["health"] <= 0:
        return  # ya cayó con otro golpe de este fotograma
    enemy["health"] -= amount * stat("damage")
    enemy["flash"] = 0.08
    dx, dy = enemy["x"] - hunter["x"], enemy["y"] - hunter["y"]
    distance = math.hypot(dx, dy) or 1
    enemy["kx"], enemy["ky"] = dx / distance * knockback, dy / distance * knockback
    if enemy["health"] <= 0:
        kill(enemy)


# --- La horda ---------------------------------------------------------------------------


def spawn_point():
    """Un punto fuera de la vista, para que nadie aparezca delante del cazador."""
    angle = random.uniform(0, math.tau)
    distance = random.uniform(380, 440)
    x = min(max(hunter["x"] + math.cos(angle) * distance, 8), MAP_W - 8)
    y = min(max(hunter["y"] + math.sin(angle) * distance, 8), MAP_H - 8)
    return x, y


def spawn_horde(dt):
    """Nunca hay una última oleada: cada minuto llegan más y caben más a la vez."""
    minutes = run["time"] / 60
    moon = MOON["spawn"] if run["moon"] > 0 else 1.0
    run["debt"] += (SPAWN["rate"] + SPAWN["rate_growth"] * minutes) * moon * dt
    alive = min(SPAWN["alive"] + SPAWN["alive_growth"] * minutes, SPAWN["alive_max"])
    while run["debt"] >= 1 and len(enemies) < alive:
        run["debt"] -= 1
        x, y = spawn_point()
        enemies.append({"x": x, "y": y, "health": VILLAGER["health"], "flash": 0.0, "kx": 0.0, "ky": 0.0,
                        "speed": VILLAGER["speed"] * random.uniform(0.9, 1.1)})
    run["debt"] = min(run["debt"], 8.0)  # con la horda llena no se acumula una avalancha


def update_enemy(enemy, dt):
    dx, dy = hunter["x"] - enemy["x"], hunter["y"] - enemy["y"]
    distance = math.hypot(dx, dy) or 1
    enemy["flash"] = max(0.0, enemy["flash"] - dt)
    vx, vy = dx / distance * enemy["speed"], dy / distance * enemy["speed"]
    for other in enemies:  # se apartan unos de otros para no amontonarse en un punto
        ox, oy = enemy["x"] - other["x"], enemy["y"] - other["y"]
        if other is not enemy and ox * ox + oy * oy < 14 * 14:
            vx, vy = vx + ox * 4, vy + oy * 4
    enemy["x"] += (vx + enemy["kx"]) * dt
    enemy["y"] += (vy + enemy["ky"]) * dt
    calm = max(0.0, 1 - 8 * dt)  # el retroceso se apaga en una décima de segundo
    enemy["kx"], enemy["ky"] = enemy["kx"] * calm, enemy["ky"] * calm
    if distance < VILLAGER["radius"] + HUNTER["radius"]:
        hurt_hunter(VILLAGER["damage"])


# --- Rachas y puntos --------------------------------------------------------------------


def multiplier():
    return COMBO_RANKS[combo["rank"]][1]


def announce(text):
    run["banner"], run["banner_time"] = text, 2.0


def kill(enemy):
    combo["count"] += 1
    combo["timer"] = COMBO_WINDOW
    for rank, (needed, _, title) in enumerate(COMBO_RANKS):
        if combo["count"] >= needed and rank > combo["rank"]:
            combo["rank"] = rank
            announce(title)
    moon = MOON["points"] if run["moon"] > 0 else 1.0
    run["score"] += round(VILLAGER["points"] * multiplier() * moon)
    run["kills"] += 1
    gems.append({"x": enemy["x"], "y": enemy["y"] - 4, "xp": VILLAGER["xp"]})


def update_combo(dt):
    if combo["count"] == 0:
        return
    combo["timer"] -= dt
    if combo["timer"] <= 0:  # se rompe: el multiplicador vuelve a ×1, los puntos se quedan
        combo["count"], combo["rank"] = 0, 0


# --- Experiencia y mejoras --------------------------------------------------------------


def xp_for_level(level):
    """Experiencia necesaria para pasar de ``level`` al siguiente."""
    return 5 + 4 * (level - 1) + (level - 1) ** 2 // 3


def update_gems(dt):
    for gem in gems[:]:
        dx, dy = hunter["x"] - gem["x"], hunter["y"] - 6 - gem["y"]
        distance = math.hypot(dx, dy) or 1
        if distance < 60:  # el imán: las gemas cercanas vuelan hacia el cazador
            gem["x"] += dx / distance * 220 * dt
            gem["y"] += dy / distance * 220 * dt
        if distance < 8:
            gems.remove(gem)
            gain_xp(gem["xp"])


def gain_xp(amount):
    hunter["xp"] += amount
    if hunter["xp"] >= xp_for_level(hunter["level"]):
        hunter["xp"] -= xp_for_level(hunter["level"])
        hunter["level"] += 1
        offer_upgrades()


def offer_upgrades():
    options = [key for key, data in UPGRADES.items() if hunter["upgrades"].get(key, 0) < data["max"]]
    if options:  # con todo al máximo, se sigue cazando sin parar
        run["choices"] = random.sample(options, min(3, len(options)))
        run["state"] = "upgrade"


def choose(i):
    key = run["choices"][i]
    hunter["upgrades"][key] = hunter["upgrades"].get(key, 0) + 1
    if key == "vigor":
        hunter["max_health"] += 20
        hunter["health"] = min(hunter["max_health"], hunter["health"] + 20)
    run["state"] = "hunt"


# --- La noche ---------------------------------------------------------------------------


def update_moon(dt):
    if run["moon"] > 0:
        run["moon"] = max(0.0, run["moon"] - dt)
    elif run["time"] >= run["next_moon"]:
        run["moon"] = MOON["length"]
        run["next_moon"] = run["time"] + MOON["length"] + MOON["every"]
        announce("LUNA DE SANGRE")


def update(dt):
    run["banner_time"] = max(0.0, run["banner_time"] - dt)
    if run["state"] != "hunt":
        return  # mejora o derrota: el mundo se queda quieto
    run["time"] += dt
    update_hunter(dt)
    spawn_horde(dt)
    for enemy in enemies:
        update_enemy(enemy, dt)
    enemies[:] = [enemy for enemy in enemies if enemy["health"] > 0]
    update_bolts(dt)
    update_gems(dt)
    update_combo(dt)
    update_moon(dt)
    follow_camera()


# --- Dibujo -----------------------------------------------------------------------------


def draw_floor():
    first_col, first_row = int(camera[0]) // TILE, int(camera[1]) // TILE
    for row in range(first_row, min(first_row + HEIGHT // TILE + 2, MAP_H // TILE)):
        for col in range(first_col, min(first_col + WIDTH // TILE + 2, MAP_W // TILE)):
            shade = 0.2 if (row + col) % 2 else 0.17
            px.graphics.set_color(shade, shade, shade + 0.03)
            px.graphics.rectangle("fill", col * TILE, row * TILE, TILE - 1, TILE - 1)
    for x, y in TORCHES:
        px.graphics.set_color(1, 0.6, 0.2)
        px.graphics.circle("fill", x, y, 3 + math.sin(run["time"] * 12 + x) * 0.6)


def draw_light():
    """Oscuridad con la luz de las antorchas y del cazador (PyPex 0.10: canvas)."""
    ambient = (0.5, 0.3, 0.33) if run["moon"] > 0 else (0.38, 0.38, 0.5)
    dark.clear(*ambient, 1)
    px.graphics.set_canvas(dark)
    px.graphics.set_blend_mode("add")
    for i, (x, y) in enumerate(TORCHES):
        flicker = 1 + 0.06 * math.sin(run["time"] * 9 + i * 2.1)
        px.graphics.draw(light, x - camera[0], y - camera[1], scale_x=1.3 * flicker, origin_x=64, origin_y=64)
    px.graphics.draw(light, hunter["x"] - camera[0], hunter["y"] - 10 - camera[1], scale_x=1.9, origin_x=64, origin_y=64)
    px.graphics.set_blend_mode("alpha")
    px.graphics.set_canvas()
    px.graphics.set_blend_mode("multiply")
    px.graphics.draw(dark)
    px.graphics.set_blend_mode("alpha")


def draw_figures():
    px.graphics.set_color(0.45, 0.85, 1)
    for gem in gems:
        px.graphics.rectangle("fill", gem["x"] - 2, gem["y"] - 2, 4, 4)
    for enemy in sorted(enemies, key=lambda enemy: enemy["y"]):  # los de abajo tapan a los de arriba
        image = villager_flash if enemy["flash"] > 0 else villager
        px.graphics.draw(image, enemy["x"], enemy["y"], flip_x=enemy["x"] > hunter["x"],
                         origin_x=image.width / 2, origin_y=image.height)
    if hunter["invulnerable"] == 0 or int(hunter["invulnerable"] * 20) % 2:  # parpadea tras un golpe
        px.graphics.draw(hunter_image, hunter["x"], hunter["y"], flip_x=math.cos(hunter["aim"]) < 0,
                         origin_x=hunter_image.width / 2, origin_y=hunter_image.height)
    px.graphics.set_blend_mode("add")
    if hunter["swing"] > 0:
        reach = stat("reach") * 0.55
        px.graphics.draw(slash, hunter["x"] + math.cos(hunter["aim"]) * reach,
                         hunter["y"] - 8 + math.sin(hunter["aim"]) * reach, angle=hunter["aim"],
                         origin_x=slash.width / 2, origin_y=slash.height / 2)
    for shot in bolts:
        px.graphics.draw(bolt, shot["x"], shot["y"], angle=shot["angle"], origin_x=13, origin_y=3)
    px.graphics.set_blend_mode("alpha")


def draw_hud():
    px.graphics.set_color(0.2, 0.05, 0.07)
    px.graphics.rectangle("fill", 10, 10, 120, 8)
    px.graphics.set_color(0.75, 0.1, 0.14)
    px.graphics.rectangle("fill", 10, 10, 120 * hunter["health"] / hunter["max_health"], 8)
    px.graphics.set_color(0.45, 0.85, 1)
    px.graphics.rectangle("fill", 10, 22, 120 * hunter["xp"] / xp_for_level(hunter["level"]), 3)
    px.graphics.set_color(1, 1, 1)
    minutes, seconds = divmod(int(run["time"]), 60)
    px.graphics.print(f"Nivel {hunter['level']}", 10, 28)
    px.graphics.printf(f"{minutes:02}:{seconds:02}", 0, 8, WIDTH, "center")
    px.graphics.printf(f"{run['score']} pts · {run['kills']} bajas", 0, 8, WIDTH - 10, "right")
    if combo["count"] > 0:
        px.graphics.printf(f"{combo['count']} COMBO ×{multiplier()}", 0, 30, WIDTH, "center")
        px.graphics.rectangle("fill", WIDTH / 2 - 30, 50, 60 * combo["timer"] / COMBO_WINDOW, 2)
    if run["moon"] > 0:
        px.graphics.set_color(0.85, 0.15, 0.2)
        text = f"LUNA DE SANGRE · puntos ×{MOON['points']:g} · {int(run['moon'])} s"
        px.graphics.printf(text, 0, 52, WIDTH - 10, "right")
    if run["banner_time"] > 0:
        px.graphics.set_color(0.95, 0.75, 0.3)
        px.graphics.printf(f"— {run['banner']} —", 0, 70, WIDTH, "center")


def draw_upgrades():
    px.graphics.set_color(0, 0, 0, 0.6)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    px.graphics.set_color(0.95, 0.75, 0.3)
    px.graphics.set_font(big)
    px.graphics.printf(f"NIVEL {hunter['level']}", 0, 70, WIDTH, "center")
    px.graphics.set_font(small)
    for i, key in enumerate(run["choices"]):
        x = 60 + i * 180
        px.graphics.set_color(0.1, 0.1, 0.14)
        px.graphics.rectangle("fill", x, 130, 160, 100)
        px.graphics.set_color(1, 1, 1)
        px.graphics.printf(f"{i + 1}. {UPGRADES[key]['name']}", x + 8, 140, 144, "center")
        px.graphics.printf(UPGRADES[key]["text"], x + 8, 175, 144, "center")


def draw_over():
    px.graphics.set_color(0.25, 0, 0.03, 0.7)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    px.graphics.set_color(1, 1, 1)
    px.graphics.set_font(big)
    px.graphics.printf("HAS CAÍDO", 0, 120, WIDTH, "center")
    px.graphics.set_font(small)
    px.graphics.printf(f"{run['score']} puntos · {run['kills']} bajas · R: otra cacería", 0, 170, WIDTH, "center")


def draw():
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_floor()
    px.graphics.pop()
    draw_light()
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_figures()  # encima de la oscuridad: las figuras se ven siempre
    px.graphics.pop()
    draw_hud()
    if run["state"] == "upgrade":
        draw_upgrades()
    elif run["state"] == "over":
        draw_over()


if __name__ == "__main__":
    px.run("The Blood Hunt · paso 6", WIDTH, HEIGHT)
