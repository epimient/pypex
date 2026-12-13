# Tutorial: Fortín paso a paso

En este tutorial construirás el juego de defensa de torres de PyPex 0.3:
enemigos que buscan el camino más corto hasta un castillo y torres que el
jugador coloca con el ratón para detenerlos. Cada paso es un programa completo
que puedes ejecutar y añade **una idea nueva** de PyPex 0.3. Al terminar el
paso 7 tendrás el juego completo en un solo archivo,
[`paso7_juego.py`](../../examples/tutorial_fortin/paso7_juego.py). El de
[`games/defense/`](../../games/defense/) es el mismo juego organizado en
escenas (desde 0.5); la [guía de escenas](escenas.md) explica el cambio.

Conviene haber hecho antes el [tutorial de Invasores](README.md) y el de
[Brinco](brinco.md): aquí se dan por sabidos `load`, `update(dt)`, `draw`,
`keypressed`, las imágenes, el texto, los mapas de mosaicos, las animaciones
con `new_quad` y el sonido. Lo nuevo es:

| Paso | Idea nueva | De PyPex |
| --- | --- | --- |
| 1 | El camino más corto en un mapa | `level.find_path`, `px.graphics.line` |
| 2 | Colocar y vender torres con el ratón | `mousepressed`, `px.mouse.get_position`, `level.cell_at`, `px.graphics.circle` |
| 3 | Enemigos que siguen el camino y lo recalculan | `level.find_path` |
| 4 | Torres que disparan | — |
| 5 | Partículas y sonido | `px.graphics.new_particle_system`, `emit`, `printf` |
| 6 | Panel, botones y oleadas | `px.Rect.contains`, `mousereleased`, `px.graphics.printf` |
| 7 | Pantallas, segundo mapa y velocidad ×2 | — |

Los programas de los pasos 1 a 6 están en
[`examples/tutorial_fortin/`](../../examples/tutorial_fortin/); el paso 7
muestra las partes del juego final. La [referencia de la
API](../referencia-api.md) describe cada función con detalle.

## Antes de empezar

Con el entorno activado (`source .venv/bin/activate`, como en el primer
tutorial), crea una carpeta para tu juego y copia dentro las carpetas
`assets/`, `sounds/` y `maps/` de `examples/tutorial_fortin/`. Los pasos del
repositorio también se pueden ejecutar directamente:

```bash
python examples/tutorial_fortin/paso1_mapa.py
```

## Paso 1 · El mapa y el camino más corto

El mapa es un archivo de texto, como los niveles de Brinco: un carácter por
casilla de 32×32 píxeles. Mide 20×13 casillas, así que cabe entero en la
ventana y no hace falta cámara. Este es `maps/1.txt`:

```text
####################
#..................#
#..####......###...#
#.....#......#.....#
#.....#..~~..#.....#
S.....#..~~........C
#.....#..~~..#.....#
#.....#......#.....#
#..####......###...#
#..................#
#.......####.......#
#..................#
####################
```

`.` es hierba, `#` roca, `~` agua, `S` la salida de los enemigos y `C` el
castillo. Más adelante, el juego pondrá una `T` en cada casilla con torre.

Los enemigos irán de la salida al castillo por el **camino más corto**.
Buscarlo a mano sería difícil; `level.find_path(inicio, meta, solid=...)` lo
hace por ti. Devuelve la lista de casillas `(col, row)` que hay que recorrer,
de la salida a la meta y ambas incluidas, moviéndose en horizontal y vertical,
sin pisar ningún carácter de `solid`. Si no hay camino, devuelve `None`.

```python
# Paso 1: el mapa como texto y el camino más corto hasta el castillo.
import pypex as px

WIDTH, HEIGHT = 640, 480
TILE = 32
BLOCKED = "#~T"               # no se pasa: roca, agua y torres


def load():
    global level, castle, tiles, routes
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    tiles = {
        ".": px.graphics.new_sprite("assets/grass.png"),
        "#": px.graphics.new_sprite("assets/rock.png"),
        "~": px.graphics.new_sprite("assets/water1.png"),
        "S": px.graphics.new_sprite("assets/exit.png"),
        "C": px.graphics.new_sprite("assets/castle.png"),
    }
    routes = find_routes()


def find_routes():
    """Camino de cada salida hasta el castillo, o None si alguna está cerrada."""
    found = [level.find_path(exit_, castle, solid=BLOCKED) for exit_ in level.find("S")]
    return None if None in found else found


def cell_center(col, row):
    cell = level.cell_rect(col, row)
    return cell.x + TILE / 2, cell.y + TILE / 2


def draw():
    level.draw(tiles)
    # El camino que seguirán los enemigos, de centro en centro de casilla.
    px.graphics.set_color(1, 0.9, 0.4, 0.5)
    for route in routes:
        for a, b in zip(route, route[1:]):
            px.graphics.line(*cell_center(*a), *cell_center(*b))


px.run("Paso 1: el mapa", WIDTH, HEIGHT)
```

`find_routes` busca un camino para **cada** salida (el mapa 2 tendrá dos) y
devuelve `None` si alguna se ha quedado sin camino: lo usaremos en el paso 2
para no dejar que una torre cierre el paso.

Para dibujar el camino se une el centro de cada casilla con el de la
siguiente. `zip(route, route[1:])` da las parejas seguidas: (primera,
segunda), (segunda, tercera)… `px.graphics.line(x1, y1, x2, y2)` dibuja una
línea, y el cuarto número de `set_color` la hace semitransparente.

Si hay varios caminos igual de cortos, `find_path` elige siempre el mismo:
el juego es predecible y se puede probar.

Programa completo: [`paso1_mapa.py`](../../examples/tutorial_fortin/paso1_mapa.py).

## Paso 2 · Torres con el ratón

PyPex llama a `mousepressed(x, y, button)` cada vez que se pulsa un botón del
ratón, igual que llama a `keypressed` con las teclas. `x` e `y` son la
posición del puntero y `button` es `1` (izquierdo), `2` (derecho) o `3`
(central). `level.cell_at(x, y)` convierte esa posición en una casilla:

```python
def mousepressed(x, y, button):
    if y >= PANEL_Y:
        return
    if button == 1:
        place_tower(*level.cell_at(x, y))
    elif button == 2:
        sell_tower(*level.cell_at(x, y))
```

Antes de construir hay que decidir si se puede. `why_not` devuelve el
**motivo** por el que no, o `None` si se puede, para poder explicárselo al
jugador:

```python
def why_not(col, row):
    """Motivo por el que no se puede construir en la casilla, o None si se puede."""
    if not level.inside(col, row):
        return "Fuera del mapa."
    if level.get(col, row) == "T":
        return "Casilla ocupada."
    if level.get(col, row) != ".":
        return "Solo se construye sobre la hierba."
    if gold < TOWERS[chosen]["cost"]:
        return "No hay oro suficiente."
    # Se prueba a poner la torre: si cierra el camino, se quita.
    level.set(col, row, "T")
    closed = find_routes() is None
    level.set(col, row, ".")
    return "Bloquearía el camino." if closed else None
```

La última comprobación es la idea clave del juego: **una torre no puede
cerrar el camino**. Para saberlo se pone la torre con `level.set`, se buscan
los caminos y se quita. Si alguna salida se ha quedado sin camino, no se
construye.

Colocar resta el oro y vender devuelve la mitad. En los dos casos el mapa
cambia y hay que buscar los caminos de nuevo:

