# Tutorial: Brinco paso a paso

En este tutorial construirás el juego de plataformas de PyPex 0.2: un
personaje que corre y salta por niveles más anchos que la pantalla, recoge
monedas y pisa escarabajos. Cada paso es un programa completo que puedes
ejecutar y añade **una idea nueva** de PyPex 0.2. Al terminar el paso 8
tendrás el juego de [`games/platformer/main.py`](../../games/platformer/main.py).

Conviene haber hecho antes el [tutorial de Invasores](README.md): aquí se dan
por sabidos `load`, `update(dt)`, `draw`, `keypressed`, las imágenes, el texto,
`Rect` y la variable `state` para las pantallas. Lo nuevo es:

| Paso | Idea nueva | De PyPex |
| --- | --- | --- |
| 1 | Niveles escritos como texto | `px.tilemap.load`, `find`, `get`, `set`, `draw` |
| 2 | Gravedad, salto y choques con el escenario | `level.move` |
| 3 | Cámara que sigue al personaje | `px.graphics.push`, `translate`, `pop` |
| 4 | Animaciones | `px.graphics.new_quad`, `draw(..., quad=, flip_x=)` |
| 5 | Monedas, puntos y sonido | `level.find`, `Rect.overlaps`, `px.audio` |
| 6 | Enemigos que patrullan, pisarlos y vidas | `level.cell_at`, `level.move` |
| 7 | Tres niveles y pantallas | — |
| 8 | Pulir el control y el daño | `keyreleased` |

Los programas de los pasos 1 a 6 están en
[`examples/tutorial_brinco/`](../../examples/tutorial_brinco/); los pasos 7 y 8
muestran las partes del juego final. La [referencia de la
API](../referencia-api.md) describe cada función con detalle.

## Antes de empezar

Con el entorno activado (`source .venv/bin/activate`, como en el primer
tutorial), crea una carpeta para tu juego y copia dentro las carpetas
`assets/`, `sounds/` y `levels/` de `examples/tutorial_brinco/`. Los pasos del
repositorio también se pueden ejecutar directamente:

```bash
python examples/tutorial_brinco/paso1_nivel.py
```

## Paso 1 · El nivel como texto

Un nivel de Brinco es un archivo de texto: **un carácter por casilla** de
32×32 píxeles y una línea por fila. Estas son las últimas filas de
`levels/1.txt`:

```text
.................................ooo........................
............oo.....o............BBBBB.......................
..P...o.o.........###..o.........o.o................e....F..
############..############...################..#############
############..############...################..#############
```

`#` es suelo, `B` piedra, `o` una moneda, `e` un escarabajo, `P` el inicio del
personaje y `F` la bandera. Qué significa cada carácter lo decide **tu
juego**: el mapa solo guarda letras.

`px.tilemap.load(ruta, tile_size=32)` lee el archivo (en `load()`, como las
imágenes) y devuelve un mapa. `level.draw(tiles)` lo dibuja: `tiles` dice qué
imagen lleva cada carácter, y los que no aparecen (como `.`) no se dibujan.
Solo se dibuja lo que cabe en la ventana, aunque el nivel mida 60 columnas.

```python
# Paso 1: cargar un nivel escrito como texto y dibujarlo.
import pypex as px

TILE = 32
SOLID = "#dB"  # caracteres que no se pueden atravesar


def load():
    global level, tiles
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
    px.graphics.set_background_color(0.45, 0.7, 0.95)


def draw():
    level.draw(tiles)


px.run("Paso 1: el nivel", 640, 480)
```

El bucle del principio enseña a **consultar y cambiar** el mapa:
`level.find("#")` da la lista de casillas `(col, row)` con ese carácter,
`level.get(col, row)` dice qué hay en una casilla y `level.set(col, row, "d")`
la cambia. Así, el suelo que tiene otro suelo encima se dibuja como tierra en
lugar de hierba.

Fíjate en que primero se decide qué casillas cambiar (`covered`) y **después**
se cambian. Si se cambiaran a la vez que se recorren, la fila de abajo vería
una `d` encima, no un `#`, y quedaría como hierba.

Programa completo: [`paso1_nivel.py`](../../examples/tutorial_brinco/paso1_nivel.py).

## Paso 2 · Correr, caer y saltar

El personaje es un `Rect` de 18×30 —su **caja de choque**— y una velocidad
vertical `vy` (positiva hacia abajo, como la `y` de la pantalla). Las cifras
son las del diseño del juego:

```python
PLAYER_SPEED = 160   # px/s, sin inercia
GRAVITY = 1500       # px/s²
JUMP_SPEED = 520     # px/s hacia arriba
MAX_FALL = 600       # px/s
```

`new_player()` lo coloca en la casilla `P`. `level.cell_rect(col, row)` da el
`Rect` de una casilla en píxeles, y con él se centra la caja y se apoya en el
fondo de la casilla:

```python
def new_player():
    """El personaje en la casilla P, apoyado en su fondo y centrado."""
    cell = level.cell_rect(*level.find("P")[0])
    return {"box": px.Rect(cell.x + 7, cell.bottom - 30, 18, 30), "vy": 0.0, "on_ground": False}
```

Todo el movimiento cabe en `update`:

```python
def update(dt):
    global player
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    # Se avanza con la velocidad media del fotograma (la de antes y la de
    # después de la gravedad): así el salto sube lo mismo a 60 que a 10 FPS.
    old_vy = player["vy"]
    player["vy"] = min(old_vy + GRAVITY * dt, MAX_FALL)
    dy = (old_vy + player["vy"]) / 2 * dt
    hit = level.move(player["box"], axis * PLAYER_SPEED * dt, dy, solid=SOLID)
    if hit.bottom or hit.top:
        player["vy"] = 0.0
    player["on_ground"] = hit.bottom
    if player["box"].top > level.pixel_height:
        player = new_player()  # cayó por un hueco: vuelve al principio
```

- La gravedad suma velocidad hacia abajo cada fotograma, hasta `MAX_FALL`.
- `level.move(caja, dx, dy, solid=SOLID)` mueve la caja **sin meterla en las
  casillas sólidas**: primero en horizontal y después en vertical, en pasos de
  medio mosaico, así que no atraviesa nada aunque el juego vaya lento. Cambia
  la caja y devuelve por qué lados chocó: `hit.bottom` (suelo), `hit.top`
  (techo), `hit.left` y `hit.right` (paredes).
- Al tocar suelo o techo, `vy` vuelve a 0. Solo se puede saltar si el último
  movimiento acabó en el suelo:

```python
def keypressed(key):
    if key == "escape":
        px.quit()
    elif key == "space" and player["on_ground"]:
        player["vy"] = -JUMP_SPEED
```

¿Por qué `(old_vy + player["vy"]) / 2`? Si se moviera con la velocidad del
final del fotograma, con fotogramas largos (un ordenador lento) el salto
subiría bastante menos. Con la velocidad media sube lo mismo a 60 que a 10
fotogramas por segundo.

Por ahora el personaje es un rectángulo naranja:

```python
def draw():
    level.draw(tiles)
    box = player["box"]
    px.graphics.set_color(1, 0.6, 0.2)
    px.graphics.rectangle("fill", box.x, box.y, box.width, box.height)
```

Programa completo: [`paso2_saltar.py`](../../examples/tutorial_brinco/paso2_saltar.py).

## Paso 3 · La cámara

El nivel mide 1920 píxeles y la ventana 640. Para recorrerlo se **desplaza
todo el dibujo**:

- `px.graphics.translate(dx, dy)` desplaza todo lo que se dibuje después.
- `px.graphics.push()` guarda el desplazamiento actual y `px.graphics.pop()`
  lo recupera.

Lo que se dibuja entre `push` y `pop` se mueve con la cámara; lo de después
(el marcador) queda fijo:

```python
def draw():
    # Todo lo del nivel se dibuja desplazado por la cámara...
    px.graphics.push()
    px.graphics.translate(-round(camera_x()), 0)
    level.draw(tiles)
    box = player["box"]
    px.graphics.set_color(1, 0.6, 0.2)
    px.graphics.rectangle("fill", box.x, box.y, box.width, box.height)
    px.graphics.pop()
    # ...y el marcador, después del pop, queda fijo en la pantalla.
    px.graphics.set_color(0.1, 0.1, 0.2)
    px.graphics.print("BRINCO", 14, 10)
```

`camera_x()` es la izquierda de la vista: centrada en el personaje, pero sin
mostrar nada antes del principio ni después del final del nivel:

```python
def camera_x():
    """Izquierda de la vista: centrada en el personaje, sin salir del nivel."""
    center = player["box"].x + player["box"].width / 2
    return min(max(center - WIDTH / 2, 0), level.pixel_width - WIDTH)
```

En `update`, además, el personaje no puede salir del nivel por los lados:

```python
    box = player["box"]
    # Bordes del nivel: no se sale por los lados.
    box.x = min(max(box.x, 0), level.pixel_width - box.width)
```

