# Tutorial: Luciérnaga, un pinball

En este tutorial construirás **Luciérnaga**, un pinball en un jardín de noche:
la bola es una luciérnaga, las palas son hojas, los rebotadores son setas y las
dianas, flores que se abren. La física la hace `px.physics`. Cada paso es un
programa completo que puedes ejecutar, y al terminar tendrás el juego de
[`games/pinball/main.py`](../../games/pinball/main.py).

Conviene haber hecho antes el [tutorial de Invasores](README.md): aquí se dan
por sabidos `load`, `update(dt)`, `draw`, las imágenes y el texto. La guía
[Física](../fisica.md) resume todo `px.physics`.

| Paso | Idea nueva | De PyPex |
| --- | --- | --- |
| 1 | Una mesa de líneas, la bola y el lanzamiento | `new_world`, `new_edge`, `new_body`, `new_circle` |
| 2 | Palas que golpean | cuerpos `"kinematic"`, `set_angular_velocity`, `new_polygon` |
| 3 | Saber qué choca: rebotes y puntos | `set_callbacks`, `data` |
| 4 | Flores, un molinillo y varias bolas | `new_revolute_joint` |
| 5 | Luces, sonido con lado, rescate y récord | `color=`, modo `"add"`, `set_pan`, `px.save` |
| 6 | Repartir el juego | `pypex export` |

Los programas de los pasos 1 a 4 están en
[`examples/tutorial_luciernaga/`](../../examples/tutorial_luciernaga/); el
paso 5 muestra las partes que añade el juego final.

## Antes de empezar

Necesitas PyPex 0.11 o posterior, con el extra de física:

```bash
pip install "pypex-engine[physics]"
```

Crea una carpeta para tu juego y copia dentro la carpeta `assets/` de
`examples/tutorial_luciernaga/`. Los pasos del repositorio también se pueden
ejecutar directamente:

```bash
python examples/tutorial_luciernaga/paso1_mesa.py
```

## Paso 1 · La mesa y el lanzamiento

La mesa son líneas. Cada pared es una lista de puntos que se unen en orden, y
el arco de arriba, media vuelta de puntos calculados con seno y coseno:

```python
ARCH = [(270 + 250 * math.cos(math.radians(a)), 270 + 250 * math.sin(math.radians(a))) for a in range(180, 361, 6)]
WALLS = [  # cada pared es una línea quebrada
    [(20, 730), *ARCH, (520, 730)],
    [(478, 200), (478, 730)],
    [(60, 500), (60, 560), (168, 619)],  # las guías acaban a ras de las hojas: sin escalón
    [(438, 500), (438, 560), (330, 619)],
]
```

La segunda es el carril de lanzamiento, a la derecha. Las dos últimas son las
guías que llevan la bola hacia las palas.

Todo lo que choca vive en un **mundo**. `new_edge` añade una línea fija;
`zip(wall, wall[1:])` recorre cada punto con el siguiente:

```python
    world = px.physics.new_world(gravity_y=700)
    for wall in WALLS:
        for (x1, y1), (x2, y2) in zip(wall, wall[1:]):
            px.physics.new_edge(world, x1, y1, x2, y2, friction=0.3, restitution=0.8)
    px.physics.new_edge(world, LANE, START[1] + RADIUS, 520, START[1] + RADIUS, restitution=0)
```

La última línea es el resorte donde espera la bola. `restitution` es el
rebote: 0 en el resorte, para que se quede quieta.

La bola es un **cuerpo** (dónde está y cómo se mueve) con una **forma** (con
qué choca):

```python
def new_fly(x, y):
    body = px.physics.new_body(world, x, y)
    px.physics.new_circle(body, RADIUS, friction=0.3, restitution=0.5)
    flies.append(body)
    return body
```

Se guarda en una lista porque más adelante habrá varias a la vez.

Para lanzar, `Espacio` carga mientras lo mantienes y suelta al dejarlo:

```python
    waiting = [body for body in flies if in_lane(body)]
    if waiting and px.keyboard.is_down("space"):
        charge = min(1.0, charge + dt / CHARGE_TIME)
    elif waiting and charge > 0:
        for body in waiting:
            body.set_velocity(0, -MAX_LAUNCH * (0.45 + 0.55 * charge))
        charge = 0.0
    else:
        charge = 0.0
```

En cada fotograma, `world.update(dt)` mueve el mundo. Un detalle propio del
pinball: la física avanza a pasos, y una bola que recorra más que su tamaño en
un paso puede saltarse una pared. Por eso tiene un límite:

```python
def limit_speed(body):
    vx, vy = body.get_velocity()
    speed = math.hypot(vx, vy)
    if speed > MAX_SPEED:
        body.set_velocity(vx * MAX_SPEED / speed, vy * MAX_SPEED / speed)
```

`math.hypot` da el largo de la flecha `(vx, vy)`. PyPex no dibuja los cuerpos:
pones tú cada imagen donde está el suyo, con su giro:

