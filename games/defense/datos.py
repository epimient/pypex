"""Medidas y reglas de Fortín: números que no cambian durante la partida.

Como no cambian, las escenas pueden traerlos con ``from datos import ...``.
"""

WIDTH, HEIGHT = 640, 480
TILE = 32
PANEL_Y = 13 * TILE           # el mapa ocupa 20×13 casillas; debajo, el panel
BLOCKED = "#~T"               # no se pasa: roca, agua y torres
MAPS = 2
WAVES_PER_MAP = 5
START_GOLD = 60
WAVE_BONUS = 10
CASTLE_LIVES = 10
SPAWN_EVERY = 1.2             # s entre enemigo y enemigo
MAP_DONE_TIME = 2.0           # s que se ve «¡Mapa superado!»
RESULT_DELAY = 1.0            # s antes de poder salir de victoria o derrota
POINTS_PER_LIFE = 50

TOWERS = {
    "ballesta": {"name": "Ballesta", "cost": 20, "range": 96, "reload": 0.6, "damage": 2, "speed": 400},
    "bombarda": {"name": "Bombarda", "cost": 40, "range": 128, "reload": 1.6, "damage": 3, "speed": 200,
                 "blast": 40},
}
ENEMIES = {
    "caracol": {"hp": 6, "speed": 40, "gold": 5, "harm": 1, "points": 10, "color": (0.9, 0.5, 0.15)},
    "liebre": {"hp": 3, "speed": 85, "gold": 4, "harm": 1, "points": 10, "color": (0.6, 0.6, 0.65)},
    "jabali": {"hp": 20, "speed": 30, "gold": 15, "harm": 3, "points": 30, "color": (0.4, 0.25, 0.15)},
}
# Oleadas de cada mapa: (cuántos, de qué tipo), en orden de salida.
WAVES = {
    1: [[(6, "caracol")],
        [(8, "caracol"), (2, "liebre")],
        [(10, "liebre")],
        [(8, "caracol"), (2, "jabali")],
        [(6, "caracol"), (6, "liebre"), (4, "jabali")]],
    2: [[(8, "caracol")],
        [(6, "caracol"), (6, "liebre")],
        [(12, "liebre"), (2, "jabali")],
        [(10, "caracol"), (4, "jabali")],
        [(10, "caracol"), (10, "liebre"), (6, "jabali")]],
}
HP_FACTOR = {1: 1.0, 2: 1.5}  # el mapa 2 tiene enemigos más duros
