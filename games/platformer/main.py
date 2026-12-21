"""Brinco, el juego de plataformas de referencia de PyPex 0.2.

Corre, salta, recoge monedas, pisa escarabajos y llega a la bandera en tres
niveles. El diseño completo está en docs/diseno-plataformas.md.

Uso::

    python games/platformer/main.py

Desde 0.7 se juega también con mando: palanca o cruceta para correr, A para
saltar (soltarlo pronto da un salto más bajo, como con el teclado).
"""

import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
SOLID = "#dB"  # no se atraviesan: suelo (hierba "#" o tierra "d") y piedra
LEVELS = 3

# Movimiento (sección 4 del diseño).
PLAYER_SPEED = 160   # px/s, sin inercia
GRAVITY = 1500       # px/s²
JUMP_SPEED = 520     # px/s hacia arriba
MAX_FALL = 600       # px/s
JUMP_CUT = 0.5       # al soltar el salto mientras sube, la velocidad se reduce
COYOTE_TIME = 0.1    # s para saltar después de dejar el suelo
JUMP_BUFFER = 0.1    # s que se recuerda una pulsación antes de aterrizar
STOMP_BOUNCE = 300   # px/s hacia arriba al pisar un enemigo
ENEMY_SPEED = 60     # px/s
JUMP_KEYS = ("space", "up", "w")
START_KEYS = ("space", "return")

# Reglas y puntos (secciones 5 y 6).
LIVES = 3
COIN_POINTS = 10
STOMP_POINTS = 50
LEVEL_POINTS = 100
LIFE_BONUS = 20          # por cada vida que queda al superar un nivel
INVULNERABLE_TIME = 1.0  # s tras perder una vida
LEVEL_DONE_TIME = 1.5    # s del aviso «¡Nivel N superado!»
RESULT_DELAY = 1.0       # s antes de poder salir de victoria o derrota

# Zonas de impacto (sección 8): (ancho, alto) y desplazamiento del dibujo.
PLAYER_BOX, PLAYER_SPRITE = (18, 30), (-3, -2)
ENEMY_BOX, ENEMY_SPRITE = (26, 24), (-3, -8)
COIN_BOX = 12

CONTROLS = [  # acción, teclado y mando
    ("", "Teclado", "Mando"),
    ("Correr", "Flechas o A / D", "Palanca o cruceta"),
    ("Saltar", "Espacio, arriba o W", "A"),
    ("Pausa", "Esc", "Start"),
    ("Pantalla completa", "F11", ""),
]

state = "title"  # "title", "play", "pause", "level_done" o "result"


# --- Carga ----------------------------------------------------------------------


