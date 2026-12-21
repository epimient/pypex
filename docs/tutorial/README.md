# Tutorial: Invasores de PyPex paso a paso

En este tutorial construirás, desde cero, el juego de referencia de PyPex: una
nave que dispara a una formación de invasores. Cada paso es un programa
completo que puedes ejecutar y añade **una sola idea**. Al terminar el paso 10
tendrás el juego de [`games/invaders/main.py`](../../games/invaders/main.py).

Solo necesitas saber lo básico de Python: variables, `if`, `for`, listas,
diccionarios y funciones. No hace falta saber programación orientada a objetos.

Los programas de cada paso están en [`examples/tutorial/`](../../examples/tutorial/).
La [referencia de la API](../referencia-api.md) describe cada función con detalle.

## Antes de empezar

Desde la raíz del repositorio, una sola vez:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
```

En cada terminal nueva, vuelve a activar el entorno con
`source .venv/bin/activate`. Si ves `ModuleNotFoundError: No module named 'pypex'`,
el entorno no está activado.

Crea una carpeta para tu juego (por ejemplo `mi_juego/`) y, a partir del
paso 4, copia dentro la carpeta de imágenes `examples/tutorial/assets/`. Para
ejecutar un paso: `python mi_juego/main.py`, o directamente los del
repositorio: `python examples/tutorial/paso1_hola.py`.

Desde 0.4 también puedes usar el comando `pypex` (ver la
[guía de inicio rápido](../inicio-rapido.md)): `pypex run mi_juego --watch`
reinicia el juego cada vez que guardas, y `pypex doctor mi_juego` revisa el
proyecto y dice cómo arreglar lo que falle.

## La idea de PyPex en una frase

Escribes funciones con nombres fijos y PyPex las llama por ti:

| Función | Cuándo la llama PyPex |
| --- | --- |
| `load()` | Una vez, al empezar, con la ventana ya abierta. |
| `update(dt)` | Unas 60 veces por segundo. `dt` son los segundos desde la vez anterior. |
| `draw()` | Justo después de `update`, con la pantalla ya limpia. |
| `keypressed(key)` | Cada vez que se pulsa una tecla. |

Todas son opcionales. Al final del archivo, `px.run(...)` abre la ventana y
empieza a llamarlas.

## Paso 1 · Una ventana con un texto

```python
# Paso 1: abrir una ventana y escribir un texto.
import pypex as px


def draw():
    px.graphics.print("¡Hola, PyPex!", 260, 230)


px.run("Paso 1: hola", 640, 480)
```

`px.run("Paso 1: hola", 640, 480)` abre una ventana de 640×480 píxeles con ese
título. Como solo hay `draw()`, PyPex la llama en cada fotograma y el texto
aparece. Las coordenadas empiezan en la esquina superior izquierda: `x` crece
hacia la derecha e `y` **hacia abajo**. Cierra con el botón de la ventana.

## Paso 2 · Mover la nave

```python
# Paso 2: una nave (de momento, un rectángulo) que se mueve con el teclado.
import pypex as px

WIDTH, HEIGHT = 640, 480
PLAYER_SPEED = 220  # píxeles por segundo

# Un diccionario guarda los datos de la nave. Como solo cambiamos su contenido,
# las funciones pueden modificarlo sin escribir "global".
player = {"x": 304, "y": 424}


def update(dt):
    # dt son los segundos desde el fotograma anterior: así la velocidad es la
    # misma en un ordenador rápido y en uno lento.
    if px.keyboard.is_down("left", "a"):
        player["x"] -= PLAYER_SPEED * dt
    if px.keyboard.is_down("right", "d"):
        player["x"] += PLAYER_SPEED * dt
    # No dejar que salga de la pantalla.
    player["x"] = min(max(player["x"], 0), WIDTH - 32)


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    px.graphics.set_color(0.2, 0.8, 1)
    px.graphics.rectangle("fill", player["x"], player["y"], 32, 32)


