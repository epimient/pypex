"""Invasores de PyPex, el juego de referencia 0.1.

Uso::

    python games/invaders/main.py

Flechas o A/D para moverse, Espacio para disparar, Escape para salir.
Desde 0.2 tiene efectos de sonido; sin salida de audio, el juego sigue en silencio.
Desde 0.7 guarda el récord con ``px.save`` y se juega también con mando:
palanca o cruceta para moverse, A para disparar y empezar.
"""

import pypex as px
from pypex import Rect

# --- Medidas y reglas --------------------------------------------------------

WIDTH, HEIGHT = 640, 480
PLAYER_Y = 424
PLAYER_SPEED = 220
PLAYER_BULLET_SPEED = 330
ENEMY_BULLET_SPEED = 170
ENEMY_ROWS, ENEMY_COLUMNS = 4, 8
ENEMY_SIZE = 24
ENEMY_STEP_X, ENEMY_STEP_Y = 48, 34
# La formación empieza centrada: 7 huecos de 48 px más un enemigo de 24 px.
ENEMY_START_X = (WIDTH - ((ENEMY_COLUMNS - 1) * ENEMY_STEP_X + ENEMY_SIZE)) / 2
ENEMY_START_Y = 80
DEFENSE_LINE = 440
MAX_ENEMY_BULLETS = 4
RESULT_DELAY = 1.0  # segundos antes de poder reiniciar, para no saltarse el resultado


def points_for_row(row):
    """Puntos de una fila, de arriba (40) hacia abajo (10)."""
    if not 0 <= row < ENEMY_ROWS:
        raise ValueError("La fila enemiga debe estar entre 0 y 3.")
    return 40 - row * 10


def formation_speed(destroyed):
    """Velocidad de la formación, limitada a tres veces la inicial."""
    return 40.0 * min(1.05 ** max(destroyed, 0), 3.0)


def fire_interval(destroyed):
    """Segundos entre disparos enemigos: de 1,2 a 0,5."""
    total = ENEMY_ROWS * ENEMY_COLUMNS
    return 1.2 - 0.7 * min(max(destroyed, 0), total) / total


# Ochenta estrellas fijas (x, y, tamaño); una de cada tres mide 2 px.
STARS = [
    ((i * 73 + 11) % WIDTH, (i * 47 + 19) % 390 + 30, 2 if i % 3 == 0 else 1)
    for i in range(80)
]

# --- Estado ------------------------------------------------------------------

state = "start"  # "start", "play" o "result"
record = 0  # la mejor puntuación, guardada entre partidas
new_record = False


def load_record():
    """El récord guardado; 0 si no hay o si el archivo está dañado."""
    try:
        saved = px.save.read("record", 0)
    except ValueError:  # archivo dañado: mejor empezar de cero que no poder jugar
        return 0
    return saved if isinstance(saved, int) and saved >= 0 else 0


def load():
    global images, font, sounds, record
    px.window.set_scale(2)  # ventana al doble y nítida; las coordenadas no cambian (0.8)
    record = load_record()
    images = {
        name: px.graphics.new_sprite(f"assets/{name}.png")
        for name in (
            "player",
            "enemy_top",
            "enemy_mid",
            "enemy_bottom",
            "bullet_player",
            "bullet_enemy",
        )
    }
    font = px.graphics.new_font(size=28)
    px.graphics.set_font(font)
    sounds = {
        name: px.audio.new_source(f"sounds/{name}.wav")
        for name in ("shoot", "explosion", "hit")
    }


def new_game():
    """Prepara una partida nueva y pasa a jugar."""
    global state, score, lives, destroyed, player, enemies, bullet, enemy_bullets
    global direction, fire_timer, next_column
    state = "play"
    score, lives, destroyed = 0, 3, 0
    player = {"x": (WIDTH - 32) / 2, "y": PLAYER_Y, "invulnerable": 0.0, "blink": 0.0}
    sprites = ["enemy_top", "enemy_mid", "enemy_mid", "enemy_bottom"]
    enemies = [
        {
            "x": ENEMY_START_X + column * ENEMY_STEP_X,
            "y": ENEMY_START_Y + row * ENEMY_STEP_Y,
            "row": row,
            "column": column,
            "image": images[sprites[row]],
        }
        for row in range(ENEMY_ROWS)
        for column in range(ENEMY_COLUMNS)
    ]
    bullet = None  # solo una bala propia a la vez
    enemy_bullets = []
    direction, fire_timer, next_column = 1, 0.0, 0


