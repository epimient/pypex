"""The Blood Hunt, paso 1: el cazador camina por la plaza y apunta con el ratón.

WASD o flechas: moverse. Ratón: apuntar. Esc: salir.
"""

import math

import pypex as px

WIDTH, HEIGHT = 640, 360
MAP_W, MAP_H = 1280, 720   # la plaza es mayor que la pantalla: la cámara sigue al cazador
TILE = 32

HUNTER = {"speed": 105}  # px/s


def load():
    global hunter_image
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    px.graphics.set_background_color(0.035, 0.043, 0.07)
    hunter_image = px.graphics.new_sprite("assets/hunter_sword.png")
    new_game()


def new_game():
    global hunter, camera
    hunter = {"x": MAP_W / 2, "y": MAP_H / 2, "aim": 0.0}
    camera = [0.0, 0.0]


def keypressed(key):
    if key == "escape":
        px.quit()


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
    mx, my = move_input()
    hunter["x"] = min(max(hunter["x"] + mx * HUNTER["speed"] * dt, 16), MAP_W - 16)
    hunter["y"] = min(max(hunter["y"] + my * HUNTER["speed"] * dt, 24), MAP_H - 8)
    mouse_x, mouse_y = px.mouse.get_position()  # en la pantalla; el mundo está desplazado por la cámara
    hunter["aim"] = math.atan2(mouse_y + camera[1] - (hunter["y"] - 8), mouse_x + camera[0] - hunter["x"])


def follow_camera():
    # la cámara centra al cazador sin salirse de la plaza
    camera[0] = min(max(hunter["x"] - WIDTH / 2, 0), MAP_W - WIDTH)
    camera[1] = min(max(hunter["y"] - HEIGHT / 2, 0), MAP_H - HEIGHT)


def update(dt):
    update_hunter(dt)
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
    px.graphics.draw(hunter_image, hunter["x"], hunter["y"], flip_x=math.cos(hunter["aim"]) < 0,
                     origin_x=hunter_image.width / 2, origin_y=hunter_image.height)
    px.graphics.set_color(0.95, 0.75, 0.3)  # un punto hacia donde apunta
    px.graphics.circle("fill", hunter["x"] + math.cos(hunter["aim"]) * 24,
                       hunter["y"] - 8 + math.sin(hunter["aim"]) * 24, 2)


def draw_hud():
    px.graphics.set_color(1, 1, 1)
    px.graphics.print("WASD: moverse · ratón: apuntar", 10, 10)


def draw():
    px.graphics.push()
    px.graphics.translate(-round(camera[0]), -round(camera[1]))
    draw_floor()
    draw_figures()
    px.graphics.pop()
    draw_hud()


if __name__ == "__main__":
    px.run("The Blood Hunt · paso 1", WIDTH, HEIGHT)