```python
def place_tower(col, row):
    global gold, routes
    reason = why_not(col, row)
    if reason:
        say(reason)
        return
    level.set(col, row, "T")
    towers[(col, row)] = {"kind": chosen, "reload": 0.0, "flip": False}
    gold -= TOWERS[chosen]["cost"]
    routes = find_routes()
    say(f"{TOWERS[chosen]['name']} colocada.")


def sell_tower(col, row):
    global gold, routes
    tower = towers.pop((col, row), None)
    if tower is None:
        return
    level.set(col, row, ".")
    refund = TOWERS[tower["kind"]]["cost"] // 2
    gold += refund
    routes = find_routes()
    say(f"{TOWERS[tower['kind']]['name']} vendida por {refund}.")
```

**La vista previa.** `px.mouse.get_position()` dice dónde está el puntero en
cualquier momento, no solo al hacer clic. Con ella, `draw_preview` dibuja
bajo el puntero la torre y su alcance con `px.graphics.circle`: en verde si se
puede construir y en rojo si no, con el motivo en el mensaje:

```python
def draw_preview():
    """Torre y su alcance bajo el puntero, en verde o en rojo con el motivo."""
    x, y = px.mouse.get_position()
    if y >= PANEL_Y:
        return
    col, row = level.cell_at(x, y)
    reason = why_not(col, row)
    cx, cy = cell_center(col, row)
    color = (0.3, 1, 0.4) if reason is None else (1, 0.3, 0.3)
    if reason is None:
        px.graphics.draw(images[chosen], cx - 16, cy - 16)
    px.graphics.set_color(*color, 0.15)
    px.graphics.circle("fill", cx, cy, TOWERS[chosen]["range"])
    px.graphics.rectangle("fill", cx - 16, cy - 16, 32, 32)
    px.graphics.set_color(*color, 0.7)
    px.graphics.circle("line", cx, cy, TOWERS[chosen]["range"])
    px.graphics.rectangle("line", cx - 16, cy - 16, 32, 32)
    if reason is not None and reason != "Fuera del mapa.":
        say(reason)
```

Prueba a encerrar el castillo: la vista previa se pone roja en la última
casilla libre y dice «Bloquearía el camino.».

**Para completar el paso.** Para que el programa funcione hacen falta, además,
las constantes nuevas, `say` (guarda el mensaje que se muestra), `load` con
las imágenes de las torres y `draw`, que dibuja las torres, la vista previa y
el mensaje:

```python
PANEL_Y = 13 * TILE           # el mapa ocupa 20×13 casillas; debajo, el panel
START_GOLD = 60
TOWERS = {
    "ballesta": {"name": "Ballesta", "cost": 20, "range": 96, "reload": 0.6, "damage": 2, "speed": 400},
    "bombarda": {"name": "Bombarda", "cost": 40, "range": 128, "reload": 1.6, "damage": 3, "speed": 200,
                 "blast": 40},
}
```

```python
def load():
    global images, tiles, level, castle, towers, routes, gold, chosen, message
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in (
        "grass", "rock", "water1", "exit", "castle", "ballesta", "bombarda")}
    tiles = {".": images["grass"], "#": images["rock"], "~": images["water1"],
             "S": images["exit"], "C": images["castle"], "T": images["grass"]}
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    routes = find_routes()
    gold, chosen, message = START_GOLD, "ballesta", "Haz clic en la hierba."
```

```python
def say(text):
    global message
    message = text
```

```python
def draw():
    level.draw(tiles)
    for (col, row), tower in towers.items():
        cell = level.cell_rect(col, row)
        px.graphics.draw(images[tower["kind"]], cell.x, cell.y, flip_x=tower["flip"])
    px.graphics.set_color(1, 0.9, 0.4, 0.5)
    for route in routes:
        for a, b in zip(route, route[1:]):
            px.graphics.line(*cell_center(*a), *cell_center(*b))
    draw_preview()
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Oro: {gold}    {message}", 8, PANEL_Y + 20)
```

Programa completo: [`paso2_torres.py`](../../examples/tutorial_fortin/paso2_torres.py).

## Paso 3 · Enemigos que siguen el camino

Cada enemigo es un diccionario con su tipo, su vida, su posición en píxeles y
su **camino**. `path[0]` es la casilla hacia la que va y la última es el
castillo:

```python
ENEMIES = {
    "caracol": {"hp": 6, "speed": 40, "gold": 5, "harm": 1, "points": 10, "color": (0.9, 0.5, 0.15)},
    "liebre": {"hp": 3, "speed": 85, "gold": 4, "harm": 1, "points": 10, "color": (0.6, 0.6, 0.65)},
    "jabali": {"hp": 20, "speed": 30, "gold": 15, "harm": 3, "points": 30, "color": (0.4, 0.25, 0.15)},
}


def spawn_enemy(kind):
    """Saca un enemigo por la salida."""
    exit_ = level.find("S")[0]
    hp = ENEMIES[kind]["hp"]
    x, y = cell_center(*exit_)
    enemies.append({
        "kind": kind, "hp": hp, "max_hp": hp, "x": x, "y": y, "flip": False,
        # path[0] es la casilla hacia la que va; la última, el castillo.
        "path": level.find_path(exit_, castle, solid=BLOCKED)[1:],
    })
```

Para moverse, el enemigo avanza hacia el centro de `path[0]`. Al llegar, la
quita de la lista y sigue hacia la siguiente. `move_towards` acerca cualquier
cosa a un punto y dice si ha llegado (también la usarán los disparos):

```python
def move_towards(thing, tx, ty, step):
    """Acerca ``thing`` a ``(tx, ty)``; devuelve True si ha llegado."""
    dx, dy = tx - thing["x"], ty - thing["y"]
    distance = math.hypot(dx, dy)
    if distance <= step:
        thing["x"], thing["y"] = tx, ty
        return True
    thing["x"] += dx / distance * step
    thing["y"] += dy / distance * step
    return False


def update_enemies(dt):
    global lives
    for enemy in enemies[:]:
        step = ENEMIES[enemy["kind"]]["speed"] * dt
        while step > 0:
            tx, ty = cell_center(*enemy["path"][0])
            if tx != enemy["x"]:
                enemy["flip"] = tx < enemy["x"]   # mira hacia donde va
            before = math.hypot(tx - enemy["x"], ty - enemy["y"])
            if not move_towards(enemy, tx, ty, step):
                break
            step -= before                # lo que sobra se usa en la casilla siguiente
            if enemy["path"][0] == castle:
                enemies.remove(enemy)
                lives = max(0, lives - ENEMIES[enemy["kind"]]["harm"])
                break
            enemy["path"].pop(0)
```

Fíjate en `step -= before`: si en un fotograma un enemigo llega al centro de
una casilla y le sobra recorrido, lo usa para avanzar hacia la siguiente. Así
su velocidad no depende de los fotogramas por segundo. `flip` hace que mire
hacia donde va; al dibujarlo se usa con `flip_x`, como en Brinco:

```python
def draw_enemies():
    frame = frames[int(clock * 6) % 2]
    for enemy in enemies:
        px.graphics.draw(images[enemy["kind"]], enemy["x"] - 12, enemy["y"] - 12,
                         quad=frame, flip_x=enemy["flip"])
        if enemy["hp"] < enemy["max_hp"]:   # barra de vida solo si ha recibido daño
            left, top = enemy["x"] - 12, enemy["y"] - 17
            px.graphics.set_color(0.2, 0.05, 0.05)
            px.graphics.rectangle("fill", left, top, 24, 3)
            px.graphics.set_color(0.35, 0.9, 0.35)
            px.graphics.rectangle("fill", left, top, 24 * enemy["hp"] / enemy["max_hp"], 3)
```

