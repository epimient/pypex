"""Derribo: lanza piedras con la honda y rompe todas las dianas.

Juego de ejemplo de física con pymunk (D-060). Necesita el extra de física:

    pip install "pypex-engine[physics]"
    python games/demolition/main.py

Con mando: la palanca izquierda tensa la honda y A lanza.
"""

import pymunk

import pypex as px

WIDTH, HEIGHT = 960, 540
GROUND = 500  # altura del suelo
SLING = (160, 380)  # donde espera la piedra
MAX_PULL = 110  # cuánto se puede tensar la honda, en píxeles
POWER = 8  # velocidad por píxel tensado
STEP = 1 / 120  # paso fijo de la física
CELL = 40  # cada carácter de un nivel es una casilla de 40×40
TARGET = 1  # collision_type de las dianas
BALL = 2  # collision_type de la piedra
BREAK = 60  # impulso que rompe una diana
SHOTS = 4  # piedras por nivel

LEVELS = [
    """
...o
...#
..###
""",
    """
.o...o
.#...#
.#####
.#...#
""",
    """
...o.o...
...###...
..o###o..
..#####..
.#######.
""",
]

space = pymunk.Space()  # new_space() pone uno nuevo en cada nivel
pending = 0.0  # tiempo aún sin simular
boxes, targets, broken = [], [], set()
ball = None  # la piedra en vuelo, o None
still = 0.0  # segundos que lleva la piedra casi parada
pulling = False  # True mientras se tensa la honda con el ratón
level = 0
shots = SHOTS
score = 0
record = 0
new_record = False
state = "start"  # "start", "play", "pause", "cleared", "lost" o "won"
CONTROLS = [  # acción, teclado y ratón, y mando
    ("", "Teclado y ratón", "Mando"),
    ("Tensar y lanzar", "Arrastrar y soltar", "Palanca izquierda y A"),
    ("Repetir el nivel", "R", "Y"),
    ("Pausa", "Esc", "Start"),
    ("Pantalla completa", "F11", ""),
]


def load_record():
    """El récord guardado; 0 si no hay o si el archivo está dañado."""
    try:
        saved = px.save.read("record", 0)
    except ValueError:  # archivo dañado: mejor empezar de cero que no poder jugar
        return 0
    return saved if isinstance(saved, int) and saved >= 0 else 0


def load():
    global images, sounds, font, small, big_font, record
    record = load_record()
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in ("box", "target", "ball")}
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav")
              for name in ("launch", "pop", "knock", "clear")}
    font = px.graphics.new_font(size=22)
    small = px.graphics.new_font(size=18)
    big_font = px.graphics.new_font(size=44)
    px.graphics.set_background_color(0.55, 0.78, 0.95)


def new_space():
    """Un mundo vacío con gravedad, suelo y el aviso de choques de las dianas."""
    global space, pending
    space = pymunk.Space()
    space.gravity = (0, 900)  # píxeles por segundo²; y positiva es hacia abajo
    space.iterations = 30  # más precisión: las pilas de cajas no tiemblan
    space.sleep_time_threshold = 0.5  # lo que está quieto medio segundo se duerme
    pending = 0.0
    floor = pymunk.Segment(space.static_body, (-200, GROUND), (WIDTH + 200, GROUND), 2)
    floor.friction = 1.0
    space.add(floor)
    space.on_collision(TARGET, post_solve=hit)
    space.on_collision(BALL, begin=knock)