Cada fotograma empieza sin desplazamiento, así que no hay que deshacerlo.

Programa completo: [`paso3_camara.py`](../../examples/tutorial_brinco/paso3_camara.py).

## Paso 4 · Animaciones

`assets/hero.png` es una **hoja**: seis fotogramas de 24×32 puestos en fila
(quieto, cuatro de correr y uno en el aire). `px.graphics.new_quad(x, y,
ancho, alto)` recorta uno, y esta función los recorta todos:

```python
def strip(sprite, width, height):
    """Recortes de una hoja con los fotogramas en fila, de izquierda a derecha."""
    return [px.graphics.new_quad(i * width, 0, width, height) for i in range(sprite.width // width)]
```

En `load()` se carga la hoja y se prepara un reloj, `time`, que `update` hace
avanzar con `time += dt`:

```python
    hero = px.graphics.new_sprite("assets/hero.png")
    hero_frames = strip(hero, 24, 32)   # 0 quieto, 1-4 correr, 5 en el aire
```

Una animación que se repite es solo una cuenta: con `fps` fotogramas por
segundo y `count` fotogramas, el que toca es `int(time * fps) % count`.
`hero_quad()` elige según lo que hace el personaje:

```python
def animation_frame(count, fps, offset=0.0):
    """Índice del fotograma que toca ahora en una animación que se repite."""
    return int((time + offset) * fps) % count


def hero_quad():
    if not player["on_ground"]:
        return hero_frames[5]  # en el aire
    if player["moving"]:
        return hero_frames[1 + animation_frame(4, 10)]  # correr: fotogramas 1-4
    return hero_frames[0]
```

Para que mire hacia donde corre, `update` recuerda la dirección:

```python
    player["moving"] = axis != 0
    if axis:
        player["facing"] = axis
```

Y `draw` usa el recorte y, si mira a la izquierda, `flip_x=True`, que dibuja la
imagen **volteada en el mismo sitio**. No hacen falta imágenes extra:

```python
    # La imagen mide 24×32 y la caja 18×30: se dibuja 3 px a la izquierda y 2 arriba.
    px.graphics.draw(hero, box.x - 3, box.y - 2, quad=hero_quad(), flip_x=player["facing"] < 0)
```

Programa completo: [`paso4_animar.py`](../../examples/tutorial_brinco/paso4_animar.py).

## Paso 5 · Monedas, puntos y sonido

Las monedas salen del mapa: cada `o` se convierte en un `Rect` de 12×12 en el
centro de su casilla, y después se borra del mapa con `set` (ya no hace falta
allí: la lista manda). En `load()`:

```python
    coins = []
    for col, row in level.find("o"):
        cell = level.cell_rect(col, row)
        coins.append(px.Rect(cell.x + (TILE - COIN_BOX) / 2, cell.y + (TILE - COIN_BOX) / 2, COIN_BOX, COIN_BOX))
    # Lo que se mueve o desaparece ya está en las listas: se quita del mapa.
    for col, row in level.find("o"):
        level.set(col, row, ".")
    score, coins_taken = 0, 0
```

Recoger es comprobar choques, como en Invasores. La lista se **reconstruye**
en lugar de borrar elementos mientras se recorre:

```python
def take_coins():
    global coins, score, coins_taken
    box = player["box"]
    taken = [coin for coin in coins if coin.overlaps(box)]
    if taken:
        coins = [coin for coin in coins if coin not in taken]
        coins_taken += len(taken)
        score += COIN_POINTS * len(taken)
        sounds["coin"].play()
```

Los sonidos se cargan en `load()` con `px.audio.new_source` y suenan con
`play()`; si el ordenador no tiene audio, el juego sigue funcionando en
silencio:

```python
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav") for name in ("jump", "coin")}
```

En `draw`, cada moneda gira con su propio desfase, para que no giren todas a
la vez:

```python
    for i, coin in enumerate(coins):
        # Cada moneda empieza su giro en un momento distinto.
        quad = coin_frames[animation_frame(4, 8, offset=i * 0.13)]
        px.graphics.draw(coin_sheet, coin.x - 2, coin.y - 2, quad=quad)
```

Programa completo: [`paso5_monedas.py`](../../examples/tutorial_brinco/paso5_monedas.py).

## Paso 6 · Escarabajos y vidas

Los escarabajos salen de las `e` del mapa, como las monedas, y caminan hacia
el personaje (`"dir": -1`). Se dan la vuelta al chocar con una pared
(`level.move` devuelve un resultado verdadero) o al llegar al borde: miran la
casilla que tendrían **debajo del pie delantero** con `level.cell_at(x, y)`,
que dice en qué casilla está un píxel.