px.run("Paso 2: mover la nave", WIDTH, HEIGHT)
```

Tres ideas nuevas:

- **`update(dt)`** cambia los datos; **`draw()`** solo pinta. Separarlo así
  hace el código fácil de seguir.
- **Multiplicar por `dt`**: `220 * dt` son los píxeles que toca avanzar en este
  fotograma para ir a 220 píxeles por segundo, vaya el ordenador rápido o lento.
- **`px.keyboard.is_down("left", "a")`** es `True` mientras alguna de esas teclas
  esté pulsada. Sirve para acciones continuas, como moverse. Para algo que debe
  pasar **una vez** por pulsación (salir con Escape) se usa `keypressed(key)`.

Los datos de la nave están en un diccionario. Las funciones pueden cambiar
`player["x"]` sin más; solo si **sustituyes** una variable entera (`x = ...`)
tienes que avisar con `global x`.

## Paso 3 · Disparar

```python
# Paso 3: disparar. Solo puede haber una bala propia en pantalla.
import pypex as px

WIDTH, HEIGHT = 640, 480
PLAYER_SPEED = 220
PLAYER_BULLET_SPEED = 330

player = {"x": 304, "y": 424}
bullet = None  # None significa "no hay bala"


def update(dt):
    global bullet  # necesario porque a veces sustituimos la bala entera
    if px.keyboard.is_down("left", "a"):
        player["x"] -= PLAYER_SPEED * dt
    if px.keyboard.is_down("right", "d"):
        player["x"] += PLAYER_SPEED * dt
    player["x"] = min(max(player["x"], 0), WIDTH - 32)

    # Disparar mientras se mantiene Espacio, si no hay otra bala.
    if bullet is None and px.keyboard.is_down("space"):
        bullet = {"x": player["x"] + 14, "y": player["y"] - 12}

    if bullet is not None:
        bullet["y"] -= PLAYER_BULLET_SPEED * dt
        if bullet["y"] < -12:  # salió por arriba
            bullet = None


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    px.graphics.set_color(0.2, 0.8, 1)
    px.graphics.rectangle("fill", player["x"], player["y"], 32, 32)
    if bullet is not None:
        px.graphics.set_color(1, 1, 0.4)
        px.graphics.rectangle("fill", bullet["x"], bullet["y"], 4, 12)


px.run("Paso 3: disparar", WIDTH, HEIGHT)
```

`bullet = None` significa «no hay bala». Mientras no la haya y se mantenga
Espacio, se crea una; así solo existe **una bala propia** a la vez. Como aquí
sí sustituimos `bullet` entera, `update` necesita `global bullet`.

## Paso 4 · Imágenes

Copia `examples/tutorial/assets/` dentro de tu carpeta. Después:

```python
# Paso 4: cambiar los rectángulos por imágenes cargadas en load().
import pypex as px

WIDTH, HEIGHT = 640, 480
PLAYER_SPEED = 220
PLAYER_BULLET_SPEED = 330

player = {"x": 304, "y": 424}
bullet = None


def load():
    # load() se llama una vez, con la ventana abierta. Las rutas son relativas
    # a la carpeta de este archivo.
    global images
    images = {
        "player": px.graphics.new_sprite("assets/player.png"),
        "bullet_player": px.graphics.new_sprite("assets/bullet_player.png"),
    }


def update(dt):
    global bullet
    if px.keyboard.is_down("left", "a"):
        player["x"] -= PLAYER_SPEED * dt
    if px.keyboard.is_down("right", "d"):
        player["x"] += PLAYER_SPEED * dt
    # Ahora usamos el ancho real de la imagen en lugar de escribir 32.
    player["x"] = min(max(player["x"], 0), WIDTH - images["player"].width)

    if bullet is None and px.keyboard.is_down("space"):
        bullet = {"x": player["x"] + 14, "y": player["y"] - images["bullet_player"].height}

    if bullet is not None:
        bullet["y"] -= PLAYER_BULLET_SPEED * dt
        if bullet["y"] < -images["bullet_player"].height:
            bullet = None


def keypressed(key):
    if key == "escape":
        px.quit()


def draw():
    px.graphics.draw(images["player"], player["x"], player["y"])
    if bullet is not None:
        px.graphics.draw(images["bullet_player"], bullet["x"], bullet["y"])


