"""The Blood Hunt, paso 2: la horda. Aldeanos que no dejan de llegar.

WASD o flechas: moverse. Ratón: apuntar. R: otra cacería. Esc: salir.
"""

import math
import random

import pypex as px

WIDTH, HEIGHT = 640, 360
MAP_W, MAP_H = 1280, 720   # la plaza es mayor que la pantalla: la cámara sigue al cazador
TILE = 32

HUNTER = {"health": 100, "speed": 105, "radius": 7, "invulnerable_after_hit": 0.7}
VILLAGER = {"speed": 40, "damage": 8, "radius": 7}
SPAWN = {"rate": 2.0, "rate_growth": 0.4, "alive": 45, "alive_growth": 10, "alive_max": 100}


def load():
    global hunter_image, villager, big, small
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    px.graphics.set_background_color(0.035, 0.043, 0.07)
    hunter_image = px.graphics.new_sprite("assets/hunter_sword.png")
    villager = px.graphics.new_sprite("assets/villager.png")
    big, small = px.graphics.new_font(size=28), px.graphics.new_font()
    new_game()


def new_game():
    global hunter, enemies, run, camera
    hunter = {"x": MAP_W / 2, "y": MAP_H / 2, "aim": 0.0, "health": HUNTER["health"],
              "max_health": HUNTER["health"], "invulnerable": 0.0}
    enemies = []
    run = {"state": "hunt", "time": 0.0, "debt": 0.0}
    camera = [0.0, 0.0]


def keypressed(key):
    if key == "escape":
        px.quit()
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


def update_hunter(dt):
    hunter["invulnerable"] = max(0.0, hunter["invulnerable"] - dt)
    mx, my = move_input()
    hunter["x"] = min(max(hunter["x"] + mx * HUNTER["speed"] * dt, 16), MAP_W - 16)
    hunter["y"] = min(max(hunter["y"] + my * HUNTER["speed"] * dt, 24), MAP_H - 8)
    mouse_x, mouse_y = px.mouse.get_position()  # en la pantalla; el mundo está desplazado por la cámara
    hunter["aim"] = math.atan2(mouse_y + camera[1] - (hunter["y"] - 8), mouse_x + camera[0] - hunter["x"])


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
    run["debt"] += (SPAWN["rate"] + SPAWN["rate_growth"] * minutes) * dt
    alive = min(SPAWN["alive"] + SPAWN["alive_growth"] * minutes, SPAWN["alive_max"])
    while run["debt"] >= 1 and len(enemies) < alive:
        run["debt"] -= 1
        x, y = spawn_point()
        enemies.append({"x": x, "y": y, "speed": VILLAGER["speed"] * random.uniform(0.9, 1.1)})
    run["debt"] = min(run["debt"], 8.0)  # con la horda llena no se acumula una avalancha


def update_enemy(enemy, dt):
    dx, dy = hunter["x"] - enemy["x"], hunter["y"] - enemy["y"]
    distance = math.hypot(dx, dy) or 1
    vx, vy = dx / distance * enemy["speed"], dy / distance * enemy["speed"]
    for other in enemies:  # se apartan unos de otros para no amontonarse en un punto
        ox, oy = enemy["x"] - other["x"], enemy["y"] - other["y"]
        if other is not enemy and ox * ox + oy * oy < 14 * 14:
            vx, vy = vx + ox * 4, vy + oy * 4
    enemy["x"] += vx * dt
    enemy["y"] += vy * dt
    if distance < VILLAGER["radius"] + HUNTER["radius"]:
        hurt_hunter(VILLAGER["damage"])


def update(dt):
    if run["state"] != "hunt":
        return  # derrota: el mundo se queda quieto
    run["time"] += dt
    update_hunter(dt)
    spawn_horde(dt)
    for enemy in enemies:
        update_enemy(enemy, dt)
    follow_camera()


# --- Dibujo -----------------------------------------------------------------------------


def draw_floor():
    first_col, first_row = int(camera[0]) // TILE, int(camera[1]) // TILE
    for row in range(first_row, min(first_row + HEIGHT // TILE + 2, MAP_H // TILE)):
        for col in range(first_col, min(first_col + WIDTH // TILE + 2, MAP_W // TILE)):
            shade = 0.2 if (row + col) % 2 else 0.17
            px.graphics.set_color(shade, shade, shade + 0.03)
            px.graphics.rectangle("fill", col * TILE, row * TILE, TILE - 1, TILE - 1)


def draw_figures():
    for enemy in sorted(enemies, key=lambda enemy: enemy["y"]):  # los de abajo tapan a los de arriba
        px.graphics.draw(villager, enemy["x"], enemy["y"], flip_x=enemy["x"] > hunter["x"],
                         origin_x=villager.width / 2, origin_y=villager.height)
    if hunter["invulnerable"] == 0 or int(hunter["invulnerable"] * 20) % 2:  # parpadea tras un golpe
        px.graphics.draw(hunter_image, hunter["x"], hunter["y"], flip_x=math.cos(hunter["aim"]) < 0,
                         origin_x=hunter_image.width / 2, origin_y=hunter_image.height)


def draw_hud():
    px.graphics.set_color(0.2, 0.05, 0.07)
    px.graphics.rectangle("fill", 10, 10, 120, 8)
    px.graphics.set_color(0.75, 0.1, 0.14)
    px.graphics.rectangle("fill", 10, 10, 120 * hunter["health"] / hunter["max_health"], 8)
    px.graphics.set_color(1, 1, 1)
    minutes, seconds = divmod(int(run["time"]), 60)
    px.graphics.printf(f"{minutes:02}:{seconds:02}", 0, 8, WIDTH, "center")
    px.graphics.printf(f"{len(enemies)} aldeanos", 0, 8, WIDTH - 10, "right")


def draw_over():
    px.graphics.set_color(0.25, 0, 0.03, 0.7)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    px.graphics.set_color(1, 1, 1)
    px.graphics.set_font(big)
    px.graphics.printf("HAS CAÍDO", 0, 120, WIDTH, "center")
    px.graphics.set_font(small)
    px.graphics.printf(f"Aguantaste {int(run['time'])} s · R: otra cacería", 0, 170, WIDTH, "center")


def draw():
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_floor()
    draw_figures()
    px.graphics.pop()
    draw_hud()
    if run["state"] == "over":
        draw_over()


if __name__ == "__main__":
    px.run("The Blood Hunt · paso 2", WIDTH, HEIGHT)