def finish(victory):
    global state, won, result_time, record, new_record
    state, won, result_time = "result", victory, 0.0
    new_record = score > record
    if new_record:
        record = score
        px.save.write("record", record)  # al terminar, no al cerrar: así no se pierde


# --- Zonas de impacto --------------------------------------------------------


def player_box():
    return Rect(player["x"] + 4, player["y"] + 6, 24, 20)


def enemy_box(enemy):
    return Rect(enemy["x"] + 2, enemy["y"] + 3, 20, 18)


def bullet_box(shot, image, travel=0.0):
    """Zona de la bala; ``travel`` alarga la caja hacia atrás para cubrir todo
    el recorrido del fotograma y que una bala rápida no atraviese al enemigo."""
    if travel >= 0:  # baja: el recorrido queda por encima
        return Rect(shot["x"], shot["y"] - travel, image.width, image.height + travel)
    return Rect(shot["x"], shot["y"], image.width, image.height - travel)


# --- Entrada -----------------------------------------------------------------


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())
    elif key in ("space", "return"):
        if state == "start" or (state == "result" and result_time >= RESULT_DELAY):
            new_game()


def gamepadpressed(gamepad, button):
    # Con mando, A o Start hacen lo mismo que Espacio.
    if button in ("a", "start"):
        keypressed("space")


def gamepad_axis():
    """-1, 0 o 1 según la palanca izquierda o la cruceta de cualquier mando."""
    axis = 0
    for number in range(1, px.gamepad.get_count() + 1):
        stick = px.gamepad.get_axis("leftx", number)
        axis += (px.gamepad.is_down("dpright", number) or stick > 0.5) - (
            px.gamepad.is_down("dpleft", number) or stick < -0.5)
    return max(-1, min(1, axis))


def gamepad_fire():
    return any(px.gamepad.is_down("a", n) for n in range(1, px.gamepad.get_count() + 1))


# --- Actualización -----------------------------------------------------------


def update(dt):
    global result_time
    if state == "result":
        result_time += dt
    if state != "play":
        return
    move_player(dt)
    move_formation(dt)
    move_bullets(dt)
    if state == "play" and not enemies:
        finish(victory=True)
    elif state == "play" and any(e["y"] + ENEMY_SIZE > DEFENSE_LINE for e in enemies):
        finish(victory=False)


def move_player(dt):
    global bullet
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a") or gamepad_axis()
    max_x = WIDTH - images["player"].width
    player["x"] = min(max(player["x"] + axis * PLAYER_SPEED * dt, 0), max_x)
    if player["invulnerable"] > 0:
        player["invulnerable"] = max(0.0, player["invulnerable"] - dt)
        player["blink"] += dt
    if bullet is None and (px.keyboard.is_down("space") or gamepad_fire()):
        bullet = {"x": player["x"] + 14, "y": player["y"] - images["bullet_player"].height}
        sounds["shoot"].play()


def move_formation(dt):
    global direction, fire_timer
    if not enemies:
        return
    step = direction * formation_speed(destroyed) * dt
    left = min(e["x"] for e in enemies)
    right = max(e["x"] + ENEMY_SIZE for e in enemies)
    if left + step < 0 or right + step > WIDTH:
        direction = -direction
        for enemy in enemies:
            enemy["y"] += 16
    else:
        for enemy in enemies:
            enemy["x"] += step

    fire_timer += dt
    if fire_timer >= fire_interval(destroyed):
        fire_timer = 0.0
        enemy_fire()


def enemy_fire():
    """Dispara el enemigo más bajo de cada columna, por turnos."""
    global next_column
    if len(enemy_bullets) >= MAX_ENEMY_BULLETS:
        return
    lowest = {}
    for enemy in enemies:
        if enemy["column"] not in lowest or enemy["row"] > lowest[enemy["column"]]["row"]:
            lowest[enemy["column"]] = enemy
    columns = sorted(lowest)
    shooter = lowest[columns[next_column % len(columns)]]
    next_column += 1
    enemy_bullets.append({"x": shooter["x"] + 9, "y": shooter["y"] + ENEMY_SIZE})


