# Paso 7: pantallas de inicio y resultado, victoria y derrota.
import pypex as px
from pypex import Rect

WIDTH, HEIGHT = 640, 480
PLAYER_Y = 424
PLAYER_SPEED = 220
PLAYER_BULLET_SPEED = 330
ENEMY_ROWS, ENEMY_COLUMNS = 4, 8
ENEMY_SIZE = 24
ENEMY_STEP_X, ENEMY_STEP_Y = 48, 34
# La formación empieza centrada: 7 huecos de 48 px más un enemigo de 24 px.
ENEMY_START_X = (WIDTH - ((ENEMY_COLUMNS - 1) * ENEMY_STEP_X + ENEMY_SIZE)) / 2
ENEMY_START_Y = 80
DEFENSE_LINE = 440  # si un enemigo la cruza, se pierde
RESULT_DELAY = 1.0  # segundos antes de poder reiniciar


def points_for_row(row):
    """Puntos de una fila, de arriba (40) hacia abajo (10)."""
    return 40 - row * 10


def formation_speed(destroyed):
    """La formación acelera un 5 % por enemigo destruido, hasta 3 veces."""
    return 40.0 * min(1.05 ** max(destroyed, 0), 3.0)

# La pantalla actual: "start" (portada), "play" (partida) o "result".
state = "start"


def load():
    global images, font
    images = {
        name: px.graphics.new_sprite(f"assets/{name}.png")
        for name in ("player", "enemy_top", "enemy_mid", "enemy_bottom", "bullet_player")
    }
    font = px.graphics.new_font(size=28)
    px.graphics.set_font(font)
    # Ya no empezamos la partida aquí: la portada espera a que se pulse Espacio.


def new_game():
    """Coloca la nave y crea la formación. Más adelante servirá para reiniciar."""
    global state, player, enemies, bullet, direction, score, destroyed
    state = "play"
    player = {"x": (WIDTH - 32) / 2, "y": PLAYER_Y}
    sprites = ["enemy_top", "enemy_mid", "enemy_mid", "enemy_bottom"]
    # Una lista con un diccionario por enemigo.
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
    bullet = None
    direction = 1  # 1 = derecha, -1 = izquierda
    score, destroyed = 0, 0


def finish(victory):
    """Termina la partida y pasa a la pantalla de resultado."""
    global state, won, result_time
    state, won, result_time = "result", victory, 0.0


# --- Zonas de impacto: algo menores que la imagen, para que sea justo ---


def player_box():
    return Rect(player["x"] + 4, player["y"] + 6, 24, 20)


def enemy_box(enemy):
    return Rect(enemy["x"] + 2, enemy["y"] + 3, 20, 18)


def bullet_box(shot, image):
    return Rect(shot["x"], shot["y"], image.width, image.height)


def update(dt):
    global result_time
    if state == "result":
        result_time += dt
    if state != "play":
        return  # en la portada y el resultado no se mueve nada
    move_player(dt)
    move_formation(dt)
    move_bullets(dt)
    if not enemies:
        finish(victory=True)
    elif any(e["y"] + ENEMY_SIZE > DEFENSE_LINE for e in enemies):
        finish(victory=False)


def move_player(dt):
    global bullet
    # True cuenta como 1 y False como 0: derecha - izquierda da -1, 0 o 1.
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    max_x = WIDTH - images["player"].width
    player["x"] = min(max(player["x"] + axis * PLAYER_SPEED * dt, 0), max_x)
    if bullet is None and px.keyboard.is_down("space"):
        bullet = {"x": player["x"] + 14, "y": player["y"] - images["bullet_player"].height}


def move_formation(dt):
    global direction
    if not enemies:
        return
    step = direction * formation_speed(destroyed) * dt
    left = min(e["x"] for e in enemies)
    right = max(e["x"] + ENEMY_SIZE for e in enemies)
    if left + step < 0 or right + step > WIDTH:
        # Al tocar un borde: cambiar de sentido y bajar 16 px.
        direction = -direction
        for enemy in enemies:
            enemy["y"] += 16
    else:
        for enemy in enemies:
            enemy["x"] += step


def move_bullets(dt):
    global bullet
    if bullet is not None:
        bullet["y"] -= PLAYER_BULLET_SPEED * dt
        if bullet["y"] < -images["bullet_player"].height:
            bullet = None
        else:
            check_player_bullet()


def check_player_bullet():
    """Si la bala toca a un enemigo, ambos desaparecen y se suman puntos."""
    global bullet, score, destroyed
    box = bullet_box(bullet, images["bullet_player"])
    for enemy in enemies:
        if box.overlaps(enemy_box(enemy)):
            enemies.remove(enemy)
            bullet = None
            destroyed += 1
            score += points_for_row(enemy["row"])
            return  # una bala solo destruye un enemigo


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key in ("space", "return"):
        # El retraso evita reiniciar sin querer mientras aún se dispara.
        if state == "start" or (state == "result" and result_time >= RESULT_DELAY):
            new_game()


def centered(text, y, color):
    """Escribe un texto centrado en horizontal."""
    px.graphics.set_color(*color)
    width, _ = font.measure(text)
    px.graphics.print(text, (WIDTH - width) / 2, y)


def draw():
    white, yellow = (1, 1, 1), (1, 0.8, 0.3)
    if state == "start":
        centered("INVASORES DE PYPEX", 120, (0.3, 0.9, 1))
        centered("Mueve: flechas o A / D", 205, white)
        centered("Dispara: Espacio", 245, white)
        centered("Pulsa Espacio para empezar", 325, yellow)
    elif state == "play":
        draw_play()
    else:
        if won:
            centered("VICTORIA", 135, (0.3, 1, 0.7))
        else:
            centered("DERROTA", 135, (1, 0.4, 0.4))
        centered(f"Puntos: {score}", 215, white)
        if result_time >= RESULT_DELAY:
            centered("Pulsa Espacio para reiniciar", 330, yellow)


def draw_play():
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Puntos: {score}", 16, 10)
    for enemy in enemies:
        px.graphics.draw(enemy["image"], enemy["x"], enemy["y"])
    px.graphics.draw(images["player"], player["x"], player["y"])
    if bullet is not None:
        px.graphics.draw(images["bullet_player"], bullet["x"], bullet["y"])


px.run("Paso 7: pantallas", WIDTH, HEIGHT)