**Recalcular el camino.** Cuando se pone o se quita una torre, cada enemigo
vuelve a buscar su camino. Lo busca **desde la casilla hacia la que ya iba**,
no desde donde está: así nunca da media vuelta en mitad de una casilla.

```python
def map_changed():
    """Tras poner o quitar una torre, todos vuelven a buscar el camino.

    Cada enemigo lo busca desde la casilla hacia la que va, así que nunca da
    media vuelta en mitad de una casilla.
    """
    global routes
    routes = find_routes()
    for enemy in enemies:
        enemy["path"] = level.find_path(enemy["path"][0], castle, solid=BLOCKED)
```

`why_not` crece para tener en cuenta a los enemigos: no se puede construir
donde hay uno, ni encerrar a un enemigo aunque las salidas sigan abiertas.
Como `draw_preview` la llama en cada fotograma, tiene un atajo: si la casilla
no está en el camino de nadie, ponerle una torre no puede cerrar nada.

```python
def enemy_cells():
    """Casillas en las que hay un enemigo o hacia las que se dirige."""
    cells = set()
    for enemy in enemies:
        cells.add(level.cell_at(enemy["x"], enemy["y"]))
        cells.add(enemy["path"][0])
    return cells


def why_not(col, row):
    """Motivo por el que no se puede construir en la casilla, o None si se puede."""
    if not level.inside(col, row):
        return "Fuera del mapa."
    if level.get(col, row) == "T" or (col, row) in enemy_cells():
        return "Casilla ocupada."
    if level.get(col, row) != ".":
        return "Solo se construye sobre la hierba."
    if gold < TOWERS[chosen]["cost"]:
        return "No hay oro suficiente."
    # Si la casilla no está en el camino de nadie, todos los caminos siguen
    # libres: no hace falta buscar.
    starts = level.find("S") + [enemy["path"][0] for enemy in enemies]
    used = {cell for route in routes for cell in route}
    used.update(cell for enemy in enemies for cell in enemy["path"])
    if (col, row) not in used:
        return None
    # Si no, se prueba a poner la torre: si deja sin camino a una salida o a
    # un enemigo, se quita. Cada casilla de salida se busca una sola vez.
    level.set(col, row, "T")
    closed = any(level.find_path(start, castle, solid=BLOCKED) is None for start in set(starts))
    level.set(col, row, ".")
    return "Bloquearía el camino." if closed else None
```

Los enemigos salen de uno en uno, cada `SPAWN_EVERY` segundos, desde la lista
`to_spawn`:

```python
def update(dt):
    global clock, spawn_timer
    clock += dt
    spawn_timer -= dt
    if to_spawn and spawn_timer <= 0:
        spawn_enemy(to_spawn.pop(0))
        spawn_timer += SPAWN_EVERY
    update_enemies(dt)
```

**Para completar el paso.** Además: `import math` (para `math.hypot`, la
distancia entre dos puntos), las constantes nuevas, un grupo fijo de enemigos
de prueba (`GROUP`; las oleadas llegan en el paso 6), `load` con los
fotogramas de los enemigos y las listas nuevas, `place_tower` y `sell_tower`,
que ahora llaman a `map_changed`, y el dibujo, que pasa a `draw_map` y anima
el agua con `clock`:

```python
import math
```

```python
CASTLE_LIVES = 10
SPAWN_EVERY = 1.2             # s entre enemigo y enemigo
# Un grupo de enemigos de prueba; las oleadas de verdad llegan en el paso 6.
GROUP = ["caracol"] * 6 + ["liebre"] * 4 + ["jabali"] * 2
```

```python
def load():
    global images, tiles, frames, level, castle, towers, enemies, shots, routes
    global gold, lives, chosen, message, to_spawn, spawn_timer, clock
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in (
        "grass", "rock", "water1", "water2", "exit", "castle", "ballesta", "bombarda",
        "caracol", "liebre", "jabali", "bolt", "ball")}
    # Qué imagen lleva cada carácter del mapa; las torres van encima de la hierba.
    tiles = {".": images["grass"], "#": images["rock"], "S": images["exit"],
             "C": images["castle"], "T": images["grass"]}
    frames = [px.graphics.new_quad(0, 0, 24, 24), px.graphics.new_quad(24, 0, 24, 24)]
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    enemies = []    # diccionarios; ver spawn_enemy
    shots = []      # virotes y balas en vuelo
    routes = find_routes()
    gold, lives = START_GOLD, CASTLE_LIVES
    chosen, message = "ballesta", "Haz clic en la hierba."
    to_spawn, spawn_timer, clock = list(GROUP), 0.0, 0.0
```

```python
def place_tower(col, row):
    global gold
    reason = why_not(col, row)
    if reason:
        say(reason)
        return
    level.set(col, row, "T")
    towers[(col, row)] = {"kind": chosen, "reload": 0.0, "flip": False}
    gold -= TOWERS[chosen]["cost"]
    map_changed()
    say(f"{TOWERS[chosen]['name']} colocada.")
```

```python
def sell_tower(col, row):
    global gold
    tower = towers.pop((col, row), None)
    if tower is None:
        return
    level.set(col, row, ".")
    refund = TOWERS[tower["kind"]]["cost"] // 2
    gold += refund
    map_changed()
    say(f"{TOWERS[tower['kind']]['name']} vendida por {refund}.")
```

```python
def draw():
    draw_map()
    draw_preview()
    draw_enemies()
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Oro: {gold}    Castillo: {lives}    {message}", 8, PANEL_Y + 20)
```

```python
def draw_map():
    tiles["~"] = images["water1" if int(clock * 2) % 2 == 0 else "water2"]
    level.draw(tiles)
    for (col, row), tower in towers.items():
        cell = level.cell_rect(col, row)
        px.graphics.draw(images[tower["kind"]], cell.x, cell.y, flip_x=tower["flip"])
    px.graphics.set_color(1, 0.9, 0.4, 0.5)
    for route in routes:
        for a, b in zip(route, route[1:]):
            px.graphics.line(*cell_center(*a), *cell_center(*b))
```

Programa completo: [`paso3_enemigos.py`](../../examples/tutorial_fortin/paso3_enemigos.py).

## Paso 4 · Las torres disparan

Cada torre tiene un tiempo de recarga. Cuando llega a cero, busca un enemigo
a su alcance y dispara. La **Ballesta** lanza un virote que persigue a su
enemigo; la **Bombarda**, una bala que va al punto donde estaba el enemigo:

```python
def update_towers(dt):
    for (col, row), tower in towers.items():
        tower["reload"] -= dt
        if tower["reload"] > 0:
            continue
        kind = TOWERS[tower["kind"]]
        x, y = cell_center(col, row)
        target = pick_target(x, y, kind["range"])
        if target is None:
            tower["reload"] = 0.0     # lista para disparar en cuanto llegue alguien
            continue
        tower["reload"] = kind["reload"]
        tower["flip"] = target["x"] < x
        if tower["kind"] == "ballesta":
            # El virote persigue a su enemigo.
            shots.append({"kind": "bolt", "x": x, "y": y, "target": target})
        else:
            # La bala va al punto donde estaba el enemigo al disparar.
            shots.append({"kind": "ball", "x": x, "y": y, "tx": target["x"], "ty": target["y"]})
```

