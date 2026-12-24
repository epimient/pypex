"""Fortín, el juego de defensa de torres de referencia de PyPex.

Coloca torres para que los enemigos no lleguen al castillo. Las torres son
obstáculos: al poner una, los enemigos buscan otro camino, pero nunca se puede
cerrar el paso del todo. Diseño en docs/diseno-defensa.md.

Desde 0.5 está organizado en escenas (docs/tutorial/escenas.md):

    main.py           arranca: carga los recursos y abre el título
    datos.py          medidas y reglas que no cambian
    recursos.py       imágenes, sonidos y fuentes, compartidos
    estado.py         lo que comparten las escenas: puntos y mapa actual
    interfaz.py       botones y pantallas con velo
    titulo.py         escena del título
    partida.py        escena de la partida: mapa, torres, enemigos, oleadas
    pausa.py          escena de pausa, encima de la partida
    mapa_superado.py  escena «¡Mapa superado!», encima de la partida
    resultado.py      escena de victoria o derrota, encima de la partida

El mismo juego en un solo archivo es el paso 7 del tutorial:
examples/tutorial_fortin/paso7_juego.py.

Uso::

    python games/defense/main.py      # o: pypex run games/defense

Desde 0.7 se juega también con mando: la palanca izquierda o la cruceta
mueven un cursor, A construye o pulsa un botón, B vende, X lanza la oleada,
Y acelera, L y R eligen la torre y Start pausa.
"""

import interfaz
import pypex as px
import recursos
import titulo
from datos import HEIGHT, WIDTH

mouse_position = (0, 0)


def load():
    px.window.set_scale(2)  # ventana al doble y nítida; las coordenadas no cambian (0.8)
    recursos.load()
    px.scene.switch(titulo)


# --- Mando ------------------------------------------------------------------------
# Estas funciones valen para todas las escenas: PyPex llama a las del juego y,
# además, a las de la escena de arriba (que añaden sus propios atajos).


def update(dt):
    global mouse_position
    if px.mouse.get_position() != mouse_position:  # se movió el ratón: manda él
        interfaz.use_mouse()
        mouse_position = px.mouse.get_position()  # después: use_mouse puede mover el puntero
    dx = px.gamepad.get_axis("leftx") + px.gamepad.is_down("dpright") - px.gamepad.is_down("dpleft")
    dy = px.gamepad.get_axis("lefty") + px.gamepad.is_down("dpdown") - px.gamepad.is_down("dpup")
    if dx or dy:
        interfaz.move_cursor(max(-1, min(1, dx)), max(-1, min(1, dy)), dt)


def keypressed(key):
    """Teclas de todas las escenas: el juego las recibe además de la escena de arriba."""
    if key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())


def gamepadpressed(gamepad, button):
    """A y B hacen clic izquierdo y derecho donde está el cursor."""
    click("mousepressed", button)


def gamepadreleased(gamepad, button):
    click("mousereleased", button)


def click(name, button):
    clicks = {"a": 1, "b": 2}
    scene = px.scene.current()
    if button in clicks and hasattr(scene, name):
        getattr(scene, name)(*interfaz.pointer(), clicks[button])


if __name__ == "__main__":
    px.run("Fortín", WIDTH, HEIGHT)
