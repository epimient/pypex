"""Noche de titanes, paso 1: un robot corre, salta y pisa plataformas.

A y D: moverse. W: saltar (y otra vez en el aire). S: bajar de una plataforma fina.
"""

import pypex as px

WIDTH, HEIGHT = 640, 360
GRAVITY = 1500     # px/s² hacia abajo
RUN = 190          # px/s corriendo
AIR_CONTROL = 1200  # px/s² para cambiar de dirección en el aire
JUMP = 470         # px/s del salto; el segundo salto, en el aire, es algo menor
MAX_FALL = 650
DROP = 0.25        # segundos que se atraviesan las plataformas finas al bajar

FLOOR = px.Rect(130, 270, 380, 26)   # plataforma principal, maciza
LEDGES = [px.Rect(180, 205, 90, 6), px.Rect(370, 205, 90, 6), px.Rect(275, 145, 90, 6)]
KEYS = {"left": "a", "right": "d", "jump": "w", "down": "s"}


def load():
    global image, quad, robot
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    image = px.graphics.new_sprite("assets/robot_tuerca.png")
    quad = px.graphics.new_quad(0, 0, 32, 32)  # el primer dibujo de la tira
    px.graphics.set_background_color(0.08, 0.07, 0.11)
    robot = {"rect": px.Rect(230, 40, 18, 28), "vx": 0.0, "vy": 0.0, "on_ground": False,
             "jumps": 1, "drop": 0.0, "facing": 1}


def keypressed(key):
    if key == KEYS["jump"]:
        jump(robot)
    elif key == "escape":
        px.quit()


def jump(robot):
    if robot["on_ground"]:
        robot["vy"] = -JUMP
    elif robot["jumps"] > 0:
        robot["jumps"] -= 1
        robot["vy"] = -JUMP * 0.9
    else:
        return
    robot["on_ground"] = False


def axis():
    """-1, 0 o 1: dirección que pide el teclado."""
    return px.keyboard.is_down(KEYS["right"]) - px.keyboard.is_down(KEYS["left"])


def update(dt):
    move(robot, dt)
    if robot["rect"].top > HEIGHT:  # se cayó: vuelve arriba
        robot.update(rect=px.Rect(230, 40, 18, 28), vx=0.0, vy=0.0)


def move(robot, dt):
    robot["drop"] = max(0.0, robot["drop"] - dt)
    direction = axis()
    if robot["on_ground"]:
        robot["vx"] = direction * RUN
        if px.keyboard.is_down(KEYS["down"]) and any(standing_on(robot, ledge) for ledge in LEDGES):
            robot["drop"] = DROP
    else:
        change = direction * RUN - robot["vx"]
        robot["vx"] += max(-AIR_CONTROL * dt, min(AIR_CONTROL * dt, change))
    if direction:
        robot["facing"] = direction
    robot["vy"] = min(robot["vy"] + GRAVITY * dt, MAX_FALL)

    rect = robot["rect"]
    rect.x += robot["vx"] * dt
    if rect.overlaps(FLOOR):  # un lado de la plataforma maciza
        rect.x = FLOOR.left - rect.width if robot["vx"] > 0 else FLOOR.right
        robot["vx"] = 0.0
    previous_bottom, previous_top = rect.bottom, rect.top
    rect.y += robot["vy"] * dt
    robot["on_ground"] = False
    if rect.overlaps(FLOOR):
        if previous_bottom <= FLOOR.top + 0.5:
            land(robot, FLOOR)
        elif previous_top >= FLOOR.bottom - 0.5:
            rect.y = FLOOR.bottom
            robot["vy"] = 0.0
    elif robot["vy"] >= 0 and robot["drop"] == 0:
        for ledge in LEDGES:  # las finas solo se pisan desde arriba
            if previous_bottom <= ledge.top + 0.5 and rect.bottom >= ledge.top and rect.right > ledge.left and rect.left < ledge.right:
                land(robot, ledge)


def standing_on(robot, platform):
    rect = robot["rect"]
    return abs(rect.bottom - platform.top) < 1 and rect.right > platform.left and rect.left < platform.right


def land(robot, platform):
    robot["rect"].y = platform.top - robot["rect"].height
    robot["vy"] = 0.0
    robot["on_ground"] = True
    robot["jumps"] = 1


def draw():
    draw_stage()
    rect = robot["rect"]
    px.graphics.set_color(1, 1, 1)
    # El dibujo mide 32×32 con los pies en el centro de abajo: se dibuja desde ese punto.
    px.graphics.draw(image, rect.x + rect.width / 2, rect.bottom, quad=quad,
                     flip_x=robot["facing"] < 0, origin_x=16, origin_y=32)


def draw_stage():
    px.graphics.set_color(0.42, 0.44, 0.5)
    px.graphics.rectangle("fill", FLOOR.x, FLOOR.y, FLOOR.width, FLOOR.height)
    px.graphics.set_color(0.3, 0.31, 0.36)
    px.graphics.rectangle("fill", FLOOR.x, FLOOR.y + 8, FLOOR.width, FLOOR.height - 8)
    for ledge in LEDGES:
        px.graphics.set_color(0.55, 0.57, 0.63)
        px.graphics.rectangle("fill", ledge.x, ledge.y, ledge.width, ledge.height)


px.run("Noche de titanes · paso 1", WIDTH, HEIGHT)