Si hay varios enemigos al alcance, la torre elige el **más avanzado**: al que
le queda menos camino. `min(..., key=distance_left)` busca el de menor
distancia, y `default=None` lo que devuelve si la lista está vacía:

```python
def pick_target(x, y, reach):
    """El enemigo al alcance más avanzado: al que le queda menos camino."""
    in_range = [e for e in enemies if math.hypot(e["x"] - x, e["y"] - y) <= reach]
    return min(in_range, key=distance_left, default=None)


def distance_left(enemy):
    tx, ty = cell_center(*enemy["path"][0])
    return math.hypot(tx - enemy["x"], ty - enemy["y"]) + (len(enemy["path"]) - 1) * TILE
```

Los disparos usan `move_towards`. Si el enemigo de un virote ya no está, el
virote desaparece. La bala, al llegar, explota y daña a todos los que estén
cerca:

```python
def update_shots(dt):
    for shot in shots[:]:
        target = shot.get("target")
        if shot["kind"] == "bolt":
            if target not in enemies:      # su enemigo ya no está: desaparece
                shots.remove(shot)
                continue
            tx, ty, speed = target["x"], target["y"], TOWERS["ballesta"]["speed"]
        else:
            tx, ty, speed = shot["tx"], shot["ty"], TOWERS["bombarda"]["speed"]
        if move_towards(shot, tx, ty, speed * dt):
            shots.remove(shot)
            if shot["kind"] == "bolt":
                hurt(target, TOWERS["ballesta"]["damage"])
            else:
                explode(tx, ty)


def explode(x, y):
    blast = TOWERS["bombarda"]["blast"]
    for enemy in [e for e in enemies if math.hypot(e["x"] - x, e["y"] - y) <= blast]:
        hurt(enemy, TOWERS["bombarda"]["damage"])


def hurt(enemy, damage):
    global gold
    if enemy not in enemies:
        return
    enemy["hp"] -= damage
    if enemy["hp"] > 0:
        return
    enemies.remove(enemy)
    gold += ENEMIES[enemy["kind"]]["gold"]
```

Con `1` y `2` se elige el tipo de torre:

```python
def keypressed(key):
    if key in ("1", "2"):
        choose(("ballesta", "bombarda")[int(key) - 1])


def choose(kind):
    global chosen
    chosen = kind
```

**Para completar el paso.** Además, `update` mueve también las torres y los
disparos, y `draw` dibuja los disparos:

```python
def update(dt):
    global clock, spawn_timer
    clock += dt
    spawn_timer -= dt
    if to_spawn and spawn_timer <= 0:
        spawn_enemy(to_spawn.pop(0))
        spawn_timer += SPAWN_EVERY
    update_enemies(dt)
    update_towers(dt)
    update_shots(dt)
```

```python
def draw():
    draw_map()
    draw_preview()
    draw_enemies()
    for shot in shots:
        image = images["bolt" if shot["kind"] == "bolt" else "ball"]
        px.graphics.draw(image, shot["x"] - 4, shot["y"] - 4)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Oro: {gold}    Castillo: {lives}    {message}", 8, PANEL_Y + 20)
```

Programa completo: [`paso4_disparos.py`](../../examples/tutorial_fortin/paso4_disparos.py).

## Paso 5 · Partículas y sonido

Un **sistema de partículas** es un efecto (una explosión, una nube de polvo)
que se crea una vez en `load()` con su aspecto: colores, velocidad, vida y
tamaño. Cada ajuste admite un número o un par `(mínimo, máximo)`, y cada
partícula toma un valor al azar dentro:

```python
    effects = {
        "boom": px.graphics.new_particle_system(
            colors=[(1, 0.55, 0.1), (1, 0.85, 0.25), (0.95, 0.3, 0.05)],
            speed=(60, 200), life=(0.4, 0.7), size=(2, 5)),
        "sparks": px.graphics.new_particle_system(
            colors=[(1, 1, 1), (1, 0.3, 0.3)], speed=(80, 160), life=0.3, size=2),
        "build": px.graphics.new_particle_system(
            colors=[(0.55, 0.4, 0.25), (0.45, 0.3, 0.18)], speed=(30, 80),
            direction=(200, 340), gravity=400, life=0.3, size=(2, 3)),
    }
    for kind, enemy in ENEMIES.items():  # polvo del color de cada enemigo
        effects[kind] = px.graphics.new_particle_system(
            colors=[enemy["color"]], speed=(15, 45), life=(0.3, 0.5), size=(2, 4))
```

`direction` va en grados (0 derecha, 90 abajo, 180 izquierda, 270 arriba) y
`gravity` hace que caigan. Después, `emit(cuántas, x, y)` lanza partículas
desde un punto:

```python
def explode(x, y):
    effects["boom"].emit(30, x, y)
    sounds["boom"].play()
    blast = TOWERS["bombarda"]["blast"]
    for enemy in [e for e in enemies if math.hypot(e["x"] - x, e["y"] - y) <= blast]:
        hurt(enemy, TOWERS["bombarda"]["damage"])


def hurt(enemy, damage):
    global gold
    if enemy not in enemies:
        return
    enemy["hp"] -= damage
    if enemy["hp"] > 0:
        return
    enemies.remove(enemy)
    info = ENEMIES[enemy["kind"]]
    gold += info["gold"]
    effects[enemy["kind"]].emit(12, enemy["x"], enemy["y"])
    floating.append({"text": f"+{info['gold']}", "x": enemy["x"], "y": enemy["y"] - 10, "t": 0.0})
```

Los sistemas se mueven con `update(dt)` y se dibujan con
`px.graphics.draw(sistema)`, como una imagen. Cada partícula se desvanece al
final de su vida y desaparece sola:

```python
    for effect in effects.values():
        effect.update(dt)
    for text in floating[:]:
        text["t"] += dt
        text["y"] -= 30 * dt
        if text["t"] >= 0.8:
            floating.remove(text)
```

```python
    for effect in effects.values():
        px.graphics.draw(effect)
```

Los textos «+5» que suben son diccionarios en la lista `floating`. Se dibujan
con `px.graphics.printf(texto, x, y, ancho, "center")`, que centra el texto en
un ancho, y se desvanecen con el cuarto número de `set_color`:

```python
    for text in floating:
        px.graphics.set_color(1, 0.85, 0.35, 1 - text["t"] / 0.8)
        px.graphics.printf(text["text"], text["x"] - 20, text["y"], 40, "center")
```

Los sonidos se cargan con `px.audio.new_source` y suenan con `play()`, como
en Brinco. Al colocar una torre suenan y saltan unas partículas de tierra:

```python
def place_tower(col, row):
    global gold
    reason = why_not(col, row)
    if reason:
        say(reason)
        sounds["deny"].play()
        return
    level.set(col, row, "T")
    towers[(col, row)] = {"kind": chosen, "reload": 0.0, "flip": False}
    gold -= TOWERS[chosen]["cost"]
    map_changed()
    x, y = cell_center(col, row)
    effects["build"].emit(10, x, y + 8)
    sounds["place"].play()
    say(f"{TOWERS[chosen]['name']} colocada.")
```

**Para completar el paso.** Además, `load` carga los sonidos y crea los
efectos y la lista `floating`; y suenan o saltan partículas al vender, al
disparar y cuando un enemigo llega al castillo:

```python
def load():
    global images, tiles, frames, level, castle, towers, enemies, shots, routes, sounds, effects, floating
    global gold, lives, chosen, message, to_spawn, spawn_timer, clock
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in (
        "grass", "rock", "water1", "water2", "exit", "castle", "ballesta", "bombarda",
        "caracol", "liebre", "jabali", "bolt", "ball")}
    # Qué imagen lleva cada carácter del mapa; las torres van encima de la hierba.
    tiles = {".": images["grass"], "#": images["rock"], "S": images["exit"],
             "C": images["castle"], "T": images["grass"]}
    frames = [px.graphics.new_quad(0, 0, 24, 24), px.graphics.new_quad(24, 0, 24, 24)]
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav")
              for name in ("place", "sell", "deny", "shoot", "boom", "castle", "wave")}
    effects = {
        "boom": px.graphics.new_particle_system(
            colors=[(1, 0.55, 0.1), (1, 0.85, 0.25), (0.95, 0.3, 0.05)],
            speed=(60, 200), life=(0.4, 0.7), size=(2, 5)),
        "sparks": px.graphics.new_particle_system(
            colors=[(1, 1, 1), (1, 0.3, 0.3)], speed=(80, 160), life=0.3, size=2),
        "build": px.graphics.new_particle_system(
            colors=[(0.55, 0.4, 0.25), (0.45, 0.3, 0.18)], speed=(30, 80),
            direction=(200, 340), gravity=400, life=0.3, size=(2, 3)),
    }
    for kind, enemy in ENEMIES.items():  # polvo del color de cada enemigo
        effects[kind] = px.graphics.new_particle_system(
            colors=[enemy["color"]], speed=(15, 45), life=(0.3, 0.5), size=(2, 4))
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    enemies = []    # diccionarios; ver spawn_enemy
    shots = []      # virotes y balas en vuelo
    floating = []   # textos «+5» que suben y se desvanecen
    routes = find_routes()
    gold, lives = START_GOLD, CASTLE_LIVES
    chosen, message = "ballesta", "Haz clic en la hierba."
    to_spawn, spawn_timer, clock = list(GROUP), 0.0, 0.0
```

```python
def sell_tower(col, row):
    global gold
    tower = towers.pop((col, row), None)
    if tower is None:
        return
    level.set(col, row, ".")
    refund = TOWERS[tower["kind"]]["cost"] // 2
    gold += refund
    map_changed()
    sounds["sell"].play()
    say(f"{TOWERS[tower['kind']]['name']} vendida por {refund}.")
```

```python
def update_towers(dt):
    for (col, row), tower in towers.items():
        tower["reload"] -= dt
        if tower["reload"] > 0:
            continue
        kind = TOWERS[tower["kind"]]
        x, y = cell_center(col, row)
        target = pick_target(x, y, kind["range"])
        if target is None:
            tower["reload"] = 0.0     # lista para disparar en cuanto llegue alguien
            continue
        tower["reload"] = kind["reload"]
        tower["flip"] = target["x"] < x
        if tower["kind"] == "ballesta":
            # El virote persigue a su enemigo.
            shots.append({"kind": "bolt", "x": x, "y": y, "target": target})
            sounds["shoot"].play()
        else:
            # La bala va al punto donde estaba el enemigo al disparar.
            shots.append({"kind": "ball", "x": x, "y": y, "tx": target["x"], "ty": target["y"]})
```

```python
def update_enemies(dt):
    global lives
    for enemy in enemies[:]:
        step = ENEMIES[enemy["kind"]]["speed"] * dt
        while step > 0:
            tx, ty = cell_center(*enemy["path"][0])
            if tx != enemy["x"]:
                enemy["flip"] = tx < enemy["x"]   # mira hacia donde va
            before = math.hypot(tx - enemy["x"], ty - enemy["y"])
            if not move_towards(enemy, tx, ty, step):
                break
            step -= before                # lo que sobra se usa en la casilla siguiente
            if enemy["path"][0] == castle:
                enemies.remove(enemy)
                lives = max(0, lives - ENEMIES[enemy["kind"]]["harm"])
                effects["sparks"].emit(16, tx, ty)
                sounds["castle"].play()
                break
            enemy["path"].pop(0)
```

```python
def update(dt):
    global clock, spawn_timer
    clock += dt
    spawn_timer -= dt
    if to_spawn and spawn_timer <= 0:
        spawn_enemy(to_spawn.pop(0))
        spawn_timer += SPAWN_EVERY
    update_enemies(dt)
    update_towers(dt)
    update_shots(dt)
    for effect in effects.values():
        effect.update(dt)
    for text in floating[:]:
        text["t"] += dt
        text["y"] -= 30 * dt
        if text["t"] >= 0.8:
            floating.remove(text)
```

```python
def draw():
    draw_map()
    draw_preview()
    draw_enemies()
    for shot in shots:
        image = images["bolt" if shot["kind"] == "bolt" else "ball"]
        px.graphics.draw(image, shot["x"] - 4, shot["y"] - 4)
    for effect in effects.values():
        px.graphics.draw(effect)
    for text in floating:
        px.graphics.set_color(1, 0.85, 0.35, 1 - text["t"] / 0.8)
        px.graphics.printf(text["text"], text["x"] - 20, text["y"], 40, "center")
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Oro: {gold}    Castillo: {lives}    {message}", 8, PANEL_Y + 20)
```

Programa completo: [`paso5_efectos.py`](../../examples/tutorial_fortin/paso5_efectos.py).

## Paso 6 · Panel, botones y oleadas

PyPex no trae botones, como LÖVE: se hacen con un `Rect`, el ratón y
`printf`. Un botón es un diccionario con su rectángulo, su texto, la función
que llama y otra que dice si está activo:

```python
def new_button(label, x, y, width, height, action, enabled=lambda: True):
    return {"label": label, "rect": px.Rect(x, y, width, height), "action": action, "enabled": enabled}


def tower_button(kind, x):
    tower = TOWERS[kind]
    button = new_button(f"{tower['name']}\n{tower['cost']} de oro", x, PANEL_Y + 10, 108, 44,
                        lambda: choose(kind), enabled=lambda: gold >= tower["cost"])
    button["selected"] = lambda: chosen == kind
    button["icon"] = kind
    return button
```

`button["rect"].contains(x, y)` dice si el punto está dentro del botón. El
botón se recuerda al **pulsar** y actúa al **soltar** dentro de él, como en
casi todos los programas: si arrastras fuera antes de soltar, se cancela.
PyPex llama a `mousereleased(x, y, button)` al soltar:

```python
def mousepressed(x, y, button):
    global pressed
    playing = state in ("build", "wave")
    if button == 2 and playing and y < PANEL_Y:
        sell_tower(*level.cell_at(x, y))
    if button != 1:
        return
    pressed = next((b for b in panel_buttons if b["rect"].contains(x, y) and b["enabled"]()), None)
    if pressed is None and playing and y < PANEL_Y:
        place_tower(*level.cell_at(x, y))


def mousereleased(x, y, button):
    global pressed
    if button == 1 and pressed is not None:
        if pressed["rect"].contains(x, y) and pressed["enabled"]():
            pressed["action"]()
        pressed = None
```

Se dibuja con un color distinto si está apagado, pulsado o con el puntero
encima. El texto se centra con `printf`, que también parte en líneas un
texto con `\n`:

