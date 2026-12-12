"""Medidas y reglas del juego de referencia 0.1."""

WIDTH = 640
HEIGHT = 480
PLAYER_Y = 424
PLAYER_SPEED = 220.0
PLAYER_BULLET_SPEED = 330.0
ENEMY_BULLET_SPEED = 170.0
ENEMY_COLUMNS = 8
ENEMY_ROWS = 4
ENEMY_WIDTH = 24
ENEMY_HEIGHT = 24
ENEMY_STEP_X = 52
ENEMY_STEP_Y = 34
ENEMY_START_X = 126
ENEMY_START_Y = 80
DEFENSE_LINE = 440
MAX_ENEMY_BULLETS = 4


def points_for_row(row: int) -> int:
    """Puntos de una fila, de arriba hacia abajo."""
    if not 0 <= row < ENEMY_ROWS:
        raise ValueError("La fila enemiga debe estar entre 0 y 3.")
    return 40 - row * 10


def formation_speed(destroyed: int) -> float:
    """Velocidad de la formación, limitada a tres veces la inicial."""
    return 40.0 * min(1.05 ** max(destroyed, 0), 3.0)


def fire_interval(destroyed: int) -> float:
    """Intervalo de disparo enemigo entre 1,2 y 0,5 segundos."""
    fraction = min(max(destroyed, 0), ENEMY_ROWS * ENEMY_COLUMNS) / (
        ENEMY_ROWS * ENEMY_COLUMNS
    )
    return 1.2 - 0.7 * fraction


def star_positions() -> tuple[tuple[int, int], ...]:
    """Ochenta estrellas reproducibles, sin aleatoriedad global."""
    return tuple(((i * 73 + 11) % WIDTH, (i * 47 + 19) % 390 + 30) for i in range(80))
