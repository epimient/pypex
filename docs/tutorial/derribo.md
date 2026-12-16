# Tutorial: Derribo, un juego con física

En este tutorial construirás **Derribo**: tensas una honda con el ratón,
lanzas piedras contra torres de cajas y rompes las dianas verdes. Las cajas
caen, giran y se apilan solas, porque la física la hace
[pymunk](https://www.pymunk.org), una biblioteca de física 2D. Cada paso es un
programa completo que puedes ejecutar y añade **una idea nueva**. Al terminar
tendrás el juego de [`games/demolition/main.py`](../../games/demolition/main.py).

Conviene haber hecho antes el [tutorial de Invasores](README.md): aquí se dan
por sabidos `load`, `update(dt)`, `draw`, las imágenes, el texto y la variable
`state` para las pantallas. La guía [Física con pymunk](../fisica.md) resume
lo que se usa aquí. Lo nuevo es:

| Paso | Idea nueva | De pymunk o PyPex |
| --- | --- | --- |
| 1 | Un mundo con gravedad y cajas que caen y giran | `pymunk.Space`, `Body`, `Poly`, `space.step`; `px.graphics.draw(..., angle=)` |
| 2 | Una torre escrita como texto | `pymunk.Circle`, `iterations`, `sleep_time_threshold` |
| 3 | Una honda que se tensa con el ratón | `mousepressed`, `mousereleased`, `px.mouse.get_position`, `body.velocity` |
| 4 | Dianas que se rompen con un golpe fuerte | `collision_type`, `space.on_collision`, `arbiter.total_impulse` |
| 5 | Niveles, piedras, pantallas y récord | `px.save` |
| 6 | Repartir el juego | `pypex export` |

Los programas de los pasos 1 a 4 están en
[`examples/tutorial_derribo/`](../../examples/tutorial_derribo/); el paso 5
muestra las partes del juego final.

## Antes de empezar

Con el entorno activado (`source .venv/bin/activate`, como en el primer
tutorial), instala PyPex con el extra de física:

```bash
pip install "pypex-engine[physics]"
```

Crea una carpeta para tu juego y copia dentro la carpeta `assets/` de
`examples/tutorial_derribo/`: una caja, una diana y una piedra. Los pasos del
repositorio también se pueden ejecutar directamente:

```bash
python examples/tutorial_derribo/paso1_mundo.py
```

## Paso 1 · Un mundo con gravedad

En pymunk todo vive en un **espacio** (`pymunk.Space`): los cuerpos, sus
formas y la gravedad. Se crea una vez, arriba del programa:

```python
STEP = 1 / 120  # paso fijo de la física

space = pymunk.Space()
space.gravity = (0, 900)  # píxeles por segundo²; y positiva es hacia abajo
pending = 0.0  # tiempo aún sin simular
boxes = []
```

pymunk trabaja en las unidades que le des. Con píxeles y la gravedad hacia
abajo, sus coordenadas son las mismas que las de `px.graphics`: `(0, 0)` es
la esquina de arriba a la izquierda y la `y` crece hacia abajo.

Cada objeto tiene dos partes: un **cuerpo** (`pymunk.Body`), que tiene
posición, velocidad y ángulo, y una o varias **formas**, que dicen cómo choca.
Una caja es un cuerpo con una forma cuadrada:

```python
def add_box(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Poly.create_box(body, (CELL, CELL))
    shape.mass, shape.friction = 1, 0.8
    space.add(body, shape)
    boxes.append(body)
```

`mass` es lo que pesa y `friction` cuánto se agarra a lo que toca (0, hielo;
1, goma). La posición de un cuerpo es su **centro**.

El suelo no se mueve: es un segmento pegado a `space.static_body`, el cuerpo
fijo que trae cada espacio. Se crea en `load` junto a las primeras cajas:

```python
    floor = pymunk.Segment(space.static_body, (-200, GROUND), (WIDTH + 200, GROUND), 2)
    floor.friction = 1.0
    space.add(floor)
    add_box(700, 100)
    add_box(715, 20)
    add_box(690, -60)
```

El mundo avanza con `space.step(segundos)`. Si le pasas el `dt` de cada
fotograma, que cambia un poco cada vez, la simulación se vuelve inestable y
las pilas tiemblan. Lo correcto es avanzar siempre con el **mismo paso**
(1/120 s) y guardar el tiempo que sobra para el siguiente fotograma:

```python
def update(dt):
    global pending
    pending += dt
    while pending >= STEP:  # pasos fijos: estable y siempre igual
        space.step(STEP)
        pending -= STEP
```

Para dibujar, cada caja se gira como su cuerpo. `px.graphics.draw` gira con
`angle` (en radianes, igual que pymunk) alrededor del punto `origin_x`,
`origin_y` de la imagen; con el centro de la imagen, la caja queda justo
donde está su cuerpo:

```python
def draw_body(image, body, size):
    """Dibuja una imagen centrada en el cuerpo y girada como él."""
    x, y = body.position
    px.graphics.draw(image, x, y, angle=body.angle, origin_x=size / 2, origin_y=size / 2)
```

Ejecuta el paso: tres cajas caen, chocan, giran y se quedan quietas. Cada
clic suelta otra donde esté el ratón.

## Paso 2 · Una torre escrita como texto

Como los niveles de Brinco, una torre de Derribo es texto: **un carácter por
casilla** de 40×40. `#` es una caja, `o` una diana y `.` nada:

```python
LEVEL = """
...o.o...
...###...
..o###o..
..#####..
.#######.
"""
```

`build` recorre el texto y coloca cada pieza en su casilla, con la última
fila apoyada en el suelo y la torre pegada a la derecha:

```python
def build(text):
    """Coloca las cajas (#) y dianas (o) de un nivel; la última fila toca el suelo."""
    rows = text.strip("\n").splitlines()
    left = WIDTH - 80 - len(rows[0]) * CELL
    for row, line in enumerate(rows):
        for column, char in enumerate(line):
            x = left + column * CELL + CELL / 2
            y = GROUND - (len(rows) - row) * CELL + CELL / 2
            if char == "#":
                add_box(x, y)
            elif char == "o":
                add_target(x, y)
```

Una diana es como una caja, pero con forma de círculo (`pymunk.Circle`) y más
ligera. Se guarda la forma y no el cuerpo, porque en el paso 4 hará falta:

```python
def add_target(x, y):
    body = pymunk.Body()
    body.position = (x, y)
    shape = pymunk.Circle(body, 18)
    shape.mass, shape.friction = 0.5, 0.8
    space.add(body, shape)
    targets.append(shape)
```

Una pila de dieciocho cajas pone a prueba la física: con los valores por
defecto, las cajas tiemblan y la torre se desmorona sola. Dos ajustes del
espacio lo arreglan:

```python
space.iterations = 30  # más precisión: las pilas de cajas no tiemblan
space.sleep_time_threshold = 0.5  # lo que está quieto medio segundo se duerme
```

`iterations` es cuántas veces por paso corrige pymunk los choques: más es más
preciso y algo más lento. Un cuerpo **dormido** no se simula hasta que algo lo
toca, y entonces despierta: la torre se queda quieta hasta que llega la
piedra.

## Paso 3 · La honda

La piedra espera en `SLING`. Mientras se mantiene pulsado el ratón, la honda
se tensa hacia él, como mucho `MAX_PULL` píxeles:

```python
SLING = (160, 380)  # donde espera la piedra
MAX_PULL = 110  # cuánto se puede tensar la honda, en píxeles
POWER = 8  # velocidad por píxel tensado
```

```python
def pull():
    """Hacia dónde está tensada la honda: el ratón, a MAX_PULL como mucho."""
    mx, my = px.mouse.get_position()
    dx, dy = mx - SLING[0], my - SLING[1]
    length = (dx * dx + dy * dy) ** 0.5
    if length > MAX_PULL:
        dx, dy = dx * MAX_PULL / length, dy * MAX_PULL / length
    return dx, dy
```

Al pulsar empieza a tensarse; al soltar, se lanza. Un clic sin arrastrar no
dispara:

```python
def mousepressed(x, y, button):
    global pulling
    if button == 1 and ball is None:
        pulling = True


def mousereleased(x, y, button):
    global pulling
    if button == 1 and pulling:
        pulling = False
        dx, dy = pull()
        if dx * dx + dy * dy > 15 * 15:  # un clic sin tensar no dispara
            launch(dx, dy)
```

Lanzar es crear un cuerpo con **velocidad**: hacia el lado contrario del
que se tensó y más rápido cuanto más se tensó. A partir de ahí, la gravedad y
los choques son cosa de pymunk:

```python
def launch(dx, dy):
    global ball, still
    ball = pymunk.Body()
    ball.position = (SLING[0] + dx, SLING[1] + dy)
    ball.velocity = (-dx * POWER, -dy * POWER)  # sale hacia el lado contrario
    shape = pymunk.Circle(ball, 14)
    shape.mass, shape.friction, shape.elasticity = 2, 0.8, 0.3
    space.add(ball, shape)
    still = 0.0
```

`elasticity` es cuánto rebota (0, nada; 1, sin perder fuerza). Cuando la
piedra lleva un segundo casi parada, o sale de la pantalla, se quita del
espacio con todas sus formas y la honda queda libre otra vez:

```python
    if ball is not None:
        still = still + dt if ball.velocity.length < 15 else 0.0
        if still > 1 or ball.position.x > WIDTH + 100 or ball.position.y > HEIGHT + 100:
            space.remove(ball, *ball.shapes)
            ball = None
```

Para apuntar, `draw_aim` dibuja puntos donde estará la piedra cada 0,08 s.
Es la fórmula de un tiro parabólico: posición más velocidad por tiempo, más
la mitad de la gravedad (900 / 2 = 450) por el tiempo al cuadrado:

```python
        for i in range(1, 12):
            t = i * 0.08
            px.graphics.circle("fill", x - dx * POWER * t, y - dy * POWER * t + 450 * t * t, 3)
```

## Paso 4 · Dianas que se rompen

Una diana se rompe si recibe un **golpe fuerte**: de la piedra, de una caja
que le cae encima o del suelo al caer de lo alto. pymunk mide cada choque con
su **impulso**, y avisa de los choques a una función del juego. Primero se
marca cada diana con un `collision_type`, un número que elige el juego:

```python
TARGET = 1  # collision_type de las dianas
BREAK = 60  # impulso que rompe una diana
```

```python
    shape.collision_type = TARGET
```

Después se pide a pymunk que avise, tras resolver cada choque, de los que
tocan una forma de tipo `TARGET`. Se hace una vez, al crear el espacio:

```python
    space.on_collision(TARGET, post_solve=hit)
```

`hit` recibe un `arbiter`, que describe el choque: `arbiter.shapes` son las
dos formas y `arbiter.total_impulse`, el impulso. Una diana apoyada sobre una
caja recibe unos 4 en cada paso; un golpe de la piedra, cientos. Con 60 se
rompe solo lo que debe:

```python
def hit(arbiter, space, data):
    """pymunk avisa tras cada choque de una diana: si fue fuerte, se rompe."""
    if arbiter.total_impulse.length > BREAK:
        broken.update(shape for shape in arbiter.shapes if shape.collision_type == TARGET)
```

`hit` no quita la diana: pymunk no deja cambiar el espacio mientras calcula
un paso. La anota en `broken`, y `update` la quita al terminar los pasos.
También se rompe la que se cae de la pantalla:

```python
    for shape in targets:
        if shape.body.position.y > HEIGHT + 100:  # se cayó de la pantalla
            broken.add(shape)
    for shape in broken:
        space.remove(shape.body, shape)
        targets.remove(shape)
        score += 100
    broken.clear()
```

Ejecuta el paso y derriba la torre: cada diana rota suma 100 puntos.

## Paso 5 · Niveles, piedras y pantallas

El juego final tiene tres torres en `LEVELS`, cuatro piedras por nivel
(`SHOTS`) y las pantallas de inicio, nivel superado, derrota y victoria, con
la variable `state` como en Invasores. Lo nuevo con física es **empezar un
nivel con un espacio limpio**: lo más sencillo es crear uno nuevo, con su
suelo y su aviso de choques:

```python
def new_space():
    """Un mundo vacío con gravedad, suelo y el aviso de choques de las dianas."""
    global space, pending
    space = pymunk.Space()
```

```python
def start_level(number):
    global level, shots, ball, pulling, state
    level, shots, ball, pulling, state = number, SHOTS, None, False, "play"
    boxes.clear()
    targets.clear()
    broken.clear()
    new_space()
    build(LEVELS[number])
```

Al final de `update` se mira cómo va el nivel. Sin dianas, se gana, con un
premio por cada piedra que sobra; sin piedras y con la última ya parada, se
pierde:

```python
    if not targets:
        score += 50 * shots  # premio por cada piedra que sobra
        state = "won" if level == len(LEVELS) - 1 else "cleared"
        if state == "won":
            finish()
    elif shots == 0 and ball is None:
        state = "lost"
        finish()
```

`finish` guarda el récord con `px.save`, como en el
[paso 10 de Invasores](README.md#paso-10--guardar-el-récord). Un clic en
cualquier pantalla que no sea la partida llama a `advance`, que empieza,
pasa al nivel siguiente o vuelve a empezar; `R` repite el nivel.

Ejecuta el juego completo:

```bash
python games/demolition/main.py
```

## Paso 6 · Repartir el juego

`pypex export` reconoce pymunk: el juego exportado se abre sin Python y lleva
los avisos de licencia de pymunk, Chipmunk2D, cffi y libffi en `LICENCIAS/` y
`AVISOS.txt`.

```bash
pip install "pypex-engine[export,physics]"
pypex export games/demolition
```

La guía [Publica tu juego](../publica-tu-juego.md) explica cómo subirlo a
itch.io.

## ¿Y ahora qué?

- **Tus torres.** Añade textos a `LEVELS`: más altas, con huecos o con
  dianas escondidas.
- **Otros materiales.** Una caja de piedra (`mass` 4) que cuesta mover, o una
  de hielo (`friction` 0,1) que resbala.
- **Más efecto.** Una explosión de partículas
  (`px.graphics.new_particle_system`) al quitar cada diana rota.
- **Mira el sonido y el mando del juego final.** `games/demolition/main.py`
  suena al lanzar, al romper una diana y al superar el nivel, y la piedra
  hace ruido al chocar gracias a un segundo aviso de pymunk
  (`space.on_collision(BALL, begin=knock)`). Con mando, `stick()` lee la
  palanca izquierda, `pull()` la usa para tensar la honda y
  `gamepadpressed` lanza con `A`.
- **Bisagras y cuerdas.** `pymunk.constraints` une cuerpos: un puente
  colgante o una bola de demolición.