```python
def draw_button(button):
    rect = button["rect"]
    enabled = button["enabled"]()
    if not enabled:
        fill, text = (0.22, 0.22, 0.27), (0.5, 0.5, 0.55)
    elif button is pressed:
        fill, text = (0.95, 0.75, 0.3), (0.1, 0.1, 0.15)
    elif rect.contains(*px.mouse.get_position()) or button.get("selected", lambda: False)():
        fill, text = (0.4, 0.45, 0.62), (1, 1, 1)
    else:
        fill, text = (0.28, 0.3, 0.4), (1, 1, 1)
    px.graphics.set_color(*fill)
    px.graphics.rectangle("fill", rect.x, rect.y, rect.width, rect.height)
    left, width = rect.x, rect.width
    if "icon" in button:   # botón de torre: dibujo a la izquierda, texto a la derecha
        px.graphics.draw(images[button["icon"]], rect.x + 2, rect.y + 6)
        if not enabled:    # apagado: un velo del color del botón encima del dibujo
            px.graphics.set_color(*fill, 0.6)
            px.graphics.rectangle("fill", rect.x + 2, rect.y + 6, 32, 32)
        left, width = rect.x + 32, rect.width - 34
    px.graphics.set_color(0.08, 0.08, 0.12)
    px.graphics.rectangle("line", rect.x, rect.y, rect.width, rect.height)
    px.graphics.set_color(*text)
    # Alto del texto: el de una línea por el número de líneas.
    text_height = font.measure("Ag")[1] * (button["label"].count("\n") + 1)
    px.graphics.printf(button["label"], left, rect.y + (rect.height - text_height) / 2, width, "center")
```

El panel muestra el oro, las vidas y el mensaje. `printf` con un ancho parte
los mensajes largos en varias líneas:

```python
def draw_panel():
    px.graphics.set_color(0.16, 0.16, 0.22)
    px.graphics.rectangle("fill", 0, PANEL_Y, WIDTH, HEIGHT - PANEL_Y)
    px.graphics.set_color(1, 0.85, 0.35)
    px.graphics.print(f"Oro: {gold}", 234, PANEL_Y + 5)
    px.graphics.set_color(1, 0.55, 0.55)
    px.graphics.print(f"Castillo: {lives}", 234, PANEL_Y + 24)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Oleada {wave} de {WAVES_PER_MAP}", 234, PANEL_Y + 43)
    px.graphics.set_color(0.8, 0.85, 1)
    px.graphics.printf(message, 346, PANEL_Y + 6, 120, "left")
```

**Oleadas.** `WAVES` dice qué enemigos trae cada oleada. El botón **Empezar
oleada** (o `Espacio`) llena `to_spawn`; cuando no quedan enemigos por salir
ni en el mapa, la oleada termina y se gana oro:

```python
WAVES = [[(6, "caracol")],
         [(8, "caracol"), (2, "liebre")],
         [(10, "liebre")],
         [(8, "caracol"), (2, "jabali")],
         [(6, "caracol"), (6, "liebre"), (4, "jabali")]]


def start_wave():
    global to_spawn, spawn_timer, state
    if state != "build":
        return
    to_spawn = [kind for count, kind in WAVES[wave - 1] for _ in range(count)]
    spawn_timer = 0.0
    state = "wave"
    sounds["wave"].play()
    say(f"¡Oleada {wave}!")


def wave_over():
    """Sin enemigos por salir ni en el mapa: preparación, o fin del mapa."""
    global wave, gold, state
    shots.clear()
    if wave == WAVES_PER_MAP:
        state = "won"
        return
    wave += 1
    gold += WAVE_BONUS
    state = "build"
    say(f"Oleada superada: +{WAVE_BONUS} de oro.")
```

La variable `state` distingue la preparación (`"build"`) de la oleada
(`"wave"`), como en los juegos anteriores:

```python
def update(dt):
    global clock, spawn_timer, state
    if state not in ("build", "wave"):
        return
    clock += dt
    if state == "wave":
        spawn_timer -= dt
        if to_spawn and spawn_timer <= 0:
            spawn_enemy(to_spawn.pop(0))
            spawn_timer += SPAWN_EVERY
        update_enemies(dt)
        update_towers(dt)
        update_shots(dt)
        if lives <= 0:
            state = "lost"
        elif not to_spawn and not enemies:
            wave_over()
    for effect in effects.values():
        effect.update(dt)
    for text in floating[:]:
        text["t"] += dt
        text["y"] -= 30 * dt
        if text["t"] >= 0.8:
            floating.remove(text)
```

**Para completar el paso.** Además: las constantes de las oleadas y `state`;
`load` crea la fuente y los botones y llama a `start_map`, que prepara el
mapa; `Espacio` también empieza la oleada; `draw_map` solo enseña el camino
durante la preparación, y `draw` dibuja el panel y los botones:

```python
WAVES_PER_MAP = 5
WAVE_BONUS = 10
# Las cinco oleadas del mapa 1: (cuántos, de qué tipo), en orden de salida.
WAVES = [[(6, "caracol")],
         [(8, "caracol"), (2, "liebre")],
         [(10, "liebre")],
         [(8, "caracol"), (2, "jabali")],
         [(6, "caracol"), (6, "liebre"), (4, "jabali")]]
state = "build"  # "build", "wave", "won" o "lost"
```

```python
def load():
    global font, images, tiles, frames, sounds, effects, panel_buttons, pressed
    font = px.graphics.new_font(size=16)
    px.graphics.set_font(font)
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in (
        "grass", "rock", "water1", "water2", "exit", "castle", "ballesta", "bombarda",
        "caracol", "liebre", "jabali", "bolt", "ball")}
    # Qué imagen lleva cada carácter del mapa; las torres van encima de la hierba.
    tiles = {".": images["grass"], "#": images["rock"], "S": images["exit"],
             "C": images["castle"], "T": images["grass"]}
    frames = [px.graphics.new_quad(0, 0, 24, 24), px.graphics.new_quad(24, 0, 24, 24)]
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav")
              for name in ("place", "sell", "deny", "shoot", "boom", "castle", "wave")}
    effects = {
        "boom": px.graphics.new_particle_system(
            colors=[(1, 0.55, 0.1), (1, 0.85, 0.25), (0.95, 0.3, 0.05)],
            speed=(60, 200), life=(0.4, 0.7), size=(2, 5)),
        "sparks": px.graphics.new_particle_system(
            colors=[(1, 1, 1), (1, 0.3, 0.3)], speed=(80, 160), life=0.3, size=2),
        "build": px.graphics.new_particle_system(
            colors=[(0.55, 0.4, 0.25), (0.45, 0.3, 0.18)], speed=(30, 80),
            direction=(200, 340), gravity=400, life=0.3, size=(2, 3)),
    }
    for kind, enemy in ENEMIES.items():  # polvo del color de cada enemigo
        effects[kind] = px.graphics.new_particle_system(
            colors=[enemy["color"]], speed=(15, 45), life=(0.3, 0.5), size=(2, 4))
    pressed = None
    panel_buttons = [
        tower_button("ballesta", 6),
        tower_button("bombarda", 118),
        new_button("Empezar oleada", 470, PANEL_Y + 10, 124, 44, start_wave,
                   enabled=lambda: state == "build"),
    ]
    start_map()
```

```python
def start_map():
    """Empieza el mapa: oro, vidas y oleadas de nuevo."""
    global level, castle, towers, enemies, shots, floating, routes
    global gold, lives, wave, to_spawn, spawn_timer, chosen, message, clock, state
    level = px.tilemap.load("maps/1.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    enemies = []    # diccionarios; ver spawn_enemy
    shots = []      # virotes y balas en vuelo
    floating = []   # textos «+5» que suben y se desvanecen
    gold, lives, wave = START_GOLD, CASTLE_LIVES, 1
    to_spawn, spawn_timer, clock = [], 0.0, 0.0
    chosen, message = "ballesta", "Elige una torre y haz clic en la hierba."
    routes = find_routes()
    state = "build"
```