px.run("Paso 4: imágenes", WIDTH, HEIGHT)
```

- **`load()`** carga los recursos una sola vez. No cargues imágenes dentro de
  `draw()`: se repetiría 60 veces por segundo.
- Las rutas como `"assets/player.png"` son **relativas a la carpeta del
  archivo**, así que el juego funciona lo ejecutes desde donde lo ejecutes.
- Una imagen sabe su tamaño: `images["player"].width`. Así no repetimos
  números como 32 por todo el código.

## Paso 5 · La formación enemiga

`update` empieza a crecer, así que lo dividimos en funciones con nombre. Este
paso añade constantes de la formación:

```python
ENEMY_ROWS, ENEMY_COLUMNS = 4, 8
ENEMY_SIZE = 24
ENEMY_STEP_X, ENEMY_STEP_Y = 48, 34
# La formación empieza centrada: 7 huecos de 48 px más un enemigo de 24 px.
ENEMY_START_X = (WIDTH - ((ENEMY_COLUMNS - 1) * ENEMY_STEP_X + ENEMY_SIZE)) / 2
ENEMY_START_Y = 80
FORMATION_SPEED = 40
```

Una función **`new_game()`** prepara todo; la llamamos desde `load()` y en el
paso 7 servirá también para reiniciar:

```python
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
```

Cada enemigo es un diccionario dentro de la lista `enemies`. La construimos con
una *comprensión de lista*: un `for` dentro de los corchetes que crea los 32.

`update` ahora solo reparte el trabajo:

```python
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
```

En `move_player`, `is_down("right", "d") - is_down("left", "a")` vale `1`, `-1`
o `0` (porque `True` cuenta como 1), y basta una sola fórmula para moverse.
`move_formation` busca el enemigo más a la izquierda y el más a la derecha: si
el siguiente paso sacaría a alguno de la pantalla, la formación cambia de
sentido y baja 16 píxeles.

Por último, `draw()` pinta los enemigos:

```python
def draw():
    for enemy in enemies:
        px.graphics.draw(enemy["image"], enemy["x"], enemy["y"])
    px.graphics.draw(images["player"], player["x"], player["y"])
    if bullet is not None:
        px.graphics.draw(images["bullet_player"], bullet["x"], bullet["y"])
```

Programa completo: [`paso5_enemigos.py`](../../examples/tutorial/paso5_enemigos.py).

## Paso 6 · Choques y puntos

Para saber si dos cosas se tocan, PyPex ofrece `Rect(x, y, ancho, alto)` y su
método `overlaps(otro)`. Importamos `Rect` junto a `px`:

```python
import pypex as px
from pypex import Rect
```

Dos reglas de juego como funciones: cuántos puntos da cada fila y cómo acelera
la formación (sustituyen a la constante `FORMATION_SPEED`):

```python
def points_for_row(row):
    """Puntos de una fila, de arriba (40) hacia abajo (10)."""
    return 40 - row * 10


def formation_speed(destroyed):
    """La formación acelera un 5 % por enemigo destruido, hasta 3 veces."""
    return 40.0 * min(1.05 ** max(destroyed, 0), 3.0)
```

Las **zonas de impacto** son algo menores que las imágenes, para que un roce en
la esquina no cuente:

```python
def player_box():
    return Rect(player["x"] + 4, player["y"] + 6, 24, 20)


def enemy_box(enemy):
    return Rect(enemy["x"] + 2, enemy["y"] + 3, 20, 18)


def bullet_box(shot, image):
    return Rect(shot["x"], shot["y"], image.width, image.height)
```

`new_game()` pone a cero `score` y `destroyed` (añádelos al `global` y al
final de la función). `load()` también carga una fuente con
`px.graphics.new_font(size=28)` y la activa con `px.graphics.set_font(font)`:

```python
def load():
    global images, font
    images = {
        name: px.graphics.new_sprite(f"assets/{name}.png")
        for name in ("player", "enemy_top", "enemy_mid", "enemy_bottom", "bullet_player")
    }
    font = px.graphics.new_font(size=28)
    px.graphics.set_font(font)
    new_game()


def new_game():
    """Coloca la nave y crea la formación. Más adelante servirá para reiniciar."""
    global player, enemies, bullet, direction, score, destroyed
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
```

`move_bullets` comprueba el choque cada vez que la bala se mueve:

```python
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
```

`move_formation` usa ahora `formation_speed(destroyed)` y no hace nada si ya no
quedan enemigos. `draw()` escribe el marcador:

```python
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


def draw():
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Puntos: {score}", 16, 10)
    for enemy in enemies:
        px.graphics.draw(enemy["image"], enemy["x"], enemy["y"])
    px.graphics.draw(images["player"], player["x"], player["y"])
    if bullet is not None:
        px.graphics.draw(images["bullet_player"], bullet["x"], bullet["y"])
