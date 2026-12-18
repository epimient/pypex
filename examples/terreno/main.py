"""Terreno destructible con un canvas (desde PyPex 0.10).

El suelo es un canvas: se dibuja una vez y cada explosión le abre un agujero
pintando un círculo transparente con la mezcla "replace". El tanque y las
balas miran el color del canvas con get_pixel para saber si hay suelo.

Arriba y abajo apuntan, izquierda y derecha mueven el tanque, Espacio
dispara (cuanto más tiempo lo mantienes, más fuerte). Un clic abre un agujero
donde apuntes. R hace un terreno nuevo; Escape sale.

    pypex run examples/terreno
"""

import math
import random

import pypex as px

WIDTH, HEIGHT = 640, 360
GRAVITY = 300
ground = None
tank = {"x": 80.0, "y": 0.0, "vy": 0.0, "angle": -0.8}
balls = []
charge = None  # segundos con Espacio pulsado, o None
smoke = None


def load():
    global smoke
    px.window.set_title("Terreno destructible")
    px.graphics.set_background_color(0.45, 0.65, 0.9)
    smoke = px.graphics.new_particle_system(
        colors=[(0.9, 0.6, 0.2), (0.4, 0.3, 0.25), (0.6, 0.6, 0.6)], speed=(40, 160), life=(0.3, 0.8),
        size=(2, 5), gravity=200)
    make_ground()


def make_ground():
    """Colinas con dos ondas al azar, dibujadas una sola vez en el canvas."""
    global ground
    ground = px.graphics.new_canvas(WIDTH, HEIGHT)
    rng = random.Random()
    waves = [(rng.uniform(20, 60), rng.uniform(0.004, 0.012), rng.uniform(0, 6)) for _ in range(2)]

    def height(x):
        return 200 + sum(size * math.sin(x * speed + phase) for size, speed, phase in waves)

    hills = [(x, height(x)) for x in range(0, WIDTH + 8, 8)]
    px.graphics.set_canvas(ground)
    px.graphics.set_color(0.45, 0.3, 0.18)
    px.graphics.polygon("fill", hills + [(WIDTH, HEIGHT), (0, HEIGHT)])
    px.graphics.set_color(0.3, 0.7, 0.25)
    px.graphics.set_line_width(6)
    for (x1, y1), (x2, y2) in zip(hills, hills[1:]):
        px.graphics.line(x1, y1 + 2, x2, y2 + 2)  # la hierba
    px.graphics.set_line_width(1)
    px.graphics.set_canvas()
    tank.update(x=80.0, y=0.0, vy=0.0)
    balls.clear()


def solid(x, y):
    """¿Hay suelo en ese punto? Fuera de la pantalla por abajo, sí; por los lados y arriba, no."""
    x, y = int(x), int(y)
    if y >= HEIGHT:
        return True
    if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
        return False
    return ground.get_pixel(x, y)[3] > 0


def blast(x, y, radius=24):
    px.graphics.set_canvas(ground)
    px.graphics.set_blend_mode("replace")
    px.graphics.set_color(0, 0, 0, 0)  # transparente: un agujero
    px.graphics.circle("fill", x, y, radius)
    px.graphics.set_blend_mode("alpha")
    px.graphics.set_canvas()
    smoke.emit(40, x, y)


def update(dt):
    global charge
    smoke.update(dt)
    step = 60 * dt * (px.keyboard.is_down("right") - px.keyboard.is_down("left"))
    if step and not solid(tank["x"] + step, tank["y"] - 10):  # sube cuestas, no paredes
        tank["x"] = min(WIDTH - 10, max(10, tank["x"] + step))
    tank["angle"] += 1.5 * dt * (px.keyboard.is_down("down") - px.keyboard.is_down("up"))
    tank["angle"] = min(0.0, max(-math.pi, tank["angle"]))
    # El tanque cae hasta que hay suelo bajo sus ruedas, y sube si queda enterrado.
    tank["vy"] += GRAVITY * dt
    tank["y"] += tank["vy"] * dt
    while solid(tank["x"], tank["y"]):
        tank["y"] -= 1
        tank["vy"] = 0
    if charge is not None:
        charge = min(1.5, charge + dt)
    for ball in balls[:]:
        ball["vy"] += GRAVITY * dt
        ball["x"] += ball["vx"] * dt
        ball["y"] += ball["vy"] * dt
        if solid(ball["x"], ball["y"]):
            balls.remove(ball)
            blast(ball["x"], ball["y"])
        elif not -50 < ball["x"] < WIDTH + 50:
            balls.remove(ball)


def keypressed(key):
    global charge
    if key == "escape":
        px.quit()
    elif key == "r":
        make_ground()
    elif key == "space":
        charge = 0.0


def keyreleased(key):
    global charge
    if key == "space" and charge is not None:
        speed = 150 + 300 * charge
        x, y = muzzle()
        balls.append({"x": x, "y": y, "vx": speed * math.cos(tank["angle"]), "vy": speed * math.sin(tank["angle"])})
        charge = None


def mousepressed(x, y, button):
    blast(x, y, 30)


def muzzle():
    return tank["x"] + 16 * math.cos(tank["angle"]), tank["y"] - 8 + 16 * math.sin(tank["angle"])


def draw():
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(ground)
    x, y = tank["x"], tank["y"]
    px.graphics.set_color(0.2, 0.25, 0.2)
    px.graphics.set_line_width(3)
    px.graphics.line(x, y - 8, *muzzle())  # el cañón
    px.graphics.set_line_width(1)
    px.graphics.set_color(0.3, 0.4, 0.3)
    px.graphics.arc("fill", x, y - 4, 9, math.pi, 2 * math.pi)  # la torreta
    px.graphics.rectangle("fill", x - 11, y - 5, 22, 5)
    px.graphics.set_color(0.1, 0.1, 0.1)
    for ball in balls:
        px.graphics.circle("fill", ball["x"], ball["y"], 3)
    px.graphics.draw(smoke)
    if charge is not None:
        px.graphics.set_color(1, 0.8, 0.2)
        px.graphics.rectangle("fill", x - 15, y - 28, 30 * charge / 1.5, 4)
    px.graphics.set_color(0, 0, 0, 0.5)
    px.graphics.rectangle("fill", 8, 8, 330, 24)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print("Flechas, Espacio (mantén), clic, R", 16, 12)


if __name__ == "__main__":
    px.run("Terreno destructible", WIDTH, HEIGHT)
