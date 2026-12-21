"""Escena del título: el mapa 1 de fondo, «Jugar» y «Salir»."""

import estado
import interfaz
import partida
import pypex as px
import recursos
from datos import TILE


def load():
    global level, buttons
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    buttons = [
        interfaz.new_button("Jugar", 240, 260, 160, 44, play),
        interfaz.new_button("Salir", 240, 316, 160, 44, px.quit),
    ]


def play():
    estado.new_game()
    px.scene.switch(partida, 1)


def keypressed(key):
    if key == "escape":
        px.quit()
    else:
        interfaz.keypressed(buttons, key)


def mousepressed(x, y, button):
    if button == 1:
        interfaz.mousepressed(buttons, x, y)


def mousereleased(x, y, button):
    if button == 1:
        interfaz.mousereleased(x, y)


def draw():
    recursos.tiles["~"] = recursos.images["water1"]
    level.draw(recursos.tiles)
    interfaz.screen("FORTÍN", ["Coloca torres para que los enemigos no lleguen al castillo.",
                               "Clic: construir · clic derecho: vender · 1 y 2: torre · Espacio: oleada · F: ×2 · Esc: pausa",
                               "Mando: palanca, A construye, B vende, X oleada, Y ×2, Start pausa"])
    interfaz.draw_buttons(buttons)