```

Programa completo: [`paso6_choques.py`](../../examples/tutorial/paso6_choques.py).

## Paso 7 · Portada, victoria y derrota

Un juego suele tener varias pantallas. En PyPex no hacen falta clases ni
escenas: basta **una variable** que diga en qué pantalla estamos.

```python
DEFENSE_LINE = 440  # si un enemigo la cruza, se pierde
RESULT_DELAY = 1.0  # segundos antes de poder reiniciar
# La pantalla actual: "start" (portada), "play" (partida) o "result".
state = "start"
```

`load()` ya no empieza la partida; lo hará `new_game()` al pulsar Espacio, y
por eso pone `state = "play"`. `finish()` termina la partida:

```python
def load():
    global images, font
    images = {
        name: px.graphics.new_sprite(f"assets/{name}.png")
        for name in ("player", "enemy_top", "enemy_mid", "enemy_bottom", "bullet_player")
    }
    font = px.graphics.new_font(size=28)
    px.graphics.set_font(font)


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
```

`update` solo mueve cosas durante la partida, y al final comprueba si se ganó o
se perdió:

```python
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
```

`keypressed` empieza o reinicia. En el resultado espera un segundo
(`RESULT_DELAY`): si no, quien sigue pulsando Espacio para disparar reiniciaría
sin llegar a ver si ganó.

```python
def keypressed(key):
    if key == "escape":
        px.quit()
    elif key in ("space", "return"):
        # El retraso evita reiniciar sin querer mientras aún se dispara.
        if state == "start" or (state == "result" and result_time >= RESULT_DELAY):
            new_game()
```

`draw` elige qué pintar según `state`. Lo de la partida pasa a `draw_play`, y
`centered` centra un texto midiéndolo con `font.measure`:

```python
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
```

Programa completo: [`paso7_pantallas.py`](../../examples/tutorial/paso7_pantallas.py).
Ya es un juego: se puede ganar, perder y volver a empezar.

## Paso 8 · Disparos enemigos y vidas

Este paso añade el peligro. Con él, tu archivo hace lo mismo que
[`games/invaders/main.py`](../../games/invaders/main.py) salvo el sonido, que
llega en el paso 9, el récord, que llega en el 10, y algunos comentarios. Aquí
se muestran completas todas las partes nuevas o cambiadas.

**Nuevas constantes y reglas.** Las balas enemigas tienen su velocidad y un
máximo en pantalla; los enemigos disparan más a menudo cuanto más avanza la
partida; y el fondo lleva estrellas. `points_for_row` además avisa si recibe una
fila imposible.

```python
ENEMY_BULLET_SPEED = 170
MAX_ENEMY_BULLETS = 4
```

```python
def points_for_row(row):
    """Puntos de una fila, de arriba (40) hacia abajo (10)."""
    if not 0 <= row < ENEMY_ROWS:
        raise ValueError("La fila enemiga debe estar entre 0 y 3.")
    return 40 - row * 10


def fire_interval(destroyed):
    """Segundos entre disparos enemigos: de 1,2 a 0,5."""
    total = ENEMY_ROWS * ENEMY_COLUMNS
    return 1.2 - 0.7 * min(max(destroyed, 0), total) / total


# Ochenta estrellas fijas (x, y, tamaño); una de cada tres mide 2 px.
STARS = [
    ((i * 73 + 11) % WIDTH, (i * 47 + 19) % 390 + 30, 2 if i % 3 == 0 else 1)
    for i in range(80)
]
```

**Cargar la imagen de la bala enemiga y preparar la partida.** `load()` añade
`"bullet_enemy"` a la lista de imágenes. `new_game()` pone 3 vidas, una lista de
balas enemigas, un temporizador de disparo y dos datos en la nave para la
invulnerabilidad:

```python
def load():
    global images, font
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
```

**Choques que no fallan con el juego lento.** Si un fotograma tarda, una bala
rápida puede saltar de un lado a otro de un enemigo sin tocarlo nunca. La
solución es alargar su caja hacia atrás para cubrir todo lo que recorrió:

```python
def bullet_box(shot, image, travel=0.0):
    """Zona de la bala; ``travel`` alarga la caja hacia atrás para cubrir todo
    el recorrido del fotograma y que una bala rápida no atraviese al enemigo."""
    if travel >= 0:  # baja: el recorrido queda por encima
        return Rect(shot["x"], shot["y"] - travel, image.width, image.height + travel)
    return Rect(shot["x"], shot["y"], image.width, image.height - travel)