def move_bullets(dt):
    global bullet, enemy_bullets
    if bullet is not None:
        travel = PLAYER_BULLET_SPEED * dt
        bullet["y"] -= travel
        if bullet["y"] < -images["bullet_player"].height:
            bullet = None
        else:
            check_player_bullet(-travel)

    for shot in enemy_bullets:
        shot["y"] += ENEMY_BULLET_SPEED * dt
    # Se crea una lista nueva en vez de borrar mientras se recorre.
    enemy_bullets = [shot for shot in enemy_bullets if shot["y"] <= HEIGHT]
    check_enemy_bullets(ENEMY_BULLET_SPEED * dt)


def check_player_bullet(travel=0.0):
    """Si la bala propia toca a un enemigo, ambos desaparecen y se suman puntos."""
    global bullet, score, destroyed
    box = bullet_box(bullet, images["bullet_player"], travel)
    for enemy in enemies:
        if box.overlaps(enemy_box(enemy)):
            enemies.remove(enemy)
            bullet = None
            destroyed += 1
            score += points_for_row(enemy["row"])
            sounds["explosion"].play()
            return


def check_enemy_bullets(travel=0.0):
    """Busca la primera bala enemiga que toca la nave y aplica el impacto."""
    global enemy_bullets
    target = player_box()
    for shot in enemy_bullets:
        if bullet_box(shot, images["bullet_enemy"], travel).overlaps(target):
            enemy_bullets = [other for other in enemy_bullets if other is not shot]
            hit_player()
            return


def hit_player():
    """Resta una vida salvo invulnerabilidad: limpia balas y recoloca la nave."""
    global lives, enemy_bullets
    if player["invulnerable"] > 0:
        return
    lives -= 1
    sounds["hit"].play()
    enemy_bullets = []
    player["x"] = (WIDTH - images["player"].width) / 2
    player["invulnerable"], player["blink"] = 1.0, 0.0
    if lives == 0:
        finish(victory=False)


# --- Dibujo ------------------------------------------------------------------


def centered(text, y, color):
    px.graphics.set_color(*color)
    width, _ = font.measure(text)
    px.graphics.print(text, (WIDTH - width) / 2, y)


def draw():
    white, yellow = (1, 1, 1), (1, 0.8, 0.3)
    if state == "start":
        centered("INVASORES DE PYPEX", 120, (0.3, 0.9, 1))
        centered("Mueve: flechas o A / D", 205, white)
        centered("Dispara: Espacio", 245, white)
        centered("Con mando: palanca o cruceta y A", 285, white)
        centered("Pulsa Espacio o A para empezar", 325, yellow)
        if record:
            centered(f"Récord: {record}", 395, white)
    elif state == "play":
        draw_play()
    else:
        if won:
            centered("VICTORIA", 135, (0.3, 1, 0.7))
        else:
            centered("DERROTA", 135, (1, 0.4, 0.4))
        centered(f"Puntos: {score}", 215, white)
        centered(f"Vidas: {lives}", 255, white)
        if new_record:
            centered("¡Nuevo récord!", 175, yellow)
        else:
            centered(f"Récord: {record}", 295, white)
        if result_time >= RESULT_DELAY:
            centered("Pulsa Espacio para reiniciar", 330, yellow)


def draw_play():
    px.graphics.set_color(0.35, 0.4, 0.55)
    for x, y, size in STARS:
        px.graphics.rectangle("fill", x, y, size, size)

    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Puntos: {score}", 16, 10)
    centered(f"Récord: {max(record, score)}", 10, (1, 1, 1))
    px.graphics.print(f"Vidas: {lives}", 485, 10)

    for enemy in enemies:
        px.graphics.draw(enemy["image"], enemy["x"], enemy["y"])
    blinking = player["invulnerable"] > 0 and int(player["blink"] * 10) % 2
    if not blinking:
        px.graphics.draw(images["player"], player["x"], player["y"])
    if bullet is not None:
        px.graphics.draw(images["bullet_player"], bullet["x"], bullet["y"])
    for shot in enemy_bullets:
        px.graphics.draw(images["bullet_enemy"], shot["x"], shot["y"])


if __name__ == "__main__":
    px.run("Invasores de PyPex", WIDTH, HEIGHT)
