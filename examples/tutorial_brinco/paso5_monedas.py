# Paso 5: monedas que giran, puntos y sonido.
import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
SOLID = "#dB"  # caracteres que no se pueden atravesar
PLAYER_SPEED = 160   # px/s, sin inercia
GRAVITY = 1500       # px/s²
JUMP_SPEED = 520     # px/s hacia arriba
MAX_FALL = 600       # px/s
COIN_POINTS = 10
COIN_BOX = 12


def strip(sprite, width, height):
    """Recortes de una hoja con los fotogramas en fila, de izquierda a derecha."""
    return [px.graphics.new_quad(i * width, 0, width, height) for i in range(sprite.width // width)]


def load():
    global level, tiles, player, hero, hero_frames, time
    global coin_sheet, coin_frames, coins, score, coins_taken, sounds
    level = px.tilemap.load("levels/1.txt", tile_size=TILE)
    # Un "#" con otro sólido encima se dibuja como tierra ("d"); si no, hierba.
    # Primero se decide y después se cambia: si se cambiara mientras se recorre,
    # la fila de abajo vería una "d" encima en lugar de un "#".
    covered = [(col, row) for col, row in level.find("#") if level.get(col, row - 1) in SOLID]
    for col, row in covered:
        level.set(col, row, "d")
    tiles = {
        "#": px.graphics.new_sprite("assets/grass.png"),
        "d": px.graphics.new_sprite("assets/dirt.png"),
        "B": px.graphics.new_sprite("assets/stone.png"),
    }
    hero = px.graphics.new_sprite("assets/hero.png")
    hero_frames = strip(hero, 24, 32)   # 0 quieto, 1-4 correr, 5 en el aire
    coin_sheet = px.graphics.new_sprite("assets/coin.png")
    coin_frames = strip(coin_sheet, 16, 16)
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav") for name in ("jump", "coin")}
    px.graphics.set_font(px.graphics.new_font(size=22))

    coins = []
    for col, row in level.find("o"):
        cell = level.cell_rect(col, row)
        coins.append(px.Rect(cell.x + (TILE - COIN_BOX) / 2, cell.y + (TILE - COIN_BOX) / 2, COIN_BOX, COIN_BOX))
    # Lo que se mueve o desaparece ya está en las listas: se quita del mapa.
    for col, row in level.find("o"):
        level.set(col, row, ".")
    score, coins_taken = 0, 0
    px.graphics.set_background_color(0.45, 0.7, 0.95)
    time = 0.0  # segundos desde el inicio, para las animaciones
    player = new_player()


def new_player():
    """El personaje en la casilla P, apoyado en su fondo y centrado."""
    cell = level.cell_rect(*level.find("P")[0])
    return {"box": px.Rect(cell.x + 7, cell.bottom - 30, 18, 30), "vy": 0.0, "on_ground": False,
            "facing": 1, "moving": False}


def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "space" and player["on_ground"]:
        player["vy"] = -JUMP_SPEED
        sounds["jump"].play()


def update(dt):
    global player, time
    time += dt
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    player["moving"] = axis != 0
    if axis:
        player["facing"] = axis
    # Se avanza con la velocidad media del fotograma (la de antes y la de
    # después de la gravedad): así el salto sube lo mismo a 60 que a 10 FPS.
    old_vy = player["vy"]
    player["vy"] = min(old_vy + GRAVITY * dt, MAX_FALL)
    dy = (old_vy + player["vy"]) / 2 * dt
    hit = level.move(player["box"], axis * PLAYER_SPEED * dt, dy, solid=SOLID)
    if hit.bottom or hit.top:
        player["vy"] = 0.0
    player["on_ground"] = hit.bottom
    box = player["box"]
    # Bordes del nivel: no se sale por los lados.
    box.x = min(max(box.x, 0), level.pixel_width - box.width)
    if box.top > level.pixel_height:
        player = new_player()  # cayó por un hueco: vuelve al principio
    take_coins()


def take_coins():
    global coins, score, coins_taken
    box = player["box"]
    taken = [coin for coin in coins if coin.overlaps(box)]
    if taken:
        coins = [coin for coin in coins if coin not in taken]
        coins_taken += len(taken)
        score += COIN_POINTS * len(taken)
        sounds["coin"].play()


def animation_frame(count, fps, offset=0.0):
    """Índice del fotograma que toca ahora en una animación que se repite."""
    return int((time + offset) * fps) % count


def hero_quad():
    if not player["on_ground"]:
        return hero_frames[5]  # en el aire
    if player["moving"]:
        return hero_frames[1 + animation_frame(4, 10)]  # correr: fotogramas 1-4
    return hero_frames[0]


def camera_x():
    """Izquierda de la vista: centrada en el personaje, sin salir del nivel."""
    center = player["box"].x + player["box"].width / 2
    return min(max(center - WIDTH / 2, 0), level.pixel_width - WIDTH)


def draw():
    # Todo lo del nivel se dibuja desplazado por la cámara...
    px.graphics.push()
    px.graphics.translate(-round(camera_x()), 0)
    level.draw(tiles)
    for i, coin in enumerate(coins):
        # Cada moneda empieza su giro en un momento distinto.
        quad = coin_frames[animation_frame(4, 8, offset=i * 0.13)]
        px.graphics.draw(coin_sheet, coin.x - 2, coin.y - 2, quad=quad)
    box = player["box"]
    # La imagen mide 24×32 y la caja 18×30: se dibuja 3 px a la izquierda y 2 arriba.
    px.graphics.draw(hero, box.x - 3, box.y - 2, quad=hero_quad(), flip_x=player["facing"] < 0)
    px.graphics.pop()
    # ...y el marcador, después del pop, queda fijo en la pantalla.
    px.graphics.set_color(0.1, 0.1, 0.2)
    px.graphics.print(f"Puntos: {score}", 14, 10)
    px.graphics.print(f"Monedas: {coins_taken}", 190, 10)


px.run("Paso 5: monedas", WIDTH, HEIGHT)
