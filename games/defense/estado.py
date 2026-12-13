"""Lo que comparten las escenas: los puntos de la partida en curso.

Las escenas lo leen y lo cambian con ``import estado`` y ``estado.score``.
Con ``from estado import score`` cada escena tendría su propia copia del
número y los cambios de una no los vería otra.
"""

score = 0               # puntos de toda la partida
defeated = 0            # enemigos derrotados en toda la partida
map_number = 1          # mapa que se está jugando
score_at_start = 0      # puntos al empezar el mapa: «Reiniciar mapa» vuelve aquí
defeated_at_start = 0


def new_game():
    global score, defeated, map_number
    score, defeated, map_number = 0, 0, 1
