"""Botones y pantallas con velo, compartidos por todas las escenas.

Un botón es un diccionario con su rectángulo, su texto y qué hace al pulsarlo.
Se activa al SOLTAR el ratón dentro de él, como en casi todos los programas.
"""

import pypex as px
import recursos
from datos import HEIGHT, WIDTH

pressed = None  # el botón pulsado, hasta que se suelta


def new_button(label, x, y, width, height, action, enabled=lambda: True):
    return {"label": label, "rect": px.Rect(x, y, width, height), "action": action, "enabled": enabled}


def mousepressed(buttons, x, y):
    """Apunta qué botón se pulsa; devuelve True si el clic cayó en uno."""
    global pressed
    pressed = next((b for b in buttons if b["rect"].contains(x, y) and b["enabled"]()), None)
    return pressed is not None


def mousereleased(x, y):
    global pressed
    if pressed is not None:
        button, pressed = pressed, None
        if button["rect"].contains(x, y) and button["enabled"]():
            button["action"]()


def screen(title, lines):
    """Velo oscuro con un título grande y unas líneas de texto, centrados."""
    px.graphics.set_color(0.05, 0.05, 0.1, 0.7)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    px.graphics.set_font(recursos.big_font)
    px.graphics.set_color(1, 0.85, 0.35)
    px.graphics.printf(title, 0, 100, WIDTH, "center")
    px.graphics.set_font(recursos.font)
    px.graphics.set_color(1, 1, 1)
    for i, line in enumerate(lines):
        px.graphics.printf(line, 0, 190 + i * 24, WIDTH, "center")


def draw_buttons(buttons):
    px.graphics.set_font(recursos.font)
    for button in buttons:
        draw_button(button)


def draw_button(button):
    rect = button["rect"]
    enabled = button["enabled"]()
    if not enabled:
        fill, text = (0.22, 0.22, 0.27), (0.5, 0.5, 0.55)
    elif button is pressed:
        fill, text = (0.95, 0.75, 0.3), (0.1, 0.1, 0.15)
    elif rect.contains(*px.mouse.get_position()) or button.get("selected", lambda: False)():
        fill, text = (0.4, 0.45, 0.62), (1, 1, 1)
    else:
        fill, text = (0.28, 0.3, 0.4), (1, 1, 1)
    px.graphics.set_color(*fill)
    px.graphics.rectangle("fill", rect.x, rect.y, rect.width, rect.height)
    left, width = rect.x, rect.width
    if "icon" in button:   # botón de torre: dibujo a la izquierda, texto a la derecha
        px.graphics.draw(recursos.images[button["icon"]], rect.x + 2, rect.y + 6)
        if not enabled:    # apagado: un velo del color del botón encima del dibujo
            px.graphics.set_color(*fill, 0.6)
            px.graphics.rectangle("fill", rect.x + 2, rect.y + 6, 32, 32)
        left, width = rect.x + 32, rect.width - 34
    px.graphics.set_color(0.08, 0.08, 0.12)
    px.graphics.rectangle("line", rect.x, rect.y, rect.width, rect.height)
    px.graphics.set_color(*text)
    # Alto del texto: el de una línea por el número de líneas.
    text_height = recursos.font.measure("Ag")[1] * (button["label"].count("\n") + 1)
    px.graphics.printf(button["label"], left, rect.y + (rect.height - text_height) / 2, width, "center")