```python
    for body in flies:
        centered(images["firefly"], *body.get_position(), angle=body.get_angle())
```

Ejecuta el paso: mantén `Espacio` y suelta. La luciérnaga sube por el carril,
da la vuelta al arco y cae entre las guías, porque aún no hay palas.

## Paso 2 · Las hojas

Una pala no cae ni se aparta cuando la golpean: se mueve como tú le digas. Eso
es un cuerpo `"kinematic"`. Su posición es el eje, y la forma se dibuja a
partir de él:

```python
def new_leaf(side):
    """Una pala: un cuerpo "kinematic" que gira alrededor de su eje."""
    x, y, rest, _ = LEAVES[side]
    out = 1 if side == "left" else -1
    body = px.physics.new_body(world, x, y, "kinematic")
    body.set_angle(rest)
    px.physics.new_circle(body, 10, restitution=0.4)
    px.physics.new_polygon(body, [(0, -10), (out * LEAF, -5), (out * (LEAF + 4), 0), (out * LEAF, 5), (0, 10)],
                           restitution=0.4)
    return body
```

`out` vale 1 o -1, y así la misma función hace las dos hojas, una hacia cada
lado. Un cuerpo puede tener varias formas: aquí, un círculo en el eje y un
polígono.

Para que la pala **golpee** hay que darle velocidad de giro. Si la movieras de
golpe con `set_angle`, aparecería arriba sin empujar a nadie:

```python
def move_leaves(dt):
    """Cada hoja gira hacia su sitio, sin pasarse, a LEAF_SPEED como mucho."""
    for side, body in leaves.items():
        _, _, rest, up = LEAVES[side]
        left = (up if px.keyboard.is_down(*KEYS[side]) else rest) - body.get_angle()
        speed = max(-LEAF_SPEED, min(LEAF_SPEED, left / dt)) if dt > 0 and abs(left) > 0.005 else 0
        body.set_angular_velocity(speed)
```

`left` es lo que falta por girar. `left / dt` es la velocidad que llegaría
justo en este fotograma, así que la hoja frena en su sitio en lugar de pasarse.

Ejecuta el paso y juega con las flechas o `A` y `D`. Cerca de la punta la hoja
va más rápida, y la bola sale más fuerte.

## Paso 3 · Setas, zarzas y puntos

Para saber **qué** choca, cada forma lleva algo tuyo en `data`. Aquí, un par
con la clase y el número:

```python
    for i, (x, y) in enumerate(MUSHROOMS):
        fixed(x, y, MUSHROOM_RADIUS, ("mushroom", i))
    for i, (points, _) in enumerate(BRAMBLES):
        px.physics.new_polygon(px.physics.new_body(world, 0, 0, "static"), points, data=("bramble", i))
```

El mundo avisa de los choques a la función que le digas:

```python
    world.set_callbacks(begin=touch)
```

`touch` recibe las dos formas, en cualquier orden, así que mira de las dos
maneras:

```python
def touch(a, b):
    for shape, other in ((a, b), (b, a)):
        if other.data == "fly" and isinstance(shape.data, tuple):
            hit(shape.data, other.get_body())
```

La seta lanza la bola hacia fuera. La flecha que va del centro de la seta a la
bola, dividida por su largo, da la dirección; multiplicada por 560, la
velocidad:

```python
    if kind == "mushroom":
        cx, cy = MUSHROOMS[number]
        distance = math.hypot(x - cx, y - cy) or 1
        body.set_velocity((x - cx) / distance * 560, (y - cy) / distance * 560)
        score += 50
```

La zarza, el triángulo que hay sobre cada guía, empuja siempre hacia el mismo
lado, y solo si la tocas por la cara que mira a la mesa:

```python
        points, (nx, ny) = BRAMBLES[number]
        if (x - points[0][0]) * nx + (y - points[0][1]) * ny > 0:  # solo el lado que mira a la mesa
            vx, vy = body.get_velocity()
            body.set_velocity(vx + nx * 420, vy + ny * 420)
            score += 10
```

Esa suma de productos es positiva cuando la bola está del lado al que apunta
`(nx, ny)`. Al caer, `lose_ball` quita una de las tres luciérnagas, y `Enter`
empieza otra partida.

## Paso 4 · Flores, molinillo y más luciérnagas

Cada flor cuenta una sola vez, hasta que se abren todas:

```python
    elif kind == "flower" and not bloomed[number]:
        bloomed[number] = True
        score += 100
        if all(bloomed):
            garden_complete()
```

El premio es otra luciérnaga en la mesa. Como la bola ya estaba en una lista,
no hay que cambiar nada más. Se puede crear un cuerpo dentro de un aviso de
choque sin problema:

```python
def garden_complete():
    """Todas las flores abiertas: premio y otra luciérnaga."""
    global score
    score += 1000
    bloomed[:] = [False] * len(FLOWERS)
    if len(flies) < MAX_FLYING:
        new_fly(249, 150).set_velocity(random.choice((-120, 120)), 0)
```

