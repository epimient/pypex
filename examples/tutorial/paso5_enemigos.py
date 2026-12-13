# Paso 5: una formación de 4×8 enemigos que va de lado a lado y baja.
import pypex as px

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
FORMATION_SPEED = 40


def load():
    global images
    images = {
        name: px.graphics.new_sprite(f"assets/{name}.png")
        for name in ("player", "enemy_top", "enemy_mid", "enemy_bottom", "bullet_player")
    }
    new_game()


def new_game():
    """Coloca la nave y crea la formación. Más adelante servirá para reiniciar."""
    global player, enemies, bullet, direction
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


def update(dt):
    # update() crece: lo repartimos en funciones con nombre.
    move_player(dt)
    move_formation(dt)
    move_bullets(dt)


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
    step = direction * FORMATION_SPEED * dt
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


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    for enemy in enemies:
        px.graphics.draw(enemy["image"], enemy["x"], enemy["y"])
    px.graphics.draw(images["player"], player["x"], player["y"])
    if bullet is not None:
        px.graphics.draw(images["bullet_player"], bullet["x"], bullet["y"])


px.run("Paso 5: enemigos", WIDTH, HEIGHT)