def strip(sprite, width, height):
    """Recortes de una hoja con los fotogramas en fila, de izquierda a derecha."""
    return [px.graphics.new_quad(i * width, 0, width, height) for i in range(sprite.width // width)]


def load():
    global tiles, sheets, frames, sounds, font, small, big_font, time, state
    px.window.set_scale(2)  # ventana al doble y nítida; las coordenadas no cambian (0.8)
    tiles = {
        "#": px.graphics.new_sprite("assets/grass.png"),
        "d": px.graphics.new_sprite("assets/dirt.png"),
        "B": px.graphics.new_sprite("assets/stone.png"),
        "^": px.graphics.new_sprite("assets/spikes.png"),
    }
    sheets = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in ("hero", "enemy", "coin", "flag")}
    frames = {
        "hero": strip(sheets["hero"], 24, 32),   # 0 quieto, 1-4 correr, 5 en el aire
        "enemy": strip(sheets["enemy"], 32, 32),
        "coin": strip(sheets["coin"], 16, 16),
        "flag": strip(sheets["flag"], 32, 64),
    }
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav") for name in ("jump", "coin", "stomp", "hit", "flag")}
    # La música se lee a trozos mientras suena ("stream", desde PyPex 0.10).
    music = px.audio.new_source("sounds/music.wav", "stream")
    music.set_looping(True)
    music.set_volume(0.5)
    music.play()
    font = px.graphics.new_font(size=22)
    small = px.graphics.new_font(size=18)
    big_font = px.graphics.new_font(size=64)
    px.graphics.set_background_color(0.45, 0.7, 0.95)
    time = 0.0  # segundos desde el inicio, para las animaciones
    state = "title"
    new_game()
    state = "title"  # el nivel 1 se ve de fondo en la pantalla de inicio


def new_game():
    global state, score, coins_taken, lives
    score, coins_taken, lives = 0, 0, LIVES
    start_level(1)
    state = "play"


def start_level(number):
    """Carga un nivel y saca de él al personaje, las monedas, enemigos y la meta."""
    global level, level_number, player, coins, enemies, spikes, flag, invulnerable
    level_number = number
    level = px.tilemap.load(f"levels/{number}.txt", tile_size=TILE)
    # Un "#" con otro sólido encima se dibuja como tierra ("d"); si no, hierba.
    # Primero se decide y después se cambia: si se cambiara mientras se recorre,
    # la fila de abajo vería una "d" encima en lugar de un "#".
    covered = [(col, row) for col, row in level.find("#") if level.get(col, row - 1) in SOLID]
    for col, row in covered:
        level.set(col, row, "d")

    coins = []
    for col, row in level.find("o"):
        cell = level.cell_rect(col, row)
        coins.append(px.Rect(cell.x + (TILE - COIN_BOX) / 2, cell.y + (TILE - COIN_BOX) / 2, COIN_BOX, COIN_BOX))
    enemies = []
    for col, row in level.find("e"):
        cell = level.cell_rect(col, row)
        width, height = ENEMY_BOX
        enemies.append({"box": px.Rect(cell.x + (TILE - width) / 2, cell.bottom - height, width, height),
                        "dir": -1})  # empiezan caminando hacia el jugador
    # Pinchos: solo hacen daño en su parte baja, donde están las puntas.
    spikes = [px.Rect(cell.x, cell.bottom - 12, TILE, 12)
              for cell in (level.cell_rect(c, r) for c, r in level.find("^"))]
    flag_cell = level.cell_rect(*level.find("F")[0])
    flag = px.Rect(flag_cell.x, flag_cell.bottom - 64, 16, 64)  # el poste
    # Lo que se mueve o desaparece ya está en las listas: se quita del mapa.
    for char in "oeF":
        for col, row in level.find(char):
            level.set(col, row, ".")

    player = new_player()
    invulnerable = 0.0


def new_player():
    """El personaje en la casilla P, apoyado en su fondo y centrado."""
    cell = level.cell_rect(*level.find("P")[0])
    width, height = PLAYER_BOX
    return {
        "box": px.Rect(cell.x + (TILE - width) / 2, cell.bottom - height, width, height),
        "vy": 0.0,
        "facing": 1,
        "moving": False,
        "on_ground": False,
        "since_ground": 0.0,          # tiempo desde que pisó suelo por última vez
        "since_jump_press": 99.0,     # tiempo desde la última pulsación de salto
    }


# --- Teclado ----------------------------------------------------------------------


def keypressed(key):
    global state
    if key == "escape":
        if state == "title":
            px.quit()
        elif state in ("play", "pause"):
            state = "pause" if state == "play" else "play"
        elif state == "result":
            keypressed("return")
    elif key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())
    elif state == "title" and key in START_KEYS:
        new_game()
    elif state == "result" and key in START_KEYS and result_time >= RESULT_DELAY:
        new_game()
        state = "title"
    elif state == "play" and key in JUMP_KEYS:
        player["since_jump_press"] = 0.0
    elif state == "pause":
        if key in START_KEYS:
            state = "play"
        elif key in ("r", "q"):
            new_game()
            state = "play" if key == "r" else "title"


def keyreleased(key):
    # Salto de altura variable: soltar pronto corta la subida.
    if state == "play" and key in JUMP_KEYS and player["vy"] < 0 and not px.keyboard.is_down(*JUMP_KEYS):
        player["vy"] *= JUMP_CUT


# --- Mando ------------------------------------------------------------------------
# Cada botón hace lo mismo que una tecla (Start: Enter o la pausa); así la lógica de
# arriba sirve para los dos.


def gamepadpressed(gamepad, button):
    if button == "a":
        keypressed("space")
    elif button == "start":
        keypressed("escape" if state in ("play", "pause") else "return")
    elif button in ("y", "back") and state == "pause":
        keypressed("r" if button == "y" else "q")


def gamepadreleased(gamepad, button):
    # Como keyreleased: soltar A pronto corta la subida.
    # shortcut: soltar una tecla de salto con A aún pulsado también corta; da igual al jugar.
    if button == "a" and state == "play" and player["vy"] < 0 and not px.keyboard.is_down(*JUMP_KEYS):
        player["vy"] *= JUMP_CUT


def gamepad_axis():
    """-1, 0 o 1 según la palanca izquierda o la cruceta de cualquier mando."""
    axis = 0
    for number in range(1, px.gamepad.get_count() + 1):
        stick = px.gamepad.get_axis("leftx", number)
        axis += (px.gamepad.is_down("dpright", number) or stick > 0.5) - (
            px.gamepad.is_down("dpleft", number) or stick < -0.5)
    return max(-1, min(1, axis))


# --- Lógica -----------------------------------------------------------------------


