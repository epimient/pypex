"""Formas y cámara con zoom y giro (desde PyPex 0.10).

Un pequeño sistema solar dibujado con las formas de PyPex: polígonos,
elipses, arcos, puntos, círculos y líneas. La cámara se mueve con las
flechas, se acerca y se aleja con la rueda del ratón (o Z y X) y gira con Q y
E. Un clic deja una marca en el punto del mundo que hay bajo el ratón, aunque
la cámara esté girada. R vuelve a empezar; Escape sale.

    pypex run examples/formas
"""

import math
import random

import pypex as px

WIDTH, HEIGHT = 640, 360
camera = {"x": 0.0, "y": 0.0, "zoom": 1.0, "angle": 0.0}
stars = []
marks = []
time = 0.0


def load():
    px.window.set_title("Formas y cámara")
    px.graphics.set_background_color(0.03, 0.03, 0.08)
    rng = random.Random(3)
    for _ in range(300):
        stars.extend([rng.uniform(-900, 900), rng.uniform(-600, 600)])


def update(dt):
    global time
    time += dt
    step = 300 * dt / camera["zoom"]  # con zoom, la cámara va más despacio
    dx = px.keyboard.is_down("right") - px.keyboard.is_down("left")
    dy = px.keyboard.is_down("down") - px.keyboard.is_down("up")
    # Las flechas mueven la cámara en la dirección de la pantalla, aunque esté girada.
    cos, sin = math.cos(camera["angle"]), math.sin(camera["angle"])
    camera["x"] += (dx * cos + dy * sin) * step
    camera["y"] += (dy * cos - dx * sin) * step
    if px.keyboard.is_down("q"):
        camera["angle"] -= 1.5 * dt
    if px.keyboard.is_down("e"):
        camera["angle"] += 1.5 * dt
    if px.keyboard.is_down("z"):
        zoom(1 + dt)
    if px.keyboard.is_down("x"):
        zoom(1 / (1 + dt))


def zoom(factor):
    camera["zoom"] = min(4.0, max(0.25, camera["zoom"] * factor))


def wheelmoved(x, y):
    zoom(1.15 ** y)


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "r":
        camera.update(x=0.0, y=0.0, zoom=1.0, angle=0.0)
        marks.clear()


def mousepressed(x, y, button):
    look()  # la misma cámara que en draw, para saber qué punto del mundo hay bajo el ratón
    marks.append(px.graphics.inverse_transform_point(x, y))
    px.graphics.origin()


def look():
    """La cámara: el centro de la pantalla mira a (x, y), con zoom y giro."""
    px.graphics.translate(WIDTH / 2, HEIGHT / 2)
    px.graphics.scale(camera["zoom"])
    px.graphics.rotate(-camera["angle"])
    px.graphics.translate(-camera["x"], -camera["y"])


def draw():
    px.graphics.push()
    look()
    px.graphics.set_color(0.8, 0.8, 1)
    px.graphics.points(stars)
    draw_sun()
    for radius, speed, size, color in ((110, 0.9, 10, (0.4, 0.7, 1)), (190, 0.5, 16, (0.9, 0.5, 0.3))):
        px.graphics.set_color(1, 1, 1, 0.15)
        px.graphics.ellipse("line", 0, 0, radius, radius * 0.6)  # la órbita
        x, y = radius * math.cos(time * speed), radius * 0.6 * math.sin(time * speed)
        px.graphics.set_color(*color)
        px.graphics.circle("fill", x, y, size)
    draw_ship(260, -40)
    px.graphics.set_color(1, 0.3, 0.4)
    for x, y in marks:
        px.graphics.line(x - 6, y - 6, x + 6, y + 6)
        px.graphics.line(x - 6, y + 6, x + 6, y - 6)
    px.graphics.pop()
    draw_hud()


def draw_sun():
    px.graphics.set_blend_mode("add")
    for i in range(4):  # halo: elipses que suman luz
        px.graphics.set_color(0.25, 0.15, 0.02)
        px.graphics.circle("fill", 0, 0, 40 + 12 * i)
    px.graphics.set_blend_mode("alpha")
    px.graphics.set_color(1, 0.85, 0.3)
    px.graphics.circle("fill", 0, 0, 36)


def draw_ship(x, y):
    px.graphics.push()
    px.graphics.translate(x, y)
    px.graphics.rotate(time)  # la nave gira sobre sí misma
    px.graphics.set_color(0.3, 1, 0.6)
    px.graphics.polygon("fill", [(18, 0), (-12, -10), (-6, 0), (-12, 10)])
    px.graphics.set_color(1, 1, 1)
    px.graphics.set_line_width(2)
    px.graphics.polygon("line", [(18, 0), (-12, -10), (-6, 0), (-12, 10)])
    px.graphics.set_line_width(1)
    px.graphics.pop()


def draw_hud():
    # Recarga en forma de quesito: el marcador no gira ni hace zoom.
    px.graphics.set_color(0, 0, 0, 0.6)
    px.graphics.rectangle("fill", 8, 8, 230, 52)
    px.graphics.set_color(0.3, 1, 0.6)
    px.graphics.arc("fill", 34, 34, 16, -math.pi / 2, -math.pi / 2 + (time % 3) / 3 * 2 * math.pi)
    px.graphics.set_color(1, 1, 1)
    px.graphics.arc("line", 34, 34, 16, 0, 2 * math.pi)
    px.graphics.print(f"Zoom {camera['zoom']:.2f}   Giro {math.degrees(camera['angle']):.0f}°", 58, 16)
    px.graphics.print("Flechas, rueda (Z X), Q E, clic", 58, 36)


if __name__ == "__main__":
    px.run("Formas y cámara", WIDTH, HEIGHT)