```python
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
```

Tocar a un escarabajo tiene dos resultados. Si el personaje **venía cayendo** y
en el fotograma anterior su parte de abajo estaba por encima del centro del
escarabajo, lo pisa: lo elimina y rebota. Si no, pierde una vida:

```python
def touch_enemies():
    global enemies, score
    box = player["box"]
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
    if hurt:
        lose_life()


def lose_life():
    global lives, player
    lives -= 1
    sounds["hit"].play()
    if lives == 0:
        px.quit()  # por ahora; en el paso 7 habrá pantalla de derrota
        return
    player = new_player()
```

Para saber dónde estaba antes, `update` guarda `previous_bottom` justo antes de
mover:

```python
    player["previous_bottom"] = player["box"].bottom  # para saber si pisa a un enemigo
```

Caer por un hueco también quita una vida (`lose_life()` en lugar de
`new_player()`).

Programa completo: [`paso6_enemigos.py`](../../examples/tutorial_brinco/paso6_enemigos.py).

## Paso 7 · Tres niveles y pantallas

Ahora el juego pasa a ser [`games/platformer/main.py`](../../games/platformer/main.py).
Las pantallas funcionan como en Invasores, con una variable `state`:

```python
state = "title"  # "title", "play", "pause", "level_done" o "result"
```

Todo lo que el paso 6 hacía en `load()` con el nivel pasa a `start_level(n)`,
que carga `levels/n.txt`, saca de él monedas, enemigos, pinchos y bandera, y
coloca al personaje. `new_game()` pone a cero la partida:

```python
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
```

En `main.py`, el `update` del paso 6 se reparte en `move_player(dt)`,
`move_enemies(dt)` y `check_touches()`, que reúne lo que hacían `take_coins` y
`touch_enemies` y la caída por un hueco. Al tocar la bandera se suman los
puntos del nivel y se pasa a `level_done`. Es el final de `check_touches()`:

```python
    if flag.overlaps(box):
        score += LEVEL_POINTS + LIFE_BONUS * lives
        sounds["flag"].play()
        state, level_done_time = "level_done", 0.0
```

`update` decide qué hacer en cada pantalla. En `level_done` espera 1,5 s y
carga el siguiente nivel, o termina con victoria tras el tercero:

```python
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


def finish(victory):
    global state, won, result_time
    state, won, result_time = "result", victory, 0.0
```

`keypressed` empieza desde el título, vuelve al título tras el resultado
(después de 1 s, para no saltárselo sin querer) y salta durante el juego.
`Escape` da siempre un paso atrás: cierra el juego en la portada, pero en plena
partida solo pone la pausa, y así una tecla mal pulsada no cuesta la partida.
En la pausa, `update` termina en su primera línea y todo se queda quieto:

```python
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
```

Para que el texto se lea sobre el nivel, `veil()` dibuja un rectángulo
**semitransparente**: el cuarto valor de `set_color` es la opacidad.

```python
def veil():
    """Oscurece el nivel para que se lea el texto de encima."""
    px.graphics.set_color(0.05, 0.05, 0.15, 0.75)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)


def centered(text, y, color, with_font=None):
    px.graphics.set_font(with_font or font)
    px.graphics.set_color(*color)
    px.graphics.printf(text, 0, y, WIDTH, "center")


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
```

`draw_world()` es el `draw` del paso 6 dentro de `push` y `pop`, con la
bandera. `centered` usa `px.graphics.printf(texto, x, y, ancho, "center")`, que
centra el texto en ese ancho; `small` (18) es para los datos secundarios y
`big_font` (64), para los títulos.

`draw_hud()` pone el marcador sobre una franja oscura, para que se lea en
cualquier nivel. Las vidas son dibujos del personaje: se cuentan de un vistazo.

```python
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
```

Los controles se ven en la portada y en la pausa, con una fila por acción:

```python
CONTROLS = [  # acción, teclado y mando
    ("", "Teclado", "Mando"),
    ("Correr", "Flechas o A / D", "Palanca o cruceta"),
    ("Saltar", "Espacio, arriba o W", "A"),
    ("Pausa", "Esc", "Start"),
    ("Pantalla completa", "F11", ""),
]
```

```python
def draw_controls(y):
    """Qué hace cada tecla y cada botón: se ve en la portada y en la pausa."""
    px.graphics.set_font(small)
    for i, row in enumerate(CONTROLS):
        for text, x in zip(row, (100, 270, 460)):
            px.graphics.set_color(*((1, 0.85, 0.3) if i == 0 else (1, 1, 1)))
            px.graphics.print(text, x, y + i * 26)
```