def update(dt):
    global time, state, level_done_time, result_time
    if state == "pause":
        return
    time += dt
    if state == "play":
        move_player(dt)
        move_enemies(dt)
        check_touches()
    elif state == "level_done":
        level_done_time += dt
        if level_done_time >= LEVEL_DONE_TIME:
            if level_number == LEVELS:
                finish(victory=True)
            else:
                start_level(level_number + 1)
                state = "play"
    elif state == "result":
        result_time += dt


def move_player(dt):
    global invulnerable
    invulnerable = max(0.0, invulnerable - dt)
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a") or gamepad_axis()
    player["moving"] = axis != 0
    if axis:
        player["facing"] = axis

    # Saltar si hay una pulsación reciente y se pisa suelo (o se pisaba hace poco).
    player["since_ground"] += dt
    player["since_jump_press"] += dt
    if player["since_jump_press"] <= JUMP_BUFFER and player["since_ground"] <= COYOTE_TIME:
        player["vy"] = -JUMP_SPEED
        player["since_jump_press"] = player["since_ground"] = 99.0
        sounds["jump"].play()

    # Se avanza con la velocidad media del fotograma (la de antes y la de
    # después de la gravedad): así el salto sube lo mismo a 60 que a 10 FPS.
    old_vy = player["vy"]
    player["vy"] = min(old_vy + GRAVITY * dt, MAX_FALL)
    dy = (old_vy + player["vy"]) / 2 * dt
    box = player["box"]
    player["previous_bottom"] = box.bottom  # para saber si pisa a un enemigo
    hit = level.move(box, axis * PLAYER_SPEED * dt, dy, solid=SOLID)
    if hit.bottom or hit.top:
        player["vy"] = 0.0
    player["on_ground"] = hit.bottom
    if hit.bottom:
        player["since_ground"] = 0.0
    # Bordes del nivel: no se sale por los lados.
    box.x = min(max(box.x, 0), level.pixel_width - box.width)


def move_enemies(dt):
    """Caminan y se dan la vuelta ante una pared o el borde de una plataforma."""
    for enemy in enemies:
        box, step = enemy["box"], enemy["dir"] * ENEMY_SPEED * dt
        front = box.right + step if enemy["dir"] > 0 else box.left + step
        below = level.get(*level.cell_at(front, box.bottom + 1))
        if below not in SOLID:
            enemy["dir"] = -enemy["dir"]  # no caen: borde de plataforma o hueco
            continue
        if level.move(box, step, 0, solid=SOLID):
            enemy["dir"] = -enemy["dir"]


def check_touches():
    """Monedas, enemigos, pinchos, caídas y bandera."""
    global coins, enemies, score, coins_taken, state, level_done_time
    box = player["box"]
    if box.top > level.pixel_height:
        lose_life()
        return

    taken = [coin for coin in coins if coin.overlaps(box)]
    if taken:
        coins = [coin for coin in coins if coin not in taken]
        coins_taken += len(taken)
        score += COIN_POINTS * len(taken)
        sounds["coin"].play()

    survivors = []
    hurt = False
    falling = player["vy"] > 0  # antes de rebotar: puede pisar a dos a la vez
    for enemy in enemies:
        if not enemy["box"].overlaps(box):
            survivors.append(enemy)
        elif falling and player["previous_bottom"] <= enemy["box"].y + enemy["box"].height / 2:
            # Venía cayendo desde arriba: lo pisa y rebota.
            score += STOMP_POINTS
            player["vy"] = -STOMP_BOUNCE
            sounds["stomp"].play()
        else:
            survivors.append(enemy)
            hurt = True
    enemies = survivors  # se reconstruye la lista en lugar de borrar mientras se recorre

    if any(spike.overlaps(box) for spike in spikes):
        hurt = True
    if hurt and invulnerable == 0:
        lose_life()
        return

    if flag.overlaps(box):
        score += LEVEL_POINTS + LIFE_BONUS * lives
        sounds["flag"].play()
        state, level_done_time = "level_done", 0.0


def lose_life():
    global lives, player, invulnerable
    lives -= 1
    sounds["hit"].play()
    if lives == 0:
        finish(victory=False)
        return
    # Reaparece al principio del nivel; monedas y enemigos eliminados no vuelven.
    player = new_player()
    invulnerable = INVULNERABLE_TIME


def finish(victory):
    global state, won, result_time
    state, won, result_time = "result", victory, 0.0


# --- Dibujo -----------------------------------------------------------------------


def animation_frame(count, fps, offset=0.0):
    """Índice del fotograma que toca ahora en una animación que se repite."""
    return int((time + offset) * fps) % count


def hero_quad():
    if not player["on_ground"]:
        return frames["hero"][5]  # en el aire
    if player["moving"]:
        return frames["hero"][1 + animation_frame(4, 10)]  # correr: fotogramas 1-4
    return frames["hero"][0]


