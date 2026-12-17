"""Probador de mandos y modos de mezcla de PyPex 0.7.

Conecta uno o varios mandos y pulsa botones, mueve las palancas y aprieta los
gatillos: la pantalla muestra lo que PyPex recibe de cada uno. La palanca
izquierda (o la cruceta, o las flechas) mueve la luz amarilla y la derecha, la
azul; los gatillos llenan sus barras. El botón A (o Espacio) cambia el modo de
mezcla. El botón B hace vibrar el mando (desde 0.10) y dice si tiene
motores. Escape sale.

    pypex run examples/mandos
"""

import pypex as px

MODES = ["alpha", "add", "multiply"]
mode = 0
x, y = 320, 300
x2, y2 = 480, 340  # la luz de la palanca derecha
triggers = {"triggerleft": False, "triggerright": False}  # para avisar al apretarlos
log = []  # últimos avisos recibidos


def note(text):
    log.append(text)
    del log[:-6]


def gamepadadded(gamepad):
    note(f"Mando {gamepad} conectado")


def gamepadremoved(gamepad):
    note(f"Mando {gamepad} desconectado")


def gamepadpressed(gamepad, button):
    global mode
    note(f"Mando {gamepad}: pulsado {button}")
    if button == "a":
        mode = (mode + 1) % len(MODES)
    elif button == "b":
        works = px.gamepad.vibrate(0.7, 0.4, gamepad)
        note(f"Mando {gamepad}: {'vibra' if works else 'no puede vibrar'}")


def gamepadreleased(gamepad, button):
    note(f"Mando {gamepad}: soltado {button}")


def keypressed(key):
    global mode
    if key == "escape":
        px.quit()
    elif key == "space":
        mode = (mode + 1) % len(MODES)


def update(dt):
    global x, y, x2, y2
    dx = px.gamepad.get_axis("leftx")
    dy = px.gamepad.get_axis("lefty")
    if px.gamepad.is_down("dpleft") or px.keyboard.is_down("left"):
        dx = -1
    if px.gamepad.is_down("dpright") or px.keyboard.is_down("right"):
        dx = 1
    if px.gamepad.is_down("dpup") or px.keyboard.is_down("up"):
        dy = -1
    if px.gamepad.is_down("dpdown") or px.keyboard.is_down("down"):
        dy = 1
    x = min(max(x + dx * 300 * dt, 0), 640)
    y = min(max(y + dy * 300 * dt, 0), 480)
    x2 = min(max(x2 + px.gamepad.get_axis("rightx") * 300 * dt, 0), 640)
    y2 = min(max(y2 + px.gamepad.get_axis("righty") * 300 * dt, 0), 480)
    # Los gatillos son ejes, no botones: no llaman a gamepadpressed. Así se
    # usan como botón (en los mandos de Switch, ZL y ZR solo valen 0 o 1).
    for name in triggers:
        down = px.gamepad.get_axis(name) > 0.5
        if down and not triggers[name]:
            note(f"Gatillo {'izquierdo' if name == 'triggerleft' else 'derecho'} apretado")
        triggers[name] = down


def draw():
    # Fondo de franjas de colores, para ver cómo se mezcla la luz con ellas.
    for i, color in enumerate([(0.6, 0.1, 0.1), (0.1, 0.5, 0.1), (0.1, 0.2, 0.6), (0.5, 0.5, 0.5)]):
        px.graphics.set_color(*color)
        px.graphics.rectangle("fill", i * 160, 200, 160, 280)

    px.graphics.set_blend_mode(MODES[mode])
    px.graphics.set_color(1, 0.8, 0.3, 0.8)
    px.graphics.circle("fill", x, y, 60)
    px.graphics.set_color(0.3, 0.8, 1, 0.8)
    px.graphics.circle("fill", x2, y2, 40)
    px.graphics.set_blend_mode("alpha")

    # Barras de los gatillos, abajo a la izquierda y a la derecha.
    for name, left in (("triggerleft", 10), ("triggerright", 530)):
        px.graphics.set_color(1, 1, 1)
        px.graphics.rectangle("line", left, 455, 100, 16)
        px.graphics.rectangle("fill", left, 455, 100 * px.gamepad.get_axis(name), 16)

    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Mandos: {px.gamepad.get_count()}   Mezcla: {MODES[mode]} (A o Espacio)   Vibrar: B", 10, 10)
    for number in range(1, px.gamepad.get_count() + 1):
        pressed = [b for b in ("a", "b", "x", "y", "start", "back", "leftshoulder", "rightshoulder",
                               "leftstick", "rightstick", "dpup", "dpdown", "dpleft", "dpright")
                   if px.gamepad.is_down(b, number)]
        axes = "  ".join(f"{short} {px.gamepad.get_axis(a, number):+.2f}" for short, a in (
            ("LX", "leftx"), ("LY", "lefty"), ("RX", "rightx"), ("RY", "righty"),
            ("LT", "triggerleft"), ("RT", "triggerright")))
        px.graphics.print(f"Mando {number}: {' '.join(pressed) or '-'}", 10, 20 + number * 40)
        px.graphics.print(axes, 10, 38 + number * 40)
    for i, text in enumerate(log):
        px.graphics.print(text, 400, 60 + i * 18)


px.run("Probador de mandos", 640, 480)