def add_box(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Poly.create_box(body, (CELL, CELL))
    shape.mass, shape.friction = 1, 0.8
    space.add(body, shape)
    boxes.append(body)


def add_target(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Circle(body, 18)
    shape.mass, shape.friction = 0.5, 0.8
    shape.collision_type = TARGET
    space.add(body, shape)
    targets.append(shape)


def build(text):
    """Coloca las cajas (#) y dianas (o) de un nivel; la última fila toca el suelo."""
    rows = text.strip("\n").splitlines()
    left = WIDTH - 80 - len(rows[0]) * CELL
    for row, line in enumerate(rows):
        for column, char in enumerate(line):
            x = left + column * CELL + CELL / 2
            y = GROUND - (len(rows) - row) * CELL + CELL / 2
            if char == "#":
                add_box(x, y)
            elif char == "o":
                add_target(x, y)


def hit(arbiter, space, data):
    """pymunk avisa tras cada choque de una diana: si fue fuerte, se rompe."""
    if arbiter.total_impulse.length > BREAK:
        broken.update(shape for shape in arbiter.shapes if shape.collision_type == TARGET)


def knock(arbiter, space, data):
    """La piedra toca algo: suena si llega rápida."""
    if ball is not None and ball.velocity.length > 200:
        sounds["knock"].play()


def start_level(number):
    global level, shots, ball, pulling, state
    level, shots, ball, pulling, state = number, SHOTS, None, False, "play"
    boxes.clear()
    targets.clear()
    broken.clear()
    new_space()
    build(LEVELS[number])


def new_game():
    global score, new_record
    score, new_record = 0, False
    start_level(0)


def finish():
    """Fin de la partida: guarda el récord si se ha superado."""
    global record, new_record
    if score > record:
        record, new_record = score, True
        px.save.write("record", record)


def stick():
    """La palanca izquierda del primer mando; (0, 0) si está en reposo o no hay mando."""
    return px.gamepad.get_axis("leftx"), px.gamepad.get_axis("lefty")


def aiming():
    """Se está tensando la honda, con el ratón o con la palanca."""
    return pulling or stick() != (0, 0)


def pull():
    """Hacia dónde está tensada la honda: el ratón, a MAX_PULL como mucho."""
    sx, sy = stick()
    if not pulling and (sx, sy) != (0, 0):
        dx, dy = sx * MAX_PULL, sy * MAX_PULL  # con mando, la palanca tensa la honda
    else:
        mx, my = px.mouse.get_position()
        dx, dy = mx - SLING[0], my - SLING[1]
    length = (dx * dx + dy * dy) ** 0.5
    if length > MAX_PULL:
        dx, dy = dx * MAX_PULL / length, dy * MAX_PULL / length
    return dx, dy


def launch(dx, dy):
    global ball, shots, still
    ball = pymunk.Body()
    ball.position = (SLING[0] + dx, SLING[1] + dy)
    ball.velocity = (-dx * POWER, -dy * POWER)  # sale hacia el lado contrario
    shape = pymunk.Circle(ball, 14)
    shape.mass, shape.friction, shape.elasticity = 2, 0.8, 0.3
    shape.collision_type = BALL
    space.add(ball, shape)
    shots -= 1
    still = 0.0
    sounds["launch"].play()


def update(dt):
    global pending, score, ball, still, state
    if state != "play":
        return
    pending += dt
    while pending >= STEP:  # pasos fijos: estable y siempre igual
        space.step(STEP)
        pending -= STEP
    for shape in targets:
        if shape.body.position.y > HEIGHT + 100:  # se cayó de la pantalla
            broken.add(shape)
    for shape in broken:
        space.remove(shape.body, shape)
        targets.remove(shape)
        score += 100
        sounds["pop"].play()
    broken.clear()
    if ball is not None:
        still = still + dt if ball.velocity.length < 15 else 0.0
        if still > 1 or ball.position.x > WIDTH + 100 or ball.position.y > HEIGHT + 100:
            space.remove(ball, *ball.shapes)
            ball = None
    if not targets:
        score += 50 * shots  # premio por cada piedra que sobra
        sounds["clear"].play()
        state = "won" if level == len(LEVELS) - 1 else "cleared"
        if state == "won":
            finish()
    elif shots == 0 and ball is None:
        state = "lost"
        finish()


def mousepressed(x, y, button):
    global pulling
    if button != 1:
        return
    if state == "play" and ball is None and shots > 0:
        pulling = True
    else:
        advance()


def mousereleased(x, y, button):
    global pulling
    if button == 1 and pulling:
        pulling = False
        dx, dy = pull()
        if dx * dx + dy * dy > 15 * 15:  # un clic sin tensar no dispara
            launch(dx, dy)


def gamepadpressed(gamepad, button):
    if button == "a" and state == "play":
        dx, dy = pull()
        if ball is None and shots > 0 and stick() != (0, 0) and dx * dx + dy * dy > 15 * 15:
            launch(dx, dy)
    elif button == "start" and state == "play":
        keypressed("escape")
    elif button in ("a", "start"):
        advance()
    elif button == "y":
        keypressed("r")
    elif button == "back" and state == "pause":
        keypressed("q")


def advance():
    """Pasa de pantalla: empezar, seguir, siguiente nivel o volver a empezar."""
    global state
    if state == "start":
        new_game()
    elif state == "cleared":
        start_level(level + 1)
    elif state in ("lost", "won"):
        new_game()
    elif state == "pause":
        state = "play"


def keypressed(key):
    global state, pulling
    if key == "escape":
        if state == "start":
            px.quit()
        elif state == "play":
            state, pulling = "pause", False  # la honda tensada se suelta sin lanzar
        else:  # de la pausa a la partida; de un resultado a la portada
            state = "play" if state == "pause" else "start"
    elif key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())
    elif key == "r" and state in ("play", "pause"):
        start_level(level)
    elif key == "q" and state == "pause":
        state = "start"
    elif key in ("space", "return"):
        advance()


def draw_body(image, body, size):
    """Dibuja una imagen centrada en el cuerpo y girada como él."""
    x, y = body.position
    px.graphics.draw(image, x, y, angle=body.angle, origin_x=size / 2, origin_y=size / 2)


def draw_aim():
    """La honda y, mientras se tensa, los puntos de la trayectoria."""
    px.graphics.set_color(0.35, 0.2, 0.1)
    px.graphics.rectangle("fill", SLING[0] - 6, SLING[1], 12, GROUND - SLING[1])
    if ball is not None or shots == 0:
        return
    dx, dy = pull() if aiming() else (0, 0)
    x, y = SLING[0] + dx, SLING[1] + dy
    if aiming():
        px.graphics.set_color(1, 1, 1, 0.8)
        for i in range(1, 12):
            t = i * 0.08
            px.graphics.circle("fill", x - dx * POWER * t, y - dy * POWER * t + 450 * t * t, 3)
        px.graphics.set_color(0.25, 0.15, 0.08)
        px.graphics.set_line_width(4)
        px.graphics.line(SLING[0], SLING[1], x, y)
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(images["ball"], x - 14, y - 14)


def draw_message(title, lines, y=170):
    """Velo con un título; la última línea, en amarillo, dice cómo seguir."""
    px.graphics.set_color(0.04, 0.08, 0.14, 0.8)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    px.graphics.set_color(1, 1, 1)
    px.graphics.set_font(big_font)
    px.graphics.printf(title, 0, y, WIDTH, "center")
    px.graphics.set_font(font)
    for i, line in enumerate(lines):
        px.graphics.set_color(*((1, 0.85, 0.35) if i == len(lines) - 1 else (1, 1, 1)))
        px.graphics.printf(line, 0, y + 80 + i * 34, WIDTH, "center")


def draw_controls(y):
    """Qué hace cada tecla y cada botón: se ve en la portada y en la pausa."""
    px.graphics.set_font(small)
    for i, row in enumerate(CONTROLS):
        for text, x in zip(row, (210, 420, 620)):
            px.graphics.set_color(*((1, 0.85, 0.35) if i == 0 else (1, 1, 1)))
            px.graphics.print(text, x, y + i * 28)


def draw_hud():
    """Nivel, piedras que quedan (dibujadas) y puntos, sobre una franja oscura."""
    px.graphics.set_color(0.04, 0.08, 0.14, 0.75)
    px.graphics.rectangle("fill", 0, 0, WIDTH, 44)
    px.graphics.set_color(1, 1, 1)
    px.graphics.set_font(font)
    px.graphics.print(f"Nivel {level + 1}/{len(LEVELS)}", 20, 11)
    px.graphics.print("Piedras", 160, 11)
    px.graphics.printf(f"Puntos: {score}", WIDTH - 440, 11, 200, "right")
    px.graphics.printf(f"Récord: {max(record, score)}", WIDTH - 220, 11, 200, "right")
    for i in range(SHOTS):  # las gastadas quedan apagadas
        px.graphics.draw(images["ball"], 252 + 34 * i, 8, color=(1, 1, 1) if i < shots else (1, 1, 1, 0.25))


def draw():
    px.graphics.set_color(0.3, 0.6, 0.25)
    px.graphics.rectangle("fill", 0, GROUND, WIDTH, HEIGHT - GROUND)
    if state == "start":
        draw_message("Derribo", ["Rompe todas las dianas verdes a pedradas"], 60)
        draw_controls(200)
        px.graphics.set_color(1, 0.85, 0.35)
        px.graphics.set_font(font)
        px.graphics.printf("Clic, Espacio o A: empezar", 0, 380, WIDTH, "center")
        px.graphics.set_color(1, 1, 1)
        px.graphics.set_font(small)
        px.graphics.printf(f"Récord: {record}   ·   Esc: salir", 0, 424, WIDTH, "center")
        return
    px.graphics.set_color(1, 1, 1)
    for body in boxes:
        draw_body(images["box"], body, CELL)
    for shape in targets:
        draw_body(images["target"], shape.body, 36)
    if ball is not None:
        draw_body(images["ball"], ball, 28)
    draw_aim()
    if state == "play":
        draw_hud()
        px.graphics.set_color(0.03, 0.1, 0.03)
        px.graphics.set_font(small)
        px.graphics.printf("R o Y: repetir el nivel   ·   Esc o Start: pausa", 0, GROUND + 9, WIDTH, "center")
    elif state == "pause":
        draw_message("Pausa", ["Clic, Espacio o A: seguir"], 70)
        draw_controls(210)
        px.graphics.printf("R o Y: repetir el nivel   ·   Q o Back: volver al inicio", 0, 390, WIDTH, "center")
    elif state == "cleared":
        draw_message("¡Nivel superado!", [f"Puntos: {score}", f"Premio por piedras sin usar: {50 * shots}",
                                          "Clic, Espacio o A: siguiente nivel"])
    else:
        title = "¡Has ganado!" if state == "won" else "Sin piedras"
        draw_message(title, [f"Puntos: {score}", "¡Nuevo récord!" if new_record else
                             f"Récord: {record}", "Clic, Espacio o A: jugar otra vez"])


if __name__ == "__main__":
    px.run("Derribo", WIDTH, HEIGHT)