def camera_x():
    """Izquierda de la vista: centrada en el personaje, sin salir del nivel."""
    center = player["box"].x + player["box"].width / 2
    return min(max(center - WIDTH / 2, 0), level.pixel_width - WIDTH)


def centered(text, y, color, with_font=None):
    px.graphics.set_font(with_font or font)
    px.graphics.set_color(*color)
    px.graphics.printf(text, 0, y, WIDTH, "center")


def draw_controls(y):
    """Qué hace cada tecla y cada botón: se ve en la portada y en la pausa."""
    px.graphics.set_font(small)
    for i, row in enumerate(CONTROLS):
        for text, x in zip(row, (100, 270, 460)):
            px.graphics.set_color(*((1, 0.85, 0.3) if i == 0 else (1, 1, 1)))
            px.graphics.print(text, x, y + i * 26)


def draw():
    draw_world()
    white, yellow = (1, 1, 1), (1, 0.85, 0.3)
    if state == "title":
        veil()
        centered("BRINCO", 40, yellow, big_font)
        draw_controls(135)
        centered("Pisa a los escarabajos, evita los pinchos y llega a la bandera", 280, white, small)
        centered("Espacio o A: empezar", 315, yellow)
        centered("Esc: salir", 345, white, small)
    elif state == "pause":
        veil()
        draw_hud()
        centered("PAUSA", 60, yellow, big_font)
        draw_controls(160)
        centered("Espacio o A: seguir", 315, yellow)
        centered("R o Y: empezar de nuevo   ·   Q o Back: volver al inicio", 350, white, small)
    elif state == "level_done":
        veil()
        draw_hud()
        centered(f"¡Nivel {level_number} superado!", 150, yellow, big_font)
    elif state == "result":
        veil()
        if won:
            centered("¡VICTORIA!", 70, (0.4, 1, 0.6), big_font)
        else:
            centered("DERROTA", 70, (1, 0.55, 0.55), big_font)
        centered(f"Puntos: {score}", 170, white)
        centered(f"Monedas: {coins_taken}", 205, white)
        centered(f"Vidas: {lives}   ·   Nivel {level_number} de {LEVELS}", 240, white)
        if result_time >= RESULT_DELAY:
            centered("Espacio, A o Esc: volver al inicio", 300, yellow)
    else:
        draw_hud()


def veil():
    """Oscurece el nivel para que se lea el texto de encima."""
    px.graphics.set_color(0.05, 0.05, 0.15, 0.75)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)


def draw_world():
    # Todo lo del nivel se dibuja desplazado por la cámara...
    px.graphics.push()
    px.graphics.translate(-round(camera_x()), 0)
    level.draw(tiles)
    px.graphics.draw(sheets["flag"], flag.x, flag.y, quad=frames["flag"][animation_frame(2, 3)])
    for i, coin in enumerate(coins):
        # Cada moneda empieza su giro en un momento distinto.
        quad = frames["coin"][animation_frame(4, 8, offset=i * 0.13)]
        px.graphics.draw(sheets["coin"], coin.x - 2, coin.y - 2, quad=quad)
    dx, dy = ENEMY_SPRITE
    for enemy in enemies:
        px.graphics.draw(sheets["enemy"], enemy["box"].x + dx, enemy["box"].y + dy,
                         quad=frames["enemy"][animation_frame(2, 4)], flip_x=enemy["dir"] < 0)
    # Parpadea mientras es invulnerable; mira a la izquierda volteado.
    if state != "result" and int(invulnerable * 10) % 2 == 0:
        dx, dy = PLAYER_SPRITE
        box = player["box"]
        px.graphics.draw(sheets["hero"], box.x + dx, box.y + dy, quad=hero_quad(),
                         flip_x=player["facing"] < 0)
    px.graphics.pop()
    # ...y el marcador, después del pop, queda fijo en la pantalla.


def draw_hud():
    """Marcador sobre una franja oscura, para que se lea en cualquier nivel."""
    px.graphics.set_color(0.05, 0.05, 0.15, 0.7)
    px.graphics.rectangle("fill", 0, 0, WIDTH, 38)
    px.graphics.set_color(1, 1, 1)
    for i in range(lives):
        px.graphics.draw(sheets["hero"], 12 + 22 * i, 3, quad=frames["hero"][0])
    px.graphics.draw(sheets["coin"], 170, 11, quad=frames["coin"][0])
    px.graphics.set_font(font)
    px.graphics.print(f"{coins_taken}", 192, 9)
    px.graphics.printf(f"Puntos: {score}", 0, 9, WIDTH, "center")
    px.graphics.printf(f"Nivel {level_number}/{LEVELS}", 0, 9, WIDTH - 14, "right")


if __name__ == "__main__":
    px.run("Brinco", WIDTH, HEIGHT)