El molinillo es un cuerpo normal, de los que caen, con dos formas en cruz. Lo
que lo sujeta es una **bisagra** con el mundo: no puede moverse de ese punto,
pero sí girar cuando lo golpean:

```python
    mill = px.physics.new_body(world, *MILL)
    px.physics.new_rectangle(mill, 60, 7, density=0.3)
    px.physics.new_rectangle(mill, 7, 60, density=0.3)
    px.physics.new_revolute_joint(world, mill, *MILL)
```

Para que no gire para siempre, pierde un poco de velocidad cada vez:

```python
    mill.set_angular_velocity(mill.get_angular_velocity() * max(0.0, 1 - 0.8 * dt))  # se va frenando
```

Se dibuja moviendo y girando el papel en lugar de la figura: `push` guarda la
cámara, `pop` la devuelve.

```python
    px.graphics.push()
    px.graphics.translate(*MILL)
    px.graphics.rotate(mill.get_angle())
    px.graphics.rectangle("fill", -30, -3.5, 60, 7)
    px.graphics.rectangle("fill", -3.5, -30, 7, 60)
    px.graphics.pop()
```

Ejecuta el paso: ya es un pinball completo.

## Paso 5 · Del tutorial al juego

[`games/pinball/main.py`](../../games/pinball/main.py) añade lo que le da
vida. Estas son las piezas.

**Luces.** Hay una sola imagen, un halo blanco. `color` la tiñe, y el modo
`"add"` la suma a lo que hay debajo, como la luz de verdad:

```python
def light(x, y, size, color):
    """Un halo de luz de ``size`` píxeles; la imagen es blanca y ``color`` la tiñe."""
    centered(images["light"], x, y, scale_x=size / images["light"].width, color=color)
```

```python
    px.graphics.set_blend_mode("add")
```

```python
        light(*fly["body"].get_position(), 240, (0.6, 0.6, 0.25))
```

Al golpear una seta, `glow` guarda un cuarto de segundo, que `update` va
gastando. Mientras dura, el halo es más grande y más claro.

**Sonido con lado.** Cada sonido viene de donde ocurre, con `set_pan` de -1
(izquierda) a 1 (derecha):

```python
def play(name, x):
    """Suena a la izquierda o a la derecha, según dónde ocurre."""
    sounds[name].set_pan(max(-0.8, min(0.8, (x / TABLE - 0.5) * 1.6)))
    sounds[name].play()
```

**Rescate.** Perder la bola nada más lanzarla es injusto. Durante 8 segundos
la caída no cuenta, pero solo una vez por luciérnaga. Sin ese límite, quien no
toca nada no pierde nunca:

```python
    if rescue > 0:
        rescue, rescued = 0.0, True
        say("¡Rescatada!")
        new_fly(*START)
        return
```

**Atascos.** En una mesa con tantas piezas, una bola puede acabar parada en
equilibrio. Si lleva dos segundos quieta, un soplo de viento la mueve:

```python
    if fly["still"] > 2:  # posada en un sitio raro: un soplo de viento
        fly["still"] = 0.0
        body.set_velocity(random.uniform(-150, 150), -220)
```

**Teclado, ratón y mando.** Desde 0.13, el juego final asocia una acción a
cada hoja en `load()`. Los pasos anteriores siguen usando teclas directas
para que también funcionen con la 0.12:

```python
    px.input.bind("hoja_izquierda", "left", "a", "mouse:1", "pad:leftshoulder", "pad:dpleft", "pad:x")
    px.input.bind("hoja_derecha", "right", "d", "mouse:2", "pad:rightshoulder", "pad:dpright", "pad:b")
```

`px.input.is_down("hoja_izquierda")` responde mientras se mantenga cualquiera
de sus controles; `actionpressed` avisa una sola vez al pulsarla.

**Récord.** Se guarda al acabar, en la carpeta del usuario:

```python
    if score > record:
        record, new_record = score, True
        px.save.write("record", record)
```

Pruébalo desde la raíz del repositorio:

```bash
python games/pinball/main.py
```

## Paso 6 · Repartir el juego

`pypex export` incluye la física y sus avisos de licencia:

```bash
pip install "pypex-engine[export,physics]"
pypex export games/pinball
```

La guía [Publica tu juego](../publica-tu-juego.md) explica cómo subirlo a
itch.io.

## ¿Y ahora qué?

- **Tu mesa.** Cambia de sitio las setas y las flores, o añade paredes a
  `WALLS`. Con `px.physics.debug_draw(world)` al final de `draw` ves lo que
  choca de verdad.
- **Un farol.** Cuelga una lámpara con `px.physics.new_rope_joint` y dale
  puntos al tocarla.
- **Un túnel.** Una forma con `sensor=True` avisa sin empujar: úsala para
  llevar la bola a otro sitio con `set_position`.
- **Más difícil.** Sube `gravity_y` o acorta `LEAF`.