```python
def keypressed(key):
    if key in ("1", "2"):
        choose(("ballesta", "bombarda")[int(key) - 1])
    elif key == "space":
        start_wave()
```

```python
def draw():
    draw_map()
    if state in ("build", "wave"):
        draw_preview()
    draw_enemies()
    for shot in shots:
        image = images["bolt" if shot["kind"] == "bolt" else "ball"]
        px.graphics.draw(image, shot["x"] - 4, shot["y"] - 4)
    for effect in effects.values():
        px.graphics.draw(effect)
    for text in floating:
        px.graphics.set_color(1, 0.85, 0.35, 1 - text["t"] / 0.8)
        px.graphics.printf(text["text"], text["x"] - 20, text["y"], 40, "center")
    draw_panel()
    for button in panel_buttons:
        draw_button(button)
    if state in ("won", "lost"):
        px.graphics.set_color(1, 0.85, 0.35)
        px.graphics.printf("¡Has ganado!" if state == "won" else "El castillo ha caído", 0, 180, WIDTH, "center")
```

```python
def draw_map():
    tiles["~"] = images["water1" if int(clock * 2) % 2 == 0 else "water2"]
    level.draw(tiles)
    for (col, row), tower in towers.items():
        cell = level.cell_rect(col, row)
        px.graphics.draw(images[tower["kind"]], cell.x, cell.y, flip_x=tower["flip"])
    if state == "build":
        # En preparación se ve el camino que seguirán los enemigos.
        px.graphics.set_color(1, 0.9, 0.4, 0.5)
        for route in routes or []:
            for a, b in zip(route, route[1:]):
                px.graphics.line(*cell_center(*a), *cell_center(*b))
```

Programa completo: [`paso6_panel.py`](../../examples/tutorial_fortin/paso6_panel.py).

## Paso 7 · El juego completo

El juego final añade lo que ya sabes hacer de los otros tutoriales. Estas son
las partes de [`paso7_juego.py`](../../examples/tutorial_fortin/paso7_juego.py) que cambian.

**Pantallas.** `state` tiene más valores, y cada pantalla tiene sus botones:

```python
state = "title"  # "title", "build", "wave", "pause", "map_done" o "result"


def visible_buttons():
    """Botones de la pantalla actual."""
    if state in ("build", "wave"):
        return panel_buttons
    return {"title": title_buttons, "pause": pause_buttons, "result": result_buttons}.get(state, [])
```

`mousepressed` busca en `visible_buttons()` en lugar de en `panel_buttons`,
y `draw` dibuja los de la pantalla actual. La pausa recuerda de qué pantalla
venía:

```python
def pause():
    global paused_from
    paused_from = state
    set_state("pause")


def resume():
    set_state(paused_from)


def keypressed(key):
    if key == "escape":
        if state in ("build", "wave"):
            pause()
        elif state == "pause":
            resume()
        elif state in ("title", "result"):
            px.quit()
    elif state in ("build", "wave"):
        if key in ("1", "2"):
            choose(("ballesta", "bombarda")[int(key) - 1])
        elif key == "space":
            start_wave()
        elif key == "f":
            toggle_fast()
```

**Dos mapas.** El mapa 2 tiene dos salidas: los enemigos salen por turnos, y
con la mitad más de vida:

```python
def spawn_enemy(kind):
    """Saca un enemigo por una salida; con varias salidas, por turnos."""
    global spawned
    exits = level.find("S")
    exit_ = exits[spawned % len(exits)]
    spawned += 1
    hp = ENEMIES[kind]["hp"] * HP_FACTOR[map_number]
    x, y = cell_center(*exit_)
    enemies.append({
        "kind": kind, "hp": hp, "max_hp": hp, "x": x, "y": y, "flip": False,
        # path[0] es la casilla hacia la que va; la última, el castillo.
        "path": level.find_path(exit_, castle, solid=BLOCKED)[1:],
    })
```

Al superar la quinta oleada se suman puntos por cada vida del castillo y se
pasa al mapa siguiente, o a la victoria:

```python
def wave_over():
    """Sin enemigos por salir ni en el mapa: preparación o mapa superado."""
    global wave, gold, score, map_done_time
    shots.clear()
    if wave < WAVES_PER_MAP:
        wave += 1
        gold += WAVE_BONUS
        set_state("build")
        say(f"Oleada superada: +{WAVE_BONUS} de oro.")
        return
    score += lives * POINTS_PER_LIFE
    if map_number < MAPS:
        map_done_time = 0.0
        set_state("map_done")
    else:
        finish(True)
```

**Velocidad ×2.** En lugar de multiplicar `dt` (los enemigos darían saltos el
doble de largos), se da el mismo paso dos veces:

```python
def update(dt):
    global map_done_time, result_time
    if state == "map_done":
        map_done_time += dt
        if map_done_time >= MAP_DONE_TIME:
            start_map(map_number + 1)
    elif state == "result":
        result_time += dt
    elif state in ("build", "wave"):
        for _ in range(2 if fast else 1):   # ×2: el mismo paso, dos veces
            if state in ("build", "wave"):
                step(dt)
```

**Para completar el paso.** Para terminar, el resto de cambios del juego
final: las constantes de los dos mapas y las oleadas de cada uno, `load` con
los botones de todas las pantallas, `start_map` con el número de mapa, el
reinicio desde la pausa, los puntos al derrotar enemigos, el resultado
(`finish` y `draw_screen`) y `step`, que es el `update` del paso 6 dentro del
×2:

```python
MAPS = 2
MAP_DONE_TIME = 2.0           # s que se ve «¡Mapa superado!»
RESULT_DELAY = 1.0            # s antes de poder salir de victoria o derrota
POINTS_PER_LIFE = 50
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
```

```python
def load():
    global font, big_font, images, tiles, frames, sounds, effects
    global title_buttons, panel_buttons, pause_buttons, result_buttons, pressed, fast
    font = px.graphics.new_font(size=16)
    big_font = px.graphics.new_font(size=56)
    px.graphics.set_background_color(0.1, 0.1, 0.14)
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in (
        "grass", "rock", "water1", "water2", "exit", "castle", "ballesta", "bombarda",
        "caracol", "liebre", "jabali", "bolt", "ball")}
    # Qué imagen lleva cada carácter del mapa; las torres van encima de la hierba.
    tiles = {".": images["grass"], "#": images["rock"], "S": images["exit"],
             "C": images["castle"], "T": images["grass"]}
    frames = [px.graphics.new_quad(0, 0, 24, 24), px.graphics.new_quad(24, 0, 24, 24)]
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav")
              for name in ("place", "sell", "deny", "shoot", "boom", "castle", "wave")}
    effects = {
        "boom": px.graphics.new_particle_system(
            colors=[(1, 0.55, 0.1), (1, 0.85, 0.25), (0.95, 0.3, 0.05)],
            speed=(60, 200), life=(0.4, 0.7), size=(2, 5)),
        "sparks": px.graphics.new_particle_system(
            colors=[(1, 1, 1), (1, 0.3, 0.3)], speed=(80, 160), life=0.3, size=2),
        "build": px.graphics.new_particle_system(
            colors=[(0.55, 0.4, 0.25), (0.45, 0.3, 0.18)], speed=(30, 80),
            direction=(200, 340), gravity=400, life=0.3, size=(2, 3)),
    }
    for kind, enemy in ENEMIES.items():  # polvo del color de cada enemigo
        effects[kind] = px.graphics.new_particle_system(
            colors=[enemy["color"]], speed=(15, 45), life=(0.3, 0.5), size=(2, 4))
    pressed, fast = None, False
    title_buttons = [
        new_button("Jugar", 240, 260, 160, 44, new_game),
        new_button("Salir", 240, 316, 160, 44, px.quit),
    ]
    panel_buttons = [
        tower_button("ballesta", 6),
        tower_button("bombarda", 118),
        new_button("Empezar oleada", 470, PANEL_Y + 10, 124, 44, start_wave,
                   enabled=lambda: state == "build"),
        new_button("×2", 600, PANEL_Y + 10, 34, 44, toggle_fast),
    ]
    panel_buttons[3]["selected"] = lambda: fast
    pause_buttons = [
        new_button("Continuar", 240, 200, 160, 44, resume),
        new_button("Reiniciar mapa", 240, 256, 160, 44, restart_map),
        new_button("Volver al inicio", 240, 312, 160, 44, lambda: set_state("title")),
    ]
    result_buttons = [
        new_button("Volver al inicio", 240, 300, 160, 44, lambda: set_state("title"),
                   enabled=lambda: result_time >= RESULT_DELAY),
    ]
    new_game()
    set_state("title")
```

