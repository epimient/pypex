"""Cuevas generadas con ruido (desde PyPex 0.10).

Cada mapa sale de px.math.noise: dos capas de ruido, una grande para las
cavernas y otra pequeña para los bordes. Se dibuja una sola vez en un canvas
más grande que la pantalla.

Flechas o arrastrar con el botón derecho (el ratón pasa a modo relativo
mientras lo mantienes) para mirar. N hace un mapa nuevo; C copia su código al
portapapeles y V carga el mapa cuyo código hayas copiado. G atrapa o suelta
el ratón en la ventana. Escape sale.

    pypex run examples/cuevas
"""

import random

import pypex as px

WIDTH, HEIGHT = 640, 360
CELL = 4
COLUMNS, ROWS = 240, 135  # un mundo de 960×540
world = None
seed = 0
camera = [0.0, 0.0]
dragging = False
message = ""
message_time = 0.0


def load():
    px.window.set_title("Cuevas")
    px.graphics.set_background_color(0.05, 0.04, 0.06)
    build(random.randrange(10000))


def build(number):
    """Las cuevas del mapa ``number``: el número desplaza el ruido, así cada uno es distinto."""
    global world, seed
    seed = number
    ox, oy = number * 7.31, number * 3.17
    world = px.graphics.new_canvas(COLUMNS * CELL, ROWS * CELL)
    px.graphics.set_canvas(world)
    for row in range(ROWS):
        for column in range(COLUMNS):
            big = px.math.noise(column * 0.045 + ox, row * 0.045 + oy)
            small = px.math.noise(column * 0.18 + ox, row * 0.18 + oy)
            rock = 0.75 * big + 0.25 * small
            edge = row in (0, ROWS - 1) or column in (0, COLUMNS - 1)
            if rock < 0.56 or edge:  # roca; lo demás son túneles
                shade = 0.22 + 0.4 * min(1.0, max(0.0, (0.56 - rock) * 4))
                px.graphics.set_color(shade * 0.9, shade * 0.75, shade * 0.6)
                px.graphics.rectangle("fill", column * CELL, row * CELL, CELL, CELL)
            elif small > 0.78:  # cristales en los huecos
                px.graphics.set_color(0.4, 0.9, 1.0)
                px.graphics.points([column * CELL + 2, row * CELL + 2])
    px.graphics.set_canvas()


def say(text):
    global message, message_time
    message, message_time = text, 2.5


def update(dt):
    global message_time
    message_time = max(0.0, message_time - dt)
    step = 300 * dt
    move(step * (px.keyboard.is_down("right") - px.keyboard.is_down("left")),
         step * (px.keyboard.is_down("down") - px.keyboard.is_down("up")))


def move(dx, dy):
    camera[0] = min(max(camera[0] + dx, 0), COLUMNS * CELL - WIDTH)
    camera[1] = min(max(camera[1] + dy, 0), ROWS * CELL - HEIGHT)


def mousepressed(x, y, button):
    global dragging
    if button == 2:
        dragging = True
        px.mouse.set_relative_mode(True)  # el puntero no choca con el borde de la ventana


def mousereleased(x, y, button):
    global dragging
    if button == 2:
        dragging = False
        px.mouse.set_relative_mode(False)


def mousemoved(x, y, dx, dy):
    if dragging:
        move(-dx, -dy)  # se arrastra el mapa: va al revés que el ratón


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "n":
        build(random.randrange(10000))
        say(f"Mapa nuevo: cueva-{seed}")
    elif key == "c":
        px.system.set_clipboard_text(f"cueva-{seed}")
        say(f"Copiado: cueva-{seed}")
    elif key == "v":
        text = px.system.get_clipboard_text().strip()
        if text.startswith("cueva-") and text[6:].isdigit():
            build(int(text[6:]))
            say(f"Cargado: {text}")
        else:
            say("En el portapapeles no hay un código cueva-…")
    elif key == "g":
        px.mouse.set_grabbed(not px.mouse.is_grabbed())
        say("Ratón atrapado en la ventana" if px.mouse.is_grabbed() else "Ratón libre")


def draw():
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(world, -round(camera[0]), -round(camera[1]))
    px.graphics.set_color(0, 0, 0, 0.6)
    px.graphics.rectangle("fill", 8, 8, 360, 46)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"cueva-{seed}   N nuevo  C copiar  V pegar  G atrapar", 16, 12)
    px.graphics.print("Flechas o botón derecho para mirar", 16, 32)
    if message_time > 0:
        px.graphics.set_color(1, 0.9, 0.4, min(1.0, message_time))
        px.graphics.printf(message, 0, HEIGHT - 30, WIDTH, "center")


if __name__ == "__main__":
    px.run("Cuevas", WIDTH, HEIGHT)