```

**Disparos enemigos.** `move_formation` suma el tiempo y, cuando toca, dispara
el enemigo más bajo de cada columna, por turnos:

```python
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
```

**Mover y comprobar todas las balas.** Ojo a un detalle importante: en lugar de
borrar elementos de una lista **mientras la recorres** (eso da errores difíciles
de ver), se crea una lista nueva con las balas que siguen en pantalla.

```python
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
    enemy_bullets = []
    player["x"] = (WIDTH - images["player"].width) / 2
    player["invulnerable"], player["blink"] = 1.0, 0.0
    if lives == 0:
        finish(victory=False)
```

**Invulnerabilidad.** Tras un impacto la nave es invulnerable un segundo y
parpadea. `move_player` descuenta ese tiempo:

```python
def move_player(dt):
    global bullet
    axis = px.keyboard.is_down("right", "d") - px.keyboard.is_down("left", "a")
    max_x = WIDTH - images["player"].width
    player["x"] = min(max(player["x"] + axis * PLAYER_SPEED * dt, 0), max_x)
    if player["invulnerable"] > 0:
        player["invulnerable"] = max(0.0, player["invulnerable"] - dt)
        player["blink"] += dt
    if bullet is None and px.keyboard.is_down("space"):
        bullet = {"x": player["x"] + 14, "y": player["y"] - images["bullet_player"].height}
```

`update` y `draw` comprueban además que la partida siga en juego, pintan las
estrellas, las vidas, el parpadeo y las balas enemigas:

```python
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
        centered(f"Vidas: {lives}", 255, white)
        if result_time >= RESULT_DELAY:
            centered("Pulsa Espacio para reiniciar", 330, yellow)


def draw_play():
    px.graphics.set_color(0.35, 0.4, 0.55)
    for x, y, size in STARS:
        px.graphics.rectangle("fill", x, y, size, size)

    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Puntos: {score}", 16, 10)
    for i in range(lives):  # una nave por vida, pegadas a la derecha
        px.graphics.draw(images["player"], WIDTH - 38 - 26 * i, 14, scale_x=0.7)

    for enemy in enemies:
        px.graphics.draw(enemy["image"], enemy["x"], enemy["y"])
    blinking = player["invulnerable"] > 0 and int(player["blink"] * 10) % 2
    if not blinking:
        px.graphics.draw(images["player"], player["x"], player["y"])
    if bullet is not None:
        px.graphics.draw(images["bullet_player"], bullet["x"], bullet["y"])
    for shot in enemy_bullets:
        px.graphics.draw(images["bullet_enemy"], shot["x"], shot["y"])
```

**Arrancar el juego.** En el archivo final, `px.run` va dentro de un `if`:

```python
if __name__ == "__main__":
```

Así el juego arranca al ejecutar el archivo, pero las pruebas automáticas
pueden importarlo sin abrir la ventana. Para tus propios juegos es opcional.

## Paso 9 · Sonido

Copia también la carpeta `games/invaders/sounds/` dentro de la tuya. Tiene tres
efectos originales (`shoot.wav`, `explosion.wav` y `hit.wav`) creados por
`generate_sounds.py`, un script que puedes leer para ver cómo se fabrica un
sonido con números.

Los sonidos se cargan en `load()`, igual que las imágenes, con
`px.audio.new_source`. Añade esto al final de tu `load()` (y `sounds` a su
línea `global`):

```python
    sounds = {
        name: px.audio.new_source(f"sounds/{name}.wav")
        for name in ("shoot", "explosion", "hit")
    }
```

Después, una línea en cada sitio donde pasa algo:

```python
        sounds["shoot"].play()
```

va en `move_player`, justo después de crear la bala;

```python
            sounds["explosion"].play()
```

en `check_player_bullet`, después de sumar los puntos; y

```python
    sounds["hit"].play()