## Paso 8 · Pulir el control y el daño

Lo que falta no es de PyPex, sino de **sensación de juego**. Todo está en
`main.py`.

**Saltar un poco tarde y un poco pronto.** Dos márgenes de 0,1 s hacen el
control más justo: se puede saltar justo después de dejar un borde, y una
pulsación justo antes de aterrizar se recuerda. El personaje cuenta el tiempo
desde que pisó suelo y desde que se pulsó saltar:

```python
COYOTE_TIME = 0.1    # s para saltar después de dejar el suelo
JUMP_BUFFER = 0.1    # s que se recuerda una pulsación antes de aterrizar
STOMP_BOUNCE = 300   # px/s hacia arriba al pisar un enemigo
ENEMY_SPEED = 60     # px/s
JUMP_KEYS = ("space", "up", "w")
```

`keypressed` ya no salta: solo apunta la pulsación
(`player["since_jump_press"] = 0.0`). El salto ocurre en `move_player`:

```python
    # Saltar si hay una pulsación reciente y se pisa suelo (o se pisaba hace poco).
    player["since_ground"] += dt
    player["since_jump_press"] += dt
    if player["since_jump_press"] <= JUMP_BUFFER and player["since_ground"] <= COYOTE_TIME:
        player["vy"] = -JUMP_SPEED
        player["since_jump_press"] = player["since_ground"] = 99.0
        sounds["jump"].play()
```

**Salto de altura variable.** Si se suelta la tecla mientras sube, la
velocidad se reduce a la mitad: un toque da un salto corto. `keyreleased(key)`
es como `keypressed`, pero al soltar:

```python
def keyreleased(key):
    # Salto de altura variable: soltar pronto corta la subida.
    if state == "play" and key in JUMP_KEYS and player["vy"] < 0 and not px.keyboard.is_down(*JUMP_KEYS):
        player["vy"] *= JUMP_CUT
```

**Pinchos.** Solo hacen daño en su parte baja, donde están las puntas
(en `start_level`), y en `check_touches` cuentan como un golpe más:

```python
    spikes = [px.Rect(cell.x, cell.bottom - 12, TILE, 12)
              for cell in (level.cell_rect(c, r) for c, r in level.find("^"))]
```

```python
    if any(spike.overlaps(box) for spike in spikes):
        hurt = True
    if hurt and invulnerable == 0:
        lose_life()
```

**Invulnerabilidad.** Tras perder una vida, el personaje reaparece y no recibe
daño durante 1 s (`invulnerable` baja con `dt` en `move_player`). Mientras,
parpadea: se dibuja solo en las décimas de segundo pares:

```python
    # Parpadea mientras es invulnerable; mira a la izquierda volteado.
    if state != "result" and int(invulnerable * 10) % 2 == 0:
        dx, dy = PLAYER_SPRITE
        box = player["box"]
        px.graphics.draw(sheets["hero"], box.x + dx, box.y + dy, quad=hero_quad(),
                         flip_x=player["facing"] < 0)
```

Con esto tienes el juego completo. Compara tu programa con
[`main.py`](../../games/platformer/main.py) si algo no funciona igual.

## ¿Y ahora qué?

- Dibuja tu propio nivel: copia `levels/1.txt`, cambia caracteres y ejecútalo.
  Si escribes huecos de más de 3 casillas o escalones de más de 2, no se
  podrán saltar.
- Añade un carácter nuevo, por ejemplo `s` para un muelle que lance hacia
  arriba: búscalo con `level.find("s")` en `start_level` y compruébalo en
  `check_touches`.
- Si conviertes una casilla sólida en otro carácter (como `#` en `d`),
  añádelo a `SOLID`: si no, se podrá atravesar.
- Juega con mando. El juego terminado ya lo hace desde 0.7:
  `gamepadpressed(gamepad, button)` llama a `keypressed("space")` cuando
  `button` es `"a"`, y la palanca se lee con `px.gamepad.get_axis("leftx")`.
  Míralo al final de `games/platformer/main.py` y en la
  [referencia de `px.gamepad`](../referencia-api.md#pxgamepad).
- Consulta la [referencia de la API](../referencia-api.md) y el
  [diseño de Brinco](../diseno-plataformas.md).
- Sigue con el [tutorial de Fortín](fortin.md): ratón, búsqueda de caminos,
  partículas y botones (PyPex 0.3).