```python
def new_game():
    global score, defeated
    score, defeated = 0, 0
    start_map(1)
```

```python
def restart_map():
    """Desde la pausa: el mapa vuelve a empezar y se pierden sus puntos."""
    global score, defeated
    score, defeated = score_at_start, defeated_at_start
    start_map(map_number)
```

```python
def start_map(number):
    """Empieza un mapa: oro, vidas y oleadas de nuevo."""
    global map_number, level, castle, towers, enemies, shots, floating, routes
    global gold, lives, wave, to_spawn, spawn_timer, spawned, chosen, message, clock
    global score_at_start, defeated_at_start
    map_number = number
    level = px.tilemap.load(f"maps/{number}.txt", tile_size=TILE)
    castle = level.find("C")[0]
    towers = {}     # (col, row) -> {"kind", "reload", "flip"}
    enemies = []    # diccionarios; ver spawn_enemy
    shots = []      # virotes y balas en vuelo
    floating = []   # textos «+5» que suben y se desvanecen
    for effect in effects.values():
        effect.clear()
    gold, lives, wave = START_GOLD, CASTLE_LIVES, 1
    to_spawn, spawn_timer, spawned, clock = [], 0.0, 0, 0.0
    chosen, message = "ballesta", "Elige una torre y haz clic en la hierba."
    score_at_start, defeated_at_start = score, defeated
    routes = find_routes()
    set_state("build")
```

```python
def set_state(new_state):
    global state
    state = new_state
```

```python
def mousepressed(x, y, button):
    global pressed
    playing = state in ("build", "wave")
    if button == 2 and playing and y < PANEL_Y:
        sell_tower(*level.cell_at(x, y))
    if button != 1:
        return
    pressed = next((b for b in visible_buttons() if b["rect"].contains(x, y) and b["enabled"]()), None)
    if pressed is None and playing and y < PANEL_Y:
        place_tower(*level.cell_at(x, y))
```

```python
def toggle_fast():
    global fast
    fast = not fast
```

```python
def start_wave():
    global to_spawn, spawn_timer, spawned
    if state != "build":
        return
    to_spawn = [kind for count, kind in WAVES[map_number][wave - 1] for _ in range(count)]
    spawn_timer, spawned = 0.0, 0
    set_state("wave")
    sounds["wave"].play()
    say(f"¡Oleada {wave}!")
```

```python
def hurt(enemy, damage):
    global gold, score, defeated
    if enemy not in enemies:
        return
    enemy["hp"] -= damage
    if enemy["hp"] > 0:
        return
    enemies.remove(enemy)
    info = ENEMIES[enemy["kind"]]
    gold += info["gold"]
    score += info["points"]
    defeated += 1
    effects[enemy["kind"]].emit(12, enemy["x"], enemy["y"])
    floating.append({"text": f"+{info['gold']}", "x": enemy["x"], "y": enemy["y"] - 10, "t": 0.0})
```

```python
def finish(victory):
    global won, result_time
    won, result_time = victory, 0.0
    set_state("result")
```

```python
def step(dt):
    global clock, spawn_timer
    clock += dt
    if state == "wave":
        spawn_timer -= dt
        if to_spawn and spawn_timer <= 0:
            spawn_enemy(to_spawn.pop(0))
            spawn_timer += SPAWN_EVERY
        update_enemies(dt)
        update_towers(dt)
        update_shots(dt)
        if lives <= 0:
            finish(False)
            return
        if not to_spawn and not enemies:
            wave_over()
    for effect in effects.values():
        effect.update(dt)
    for text in floating[:]:
        text["t"] += dt
        text["y"] -= 30 * dt
        if text["t"] >= 0.8:
            floating.remove(text)
```

```python
def draw():
    px.graphics.set_font(font)
    draw_map()
    if state in ("build", "wave"):
        draw_preview()
    draw_enemies()
    for shot in shots:
        image = images["bolt" if shot["kind"] == "bolt" else "ball"]
        px.graphics.draw(image, shot["x"] - 4, shot["y"] - 4)
    for effect in effects.values():
        px.graphics.draw(effect)
    for text in floating:
        px.graphics.set_color(1, 0.85, 0.35, 1 - text["t"] / 0.8)
        px.graphics.printf(text["text"], text["x"] - 20, text["y"], 40, "center")
    draw_panel()
    draw_screen()
    for button in visible_buttons():
        draw_button(button)
```

```python
def draw_screen():
    """Título, pausa, mapa superado y resultado, sobre un velo."""
    if state in ("build", "wave"):
        return
    px.graphics.set_color(0.05, 0.05, 0.1, 0.7)
    px.graphics.rectangle("fill", 0, 0, WIDTH, HEIGHT)
    if state == "title":
        title, lines = "FORTÍN", ["Coloca torres para que los enemigos no lleguen al castillo.",
                                  "Clic izquierdo: construir · clic derecho: vender · Esc: pausa"]
    elif state == "pause":
        title, lines = "PAUSA", []
    elif state == "map_done":
        title, lines = f"¡Mapa {map_number} superado!", [f"Puntos: {score}"]
    else:
        title = "¡VICTORIA!" if won else "DERROTA"
        lines = [f"Enemigos derrotados: {defeated}", f"Puntos: {score}"]
    px.graphics.set_font(big_font)
    px.graphics.set_color(1, 0.85, 0.35)
    px.graphics.printf(title, 0, 100, WIDTH, "center")
    px.graphics.set_font(font)
    px.graphics.set_color(1, 1, 1)
    for i, line in enumerate(lines):
        px.graphics.printf(line, 0, 190 + i * 24, WIDTH, "center")
```

Programa completo: [`paso7_juego.py`](../../examples/tutorial_fortin/paso7_juego.py).
Para seguir creciendo sin que un archivo se haga enorme, sigue con la
[guía de escenas](escenas.md).

## ¿Y ahora qué?

- Dibuja tu propio mapa: copia `maps/1.txt` y cambia caracteres. Deja al menos
  un camino de cada `S` a la `C`.
- Añade una tercera torre: una entrada nueva en `TOWERS`, su botón en el panel
  y su disparo en `update_towers`.
- Cambia las oleadas de `WAVES` para hacer el juego más fácil o más difícil.
- Consulta la [referencia de la API](../referencia-api.md) y el
  [diseño de Fortín](../diseno-defensa.md).