```

en `hit_player`, después de `lives -= 1`.

`play()` reproduce el sonido desde el principio; si ya estaba sonando, vuelve a
empezar. Si el ordenador no tiene salida de audio, PyPex sigue funcionando en
silencio: no hace falta comprobar nada.

Para tus propios juegos, la música de fondo es un sonido que se repite:

```python
# Ejemplo aparte: no forma parte de Invasores.
musica = px.audio.new_source("sounds/musica.ogg")
musica.set_looping(True)
musica.play()
```

## Paso 10 · Guardar el récord

Hasta ahora los puntos se pierden al cerrar el juego. `px.save` (desde
PyPex 0.7) guarda datos que duran entre partidas: aquí, la mejor puntuación.

**Dos variables nuevas**, junto a `state`:

```python
record = 0  # la mejor puntuación, guardada entre partidas
new_record = False
```

**Leer el récord.** `px.save.read("record", 0)` devuelve lo guardado con el
nombre `"record"`, o `0` si todavía no hay nada. Si alguien estropea el
archivo, `read` da un `ValueError`; el juego lo trata como si no hubiera
récord, porque es mejor empezar de cero que no poder jugar. Y si el archivo
contiene otra cosa que un número entero, también se empieza de cero:

```python
def load_record():
    """El récord guardado; 0 si no hay o si el archivo está dañado."""
    try:
        saved = px.save.read("record", 0)
    except ValueError:  # archivo dañado: mejor empezar de cero que no poder jugar
        return 0
    return saved if isinstance(saved, int) and saved >= 0 else 0
```

Llámala al principio de `load()`, y añade `record` a su línea `global`:

```python
    record = load_record()
```

**Guardarlo.** El mejor momento es al terminar la partida, en `finish`: si el
juego se cierra de golpe después, el récord ya está a salvo.
`px.save.write("record", record)` lo escribe entero o no lo escribe, nunca a
medias:

```python
def finish(victory):
    global state, won, result_time, record, new_record
    state, won, result_time = "result", victory, 0.0
    new_record = score > record
    if new_record:
        record = score
        px.save.write("record", record)  # al terminar, no al cerrar: así no se pierde
```

**Mostrarlo.** En la portada, si ya hay récord:

```python
        if record:
            centered(f"Récord: {record}", 395, white)
```

en el resultado, debajo de `Vidas`, con un aviso si se acaba de superar:

```python
        if new_record:
            centered("¡Nuevo récord!", 175, yellow)
        else:
            centered(f"Récord: {record}", 295, white)
```

y arriba, en el centro, mientras se juega; `max` hace que suba en cuanto
los puntos lo superan, sin esperar al final:

```python
    centered(f"Récord: {max(record, score)}", 10, (1, 1, 1))
```

Esta última va en `draw_play`, justo después de escribir los puntos.

¿Dónde queda el archivo? En una carpeta con el nombre del juego (el título de
`px.run`): en Linux, `~/.local/share/Invasores de PyPex/record`; en Windows,
`%APPDATA%\Invasores de PyPex\record`. Es un archivo de texto: ábrelo y verás
el número. Con `pypex run --headless` se usa una carpeta temporal, para que
las pruebas no toquen tu récord.

¡Listo! Ahora tu juego hace lo mismo que `games/invaders/main.py`. Ejecútalo
con `python games/invaders/main.py` y compara. El juego terminado tiene,
además:

- **Mando** (palanca o cruceta y `A`): está en `gamepadpressed`, `gamepad_axis`
  y `gamepad_fire`, y se explica en la
  [referencia de `px.gamepad`](../referencia-api.md#pxgamepad).
- **Pausa.** `Escape` ya no cierra la partida: pone `state` en `"pause"`. Como
  `update` solo mueve cosas en `"play"`, todo se queda quieto sin hacer nada
  más. `draw_pause` oscurece la pantalla y recuerda los controles.
- **Tabla de controles.** `CONTROLS` es una lista de filas (acción, teclado,
  mando) y `draw_controls(y)` la dibuja en la portada y en la pausa.

## ¿Y ahora qué?

- Cambia constantes (`PLAYER_SPEED`, `ENEMY_ROWS`, `MAX_ENEMY_BULLETS`) y mira el
  efecto.
- Añade una fila de enemigos con otra imagen.
- Guarda algo más con `px.save`: las tres mejores puntuaciones en una lista,
  o el volumen elegido. Mira la [referencia de `px.save`](../referencia-api.md#pxsave).
- Consulta la [referencia de la API](../referencia-api.md) para ver todo lo que
  ofrece `px.graphics`.
- Sigue con el [tutorial de Brinco](brinco.md): niveles más anchos que la
  pantalla, gravedad, cámara y animaciones (PyPex 0.2). Después, el de
  [Fortín](fortin.md): ratón, caminos, partículas y botones (PyPex 0.3).
