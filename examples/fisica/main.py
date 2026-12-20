"""Física en PyPex con px.physics.

Haz clic para soltar una bola (botón izquierdo) o una caja (derecho): caen,
rebotan, ruedan y se apilan. Espacio vacía la escena; D enseña las formas
que chocan; Escape sale.

Necesita el extra de física:

    pip install "pypex-engine[physics]"
    pypex run examples/fisica
"""

import pypex as px

BALL = 14
BOX = (40, 30)
WALLS = [(40, 440, 600, 440), (40, 100, 40, 440), (600, 100, 600, 440), (200, 300, 420, 340)]
HOOK = (500, 60)  # de aquí cuelga el péndulo

balls = []
boxes = []
debug = False


def load():
    global world, weight
    world = px.physics.new_world(gravity_y=900)  # píxeles por segundo², hacia abajo
    for wall in WALLS:
        px.physics.new_edge(world, *wall)
    # Un péndulo: una bola colgada del techo con una cuerda.
    weight = drop_ball(330, 120)
    px.physics.new_rope_joint(world, weight, *HOOK, 330, 120, 180)
    for i in range(5):
        drop_ball(260 + i * 30, 60 - i * 40)


def drop_ball(x, y):
    body = px.physics.new_body(world, x, y)
    px.physics.new_circle(body, BALL, restitution=0.7)
    balls.append(body)
    return body


def drop_box(x, y):
    body = px.physics.new_body(world, x, y)
    px.physics.new_rectangle(body, *BOX)
    boxes.append(body)


def update(dt):
    world.update(dt)
    for group in (balls, boxes):
        for body in list(group):  # lo que se cae de la pantalla se quita
            if body.get_position()[1] > px.graphics.get_height() + 100:
                group.remove(body)
                body.destroy()


def mousepressed(x, y, button):
    if button == 1:
        drop_ball(x, y)
    elif button == 2:
        drop_box(x, y)


def keypressed(key):
    global debug
    if key == "space":
        for body in balls + boxes:
            body.destroy()
        balls.clear()
        boxes.clear()
    elif key == "d":
        debug = not debug
    elif key == "escape":
        px.quit()


def draw():
    px.graphics.clear(0.08, 0.09, 0.12)
    px.graphics.set_color(0.6, 0.6, 0.7)
    px.graphics.set_line_width(4)
    for wall in WALLS:
        px.graphics.line(*wall)
    if not weight.is_destroyed():
        px.graphics.set_line_width(1)
        px.graphics.line(*HOOK, *weight.get_position())
    for body in balls:
        with_turn(body, draw_ball)
    for body in boxes:
        with_turn(body, draw_box)
    px.graphics.set_line_width(1)
    if debug:
        px.graphics.set_color(0.3, 1, 0.4)
        px.physics.debug_draw(world)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Cuerpos: {len(balls) + len(boxes)}   clic: bola · derecho: caja · "
                      "espacio: vaciar · D: formas", 50, 20)


def with_turn(body, draw_it):
    """Dibuja alrededor de (0, 0) lo que toca en el sitio y con el giro del cuerpo."""
    px.graphics.push()
    px.graphics.translate(*body.get_position())
    px.graphics.rotate(body.get_angle())
    draw_it()
    px.graphics.pop()


def draw_ball():
    px.graphics.set_color(1, 0.75, 0.2)
    px.graphics.circle("fill", 0, 0, BALL)
    px.graphics.set_color(0.3, 0.2, 0)  # una raya para ver cómo gira
    px.graphics.set_line_width(2)
    px.graphics.line(0, 0, BALL, 0)


def draw_box():
    px.graphics.set_color(0.4, 0.8, 1)
    px.graphics.rectangle("fill", -BOX[0] / 2, -BOX[1] / 2, *BOX)


px.run("Física", 640, 480)
