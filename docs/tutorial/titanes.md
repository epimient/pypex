# Tutorial: Noche de titanes, un juego de lucha

En este tutorial construirás **Noche de titanes**: robots de chatarra que se
pelean sobre unas plataformas. Cada golpe sube el porcentaje del rival y,
cuanto más alto, más lejos sale volando; quien sale de la pantalla pierde una
vida. Se juega contra la máquina o entre dos, y cada titán tiene un poder.
Cada paso es un programa completo que puedes ejecutar y añade **una idea
nueva**. Al terminar tendrás el juego de
[`games/robots/main.py`](../../games/robots/main.py).

Conviene haber hecho antes el [tutorial de Invasores](README.md) y el de
[Brinco](brinco.md): aquí se dan por sabidos `load`, `update(dt)`, `draw`,
las imágenes, `keypressed`, la gravedad y los choques con `px.Rect`. Lo nuevo
es:

| Paso | Idea nueva | De PyPex o de Python |
| --- | --- | --- |
| 1 | Correr, saltar dos veces y plataformas finas que se atraviesan | `px.Rect.overlaps`, `px.graphics.draw(..., origin_x=, origin_y=)` |
| 2 | Golpes con tiempos, porcentaje de daño y retroceso | `math.cos`, `math.sin`, `px.graphics.new_quad` |
| 3 | Vidas, zona de expulsión y un ganador | `state` para las pantallas |
| 4 | Un rival que maneja la máquina | `random`, un «cerebro» que imita al teclado |
| 5 | Cuatro titanes con estadísticas y un poder cada uno | datos en diccionarios, recarga |
| 6 | Que los golpes se sientan | `push`, `translate`, `set_blend_mode("add")`, `scale_x`, partículas |
| 7 | Menús, elegir robot, objetos, sonido y mando | `px.gamepad`, `gamepadpressed` |
| 8 | Repartir el juego | `pypex export` |

Los programas de los pasos 1 a 5 están en
[`examples/tutorial_titanes/`](../../examples/tutorial_titanes/); los pasos
6 y 7 muestran partes del juego final.

## Antes de empezar

Con el entorno activado (`source .venv/bin/activate`, como en el primer
tutorial), crea una carpeta para tu juego y copia dentro la carpeta `assets/`
de `examples/tutorial_titanes/`: los cuatro robots, cada uno en una tira de
cinco dibujos de 32×32. Los pasos del repositorio también se pueden ejecutar
directamente:

```bash
python examples/tutorial_titanes/paso1_moverse.py
```

## Paso 1 · Correr, saltar y pisar plataformas

El escenario es una plataforma **maciza** abajo y tres **finas** encima. Las
finas se pisan desde arriba, se atraviesan al saltar desde abajo y se puede
bajar de ellas con `S`:

```python
FLOOR = px.Rect(130, 270, 380, 26)   # plataforma principal, maciza
LEDGES = [px.Rect(180, 205, 90, 6), px.Rect(370, 205, 90, 6), px.Rect(275, 145, 90, 6)]
```

El juego se piensa en 640×360 y se ve al doble, nítido:

```python
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
```

El robot es un diccionario con su caja de choque (más estrecha que el
dibujo), su velocidad y si está en el suelo. `jumps` cuenta los saltos que le
quedan en el aire:

```python
    robot = {"rect": px.Rect(230, 40, 18, 28), "vx": 0.0, "vy": 0.0, "on_ground": False,
             "jumps": 1, "drop": 0.0, "facing": 1}
```

### Saltar dos veces

En el suelo, el salto es completo; en el aire, si queda alguno, es algo más
flojo. Al aterrizar se recupera (`land`, más abajo):

```python
def jump(robot):
    if robot["on_ground"]:
        robot["vy"] = -JUMP
    elif robot["jumps"] > 0:
        robot["jumps"] -= 1
        robot["vy"] = -JUMP * 0.9
    else:
        return
    robot["on_ground"] = False
```

### Moverse en el suelo y en el aire

En el suelo, el robot va justo a la velocidad que pides. En el aire solo
puede **cambiarla poco a poco** (`AIR_CONTROL`), así un salto tiene peso:

```python
    direction = axis()
    if robot["on_ground"]:
        robot["vx"] = direction * RUN
        if px.keyboard.is_down(KEYS["down"]) and any(standing_on(robot, ledge) for ledge in LEDGES):
            robot["drop"] = DROP
    else:
        change = direction * RUN - robot["vx"]
        robot["vx"] += max(-AIR_CONTROL * dt, min(AIR_CONTROL * dt, change))
```

`axis` resta dos booleanos: `True - False` es 1, `False - True` es -1 y, si
pulsas las dos teclas o ninguna, 0.

```python
    return px.keyboard.is_down(KEYS["right"]) - px.keyboard.is_down(KEYS["left"])
```

### Chocar por partes

Como en Brinco, primero se mueve en horizontal y se corrige, y después en
vertical. Para saber si ha caído **desde arriba** se guarda dónde estaban
los pies antes de moverse:

```python
    previous_bottom, previous_top = rect.bottom, rect.top
    rect.y += robot["vy"] * dt
    robot["on_ground"] = False
    if rect.overlaps(FLOOR):
        if previous_bottom <= FLOOR.top + 0.5:
            land(robot, FLOOR)
        elif previous_top >= FLOOR.bottom - 0.5:
            rect.y = FLOOR.bottom
            robot["vy"] = 0.0
    elif robot["vy"] >= 0 and robot["drop"] == 0:
        for ledge in LEDGES:  # las finas solo se pisan desde arriba
            if previous_bottom <= ledge.top + 0.5 and rect.bottom >= ledge.top and rect.right > ledge.left and rect.left < ledge.right:
                land(robot, ledge)
```

Una plataforma fina solo para al robot si cae (`vy >= 0`), si sus pies
estaban encima justo antes y si no está bajando a propósito (`drop`, un
cuarto de segundo tras pulsar `S`).

### Dibujar desde los pies

Los dibujos de los robots tienen los pies en el centro de la fila de abajo.
Con `origin_x` y `origin_y` se dibujan desde ese punto, que es el centro de
abajo de la caja de choque; `flip_x` lo gira cuando mira a la izquierda:

```python
    px.graphics.draw(image, rect.x + rect.width / 2, rect.bottom, quad=quad,
                     flip_x=robot["facing"] < 0, origin_x=16, origin_y=32)
```

Ejecuta el paso 1: corre con `A` y `D`, salta dos veces con `W` y baja de las
plataformas finas con `S`.

## Paso 2 · Golpes y porcentaje de daño

Ahora hay dos robots, cada uno con sus teclas:

```python
PLAYERS = [
    {"image": "robot_tuerca.png", "start": 230,
     "keys": {"left": "a", "right": "d", "jump": "w", "down": "s", "light": "g", "strong": "h"}},
    {"image": "robot_voltio.png", "start": 410,
     "keys": {"left": "left", "right": "right", "jump": "up", "down": "down", "light": "k", "strong": "l"}},
]
```

### Un golpe tiene tiempos

Un golpe no acierta al instante: tiene **preparación** (`startup`), un momento
en que **golpea** (`active`) y una **recuperación** en la que no puedes hacer
nada. El golpe fuerte tarda más en salir, pero pega y empuja mucho más:

```python
ATTACKS = {
    "light": {"startup": 0.05, "active": 0.10, "recovery": 0.12, "damage": 4,
              "base": 100, "growth": 3.0, "width": 16, "height": 12, "angle": 35, "stop": 0.05},
    "strong": {"startup": 0.22, "active": 0.10, "recovery": 0.30, "damage": 12,
               "base": 180, "growth": 6.0, "width": 20, "height": 20, "angle": 40, "stop": 0.12},
}
```

Empezar un golpe es guardar cuál es y cuánto tiempo lleva. `hit` recuerda a
quién ha dado ya, para que un mismo golpe no acierte en cada fotograma:

```python
        robot["attack"] = {"kind": what, "time": 0.0, "hit": set(), "data": ATTACKS[what]}
```

La zona que golpea solo existe mientras el golpe está activo, delante del
robot:

```python
def hitbox(robot):
    """Zona que golpea delante del robot, o ``None`` si no está golpeando."""
    attack = robot["attack"]
    if attack is None:
        return None
    data = attack["data"]
    if not data["startup"] <= attack["time"] < data["startup"] + data["active"]:
        return None
    rect = robot["rect"]
    x = rect.right if robot["facing"] > 0 else rect.left - data["width"]
    return px.Rect(x, rect.y + 13 - data["height"] / 2, data["width"], data["height"])
```

### Cuanto más daño, más lejos

Aquí está la idea del juego. Cada golpe suma su daño al porcentaje y lanza al
robot con una velocidad que **crece con ese porcentaje**. El ángulo dice hacia
dónde: con 40 grados sale hacia arriba y hacia delante.

```python
def hurt(target, data, direction):
    """Sube el porcentaje y lanza al robot; más lejos cuanto más alto."""
    global freeze
    target["percent"] += data["damage"]
    speed = data["base"] + data["growth"] * target["percent"]
    angle = math.radians(data["angle"])
    target["vx"] = math.cos(angle) * speed * direction
    target["vy"] = -math.sin(angle) * speed
    target["hitstun"] = min(speed / 1200, 1.2)
    target["attack"] = None
    target["on_ground"] = False
    freeze = max(freeze, data["stop"])
```

`hitstun` es el tiempo que el robot golpeado vuela sin poder hacer nada.
Mientras dura, no hace caso al teclado y frena poco a poco en el aire:

```python
    if robot["hitstun"] > 0:
        robot["vx"] *= math.exp(-KNOCK_DRAG * dt)  # sale volando y frena poco a poco
```

`freeze` es un **parón**: durante unas centésimas de segundo, `update` no
hace nada. Parece poco, pero es lo que hace que un golpe se note:

```python
    if freeze > 0:
        freeze -= dt
        return
```

### Un dibujo para cada momento

La tira de cada robot tiene cinco dibujos: quieto, golpe, golpe fuerte, poder
y golpeado. `new_quad` recorta cada uno y `draw_robot` elige:

```python
    quads = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(5)]
```

```python
    if robot["hitstun"] > 0:
        frame = 4
    elif attack is not None:
        if attack["kind"] == "light":
            frame = 1
        elif attack["time"] >= attack["data"]["startup"]:
            frame = 2
```

El porcentaje se ve abajo, de blanco a rojo según el daño:

```python
def percent_color(percent):
    """Blanco a cero; cada vez más rojo cuanto más daño."""
    heat = min(percent / 150, 1)
    return 1, 1 - 0.75 * heat, 1 - 0.8 * heat
```

Ejecuta el paso 2 entre dos personas: `G` y `H` golpean a la izquierda del
teclado; `K` y `L`, a la derecha. Pega varias veces al otro y mira cómo cada
golpe lo lanza más lejos.

## Paso 3 · Vidas y un ganador

La pantalla tiene un margen: quien sale de `BLAST` pierde una vida. Por los
lados y por arriba hay sitio para volver con el doble salto; por abajo, no
mucho.

```python
BLAST = px.Rect(-70, -150, WIDTH + 140, HEIGHT + 210)  # quien sale de aquí pierde una vida
```

```python
    if not rect.overlaps(BLAST):
        lose_stock(robot)
```

Al perder una vida, el robot vuelve arriba con el porcentaje a cero y
parpadea un segundo y medio en el que no le pueden golpear (`respawn`).
Cuando a todos menos uno se les acaban, la pelea termina:

```python
def lose_stock(robot):
    global state, winner
    robot["stocks"] -= 1
    if robot["stocks"] > 0:
        spawn(robot)
        return
    robot["attack"] = None
    alive = [r for r in robots if r["stocks"] > 0]
    if len(alive) <= 1:
        state = "over"
        winner = alive[0]["number"] if alive else None
```

`spawn` deja el robot como nuevo, y `new_game` crea los dos y vuelve a la
pelea; `Enter` lo llama al acabar para la revancha:

```python
def spawn(robot):
    """Coloca el robot sobre la plataforma principal, con el porcentaje a cero."""
    robot.update(rect=px.Rect(PLAYERS[robot["number"]]["start"], 40, 18, 28), vx=0.0, vy=0.0,
                 on_ground=False, jumps=1, percent=0, attack=None, hitstun=0.0, drop=0.0, respawn=RESPAWN)
```

El parpadeo es dibujar el robot solo en la mitad de los instantes:

```python
    if robot["stocks"] == 0 or (robot["respawn"] > 0 and int(robot["respawn"] * 12) % 2):
        return  # parpadea al volver
```

## Paso 4 · La máquina

Para jugar solo, el segundo robot lo maneja la máquina. El truco es que la
máquina **no mueve al robot**: decide qué teclas pulsaría y lo guarda en un
«cerebro». Así el robot de la máquina se mueve con las mismas reglas que el
tuyo:

```python
                 "cpu": {"move": 0, "down": False, "wait": 0.5} if number >= players else None}
```

```python
        brain = robot["cpu"]
        direction = brain["move"] if brain else axis(number)
```

`think` decide, en este orden:

1. Si está **fuera del escenario**, vuelve hacia el centro y salta antes de
   caer demasiado.
2. Si no, va **hacia el rival**, sin tirarse por el borde detrás de él.
3. Si el rival está **encima o debajo**, salta o baja de la plataforma.
4. Si está **cerca**, se gira y golpea; con el rival por encima del 80 %,
   suele elegir el golpe fuerte.

```python
    if rect.right < FLOOR.left or rect.left > FLOOR.right or rect.top > FLOOR.top:
        # Fuera del escenario: volver hacia el centro y saltar antes de caer más.
        brain["move"] = 1 if center < WIDTH / 2 else -1
        if robot["vy"] > 0 and rect.bottom > FLOOR.top - 30:
            jump(robot)
        return
```

```python
    elif abs(dx) <= 32 and abs(dy) < 24:
        robot["facing"] = 1 if dx > 0 else -1
        heavy = target["percent"] >= 80 and random.random() < 0.6 or random.random() < 0.15
        action(robot["number"], "strong" if heavy else "light")
        brain["wait"] = random.uniform(0.25, 0.5)  # lo que tarda en volver a golpear
```

`wait` es lo que hace que se le pueda ganar: tras cada golpe o salto espera
un poco. En el juego final, la dificultad solo cambia ese tiempo y lo a menudo
que elige el golpe fuerte (`LEVELS`).

Ejecuta el paso 4 y pelea contra la máquina. Al acabar, `2` pone dos personas
y `1` vuelve a la máquina.

## Paso 5 · Cuatro titanes con su poder

Cada titán es un diccionario de **datos**: lo rápido que corre, lo alto que
salta, cuánto pesa, cuánto pega, cuántos saltos tiene en el aire y su poder.
El código no pregunta «¿es Yunque?»; usa sus números:

```python
ROBOTS = [
    {"id": "tuerca", "name": "Tuerca", "color": (1, 0.6, 0.25), "run": 190, "jump": 470, "weight": 1.0,
     "strength": 1.0, "air_jumps": 1, "power": "dash", "about": "Equilibrado",
     "power_name": "Embestida: carga hacia delante; sirve para volver"},
```

```python
def stats(robot):
    return ROBOTS[robot["kind"]]
```

El peso **divide** el retroceso: Yunque (1,35) vuela menos y Hélice (0,8),
más. La fuerza multiplica el daño de sus golpes:

```python
    speed = (data["base"] + data["growth"] * target["percent"]) / stats(target)["weight"]
```

```python
        data["damage"] = round(data["damage"] * stats(robot)["strength"])
```

### Los poderes

Los poderes también son datos, con su **recarga** (`cooldown`) en segundos:

```python
POWERS = {
    "dash": {"cooldown": 4.0, "time": 0.28, "speed": 560, "damage": 8, "base": 170, "growth": 4.0,
             "angle": 25, "stop": 0.08},
```

Usar el poder guarda cuál está en marcha y empieza la recarga. Mientras dura,
el robot no puede golpear ni saltar:

```python
def use_power(robot):
    """El botón de poder: cada robot tiene el suyo y luego tiene que recargar."""
    if robot["cool"] > 0 or robot["attack"] is not None:
        return
    name = stats(robot)["power"]
    robot["power"] = {"name": name, "time": 0.0, "hit": set()}
    robot["cool"] = POWERS[name]["cooldown"]
    if name == "pound" and robot["on_ground"]:
        robot["vy"] = -POWERS["pound"]["hop"]  # salta y luego cae en picado
        robot["on_ground"] = False
    elif name == "spin":
        robot["jumps"] = 0
```

Cada poder cambia el movimiento de una forma (`power_motion`), después de la
gravedad:

```python
    if power["name"] == "dash":
        robot["vy"] = 0.0
    elif power["name"] == "shock":
        robot["vy"] = min(robot["vy"], 40)  # en el aire, casi flota mientras descarga
    elif power["name"] == "spin":
        robot["vy"] = -data["rise"] * max(0.0, 1 - power["time"] / data["time"])
    elif power["name"] == "pound" and robot["vy"] > 0:
        robot["vy"] = data["fall"]
```

y golpea en una zona distinta (`power_area`): la embestida, el propio robot
un poco adelantado; la descarga, un cuadrado alrededor; la hélice, encima. El
pisotón es especial: golpea **al tocar el suelo**, a todos los que estén
cerca y a la misma altura:

```python
        if robot["on_ground"] and power["time"] > 0.08:  # tocó suelo: la onda
            for target in rivals_of(robot):
                dx = target["rect"].x + target["rect"].width / 2 - center
                if abs(dx) < data["radius"] and abs(target["rect"].bottom - rect.bottom) < 30:
                    hurt(target, data, 1 if dx >= 0 else -1)
```

Un golpe recibido corta el poder, y la embestida frena al acabar para que el
robot no siga volando hasta salirse:

```python
    target["power"] = None  # un golpe corta el poder
```

```python
        if power["name"] == "dash":  # frena al acabar; si no, se pasaría del borde
            robot["vx"] = robot["facing"] * stats(robot)["run"] * 0.4
```

### La máquina también usa su poder

La máquina usa la embestida o la hélice para **volver** cuando ya no le
quedan saltos, y en la pelea elige el poder cuando el rival está donde le
acierta. La embestida solo la usa si acabaría encima del escenario:

```python
        dash = POWERS["dash"]
        lands = center + (1 if dx > 0 else -1) * dash["speed"] * dash["time"]  # dónde acabaría
```

### La barra de recarga

Bajo el porcentaje, una barra se llena mientras recarga y se pinta del color
del titán cuando el poder está listo:

```python
        full = 1 - robot["cool"] / POWERS[stats(robot)["power"]]["cooldown"]
        px.graphics.set_color(0.2, 0.2, 0.26)
        px.graphics.rectangle("fill", x + 90, 350, 40, 4)
        px.graphics.set_color(*color) if full >= 1 else px.graphics.set_color(0.55, 0.55, 0.6)
        px.graphics.rectangle("fill", x + 90, 350, 40 * full, 4)
```

Ejecuta el paso 5: `Y` es el poder. Al acabar, `1` a `4` eligen tu titán y la
máquina coge otro al azar.

## Paso 6 · Que los golpes se sientan

El juego ya funciona, pero los golpes se notan poco. En
[`games/robots/main.py`](../../games/robots/main.py) se añaden cuatro efectos
pequeños que **no cambian la simulación**: solo el dibujo. Todos vuelven
solos a su sitio.

**Temblor de pantalla.** Cada golpe suma «energía» (`trauma`) y la pantalla
tiembla con la energía al cuadrado: los golpes flojos casi no la mueven y una
explosión, mucho. La energía baja sola cada fotograma.

```python
def add_trauma(amount):
    """Temblor de pantalla: los golpes suman energía; se ve como energía²."""
    global trauma
    if shake_on:
        trauma = min(1.0, trauma + amount)
```

El temblor no es un salto al azar en cada fotograma (eso parece un fallo de
la tele), sino dos senos a ritmos distintos que desplazan todo el escenario:

```python
        strength = 10 * trauma * trauma
        moment = px.timer.get_time() * 30
        px.graphics.translate(strength * math.sin(moment * 1.7), strength * math.sin(moment * 2.3))
```

A algunas personas el temblor las marea: el menú tiene la opción **TEMBLOR DE
PANTALLA** para quitarlo (`shake_on`).

**Destello.** Al recibir un golpe, el robot se dibuja otra vez encima con la
mezcla aditiva: los colores se suman y sale casi blanco durante una décima de
segundo.

```python
    if robot["flash"] > 0:  # destello al recibir un golpe: el mismo dibujo, sumado
        px.graphics.set_blend_mode("add")
```

**Aplastar y estirar.** Al saltar, el robot se estira; al caer fuerte, se
aplasta. Después vuelve poco a poco a su forma, y como se dibuja desde los
pies (paso 1), no flota ni se hunde:

```python
    robot["squash"] = [0.8, 1.22]  # se estira al saltar
```

```python
    for i in (0, 1):  # vuelve a su forma poco a poco
        squash[i] += (1.0 - squash[i]) * min(1.0, 14 * dt)
```

```python
    px.graphics.draw(image, center, rect.bottom, quad=quads[frame], flip_x=flip,
                     scale_x=sx, scale_y=sy, origin_x=16, origin_y=32)
```

**Polvo y chispas.** Sistemas de partículas: chispas al golpear y polvo al
saltar y aterrizar. El juego final reparte las chispas de metal en dos
sistemas, uno hacia cada lado, para que salten hacia donde va el golpe, y las
dibuja con `px.graphics.set_blend_mode("add")` para que brillen.

```python
    dust = px.graphics.new_particle_system(
        colors=[(0.55, 0.55, 0.62), (0.4, 0.4, 0.48)], speed=(20, 70), direction=(200, 340),
        gravity=150, life=(0.2, 0.4), size=(2, 3))
```

## Paso 7 · Menús, elegir robot, objetos, sonido y mando

El juego final añade lo que ya conoces de otros tutoriales:

- **Pantallas.** `state` pasa por `"title"`, `"menu"`, `"controls"`,
  `"select"`, `"fight"`, `"pause"` y `"over"`. Los menús son listas de
  opciones (`MENUS`) y `confirm` hace lo que dice la marcada. La opción
  marcada lleva una franja y una frase de ayuda (`HELP`), y abajo de cada
  pantalla se dibujan las teclas y botones que valen ahí (`prompts`).
  «Cómo se juega» (`"controls"`) tiene cuatro páginas (`PAGES`).
- **Marcador.** `draw_card` dibuja una tarjeta por jugador sobre fondo
  oscuro: retrato, «J1», «J2» o «CPU», vidas, objeto, porcentaje y la barra
  del poder, que además dice «¡PODER LISTO!» para no fiarlo todo al color.
- **Arenas.** `ARENAS` guarda la plataforma, las finas y los colores de cada
  una; `update_arena` mueve el andamio de la azotea y abre el vapor de la
  fundición.
- **Elegir robot.** En `"select"`, cada jugador mueve su marco y confirma;
  cuando están todos listos, la máquina elige otro al azar:

```python
    if all(ready[:players]):
        for slot in range(players, len(PLAYERS)):  # la máquina elige otro robot al azar
            picks[slot] = random.choice([i for i in range(len(ROBOTS)) if i != picks[0]])
        new_game()
```

- **Objetos.** Cada pocos segundos cae una espada, una pistola láser o una
  bomba (`ITEMS`). Se cogen al pasar por encima y cambian los golpes: la
  espada alarga el brazo, la pistola dispara y la bomba se lanza.
- **Sonido.** Diez efectos en `sounds/`, cargados con
  `px.audio.new_source` y tocados con `play()` en cada golpe, salto o poder.
  Los golpes suenan a chapa: `generate_sounds.py` suma cuatro tonos que no
  casan entre sí (`clang`), como suena el metal.
- **Cómic.** Cada golpe suelta una onomatopeya («¡PAF!», «¡CLANK!») que
  sube y se apaga (`pop_word`), y al usar el poder el titán sale en grande
  con una frase (`start_cutin`, `draw_cutin`): el juego se para medio
  segundo con `freeze`, el mismo parón de los golpes.
- **Mando.** `PAD` traduce cada botón a una acción, así que un mando y el
  teclado llaman a la misma función `action`:

```python
PAD = {"a": "jump", "x": "light", "b": "strong", "y": "power"}  # botón del mando → acción
```

```python
        elif gamepad <= players and button in PAD:
            action(gamepad - 1, PAD[button])
```

Ejecuta el juego completo:

```bash
python games/robots/main.py
```

## Paso 8 · Repartir el juego

```bash
pip install "pypex-engine[export]"
pypex export games/robots
```

La guía [Publica tu juego](../publica-tu-juego.md) explica cómo subirlo a
itch.io.

## ¿Y ahora qué?

- **Tu titán.** Añade un quinto robot a `ROBOTS` con sus números: uno muy
  pesado que casi no salta, o uno con tres saltos en el aire. Su dibujo sale
  de `games/robots/assets/generate_assets.py`.
- **Tu poder.** Un poder nuevo es una entrada en `POWERS` y unas líneas en
  `use_power`, `power_motion` y `power_area`: un escudo que dura un segundo, o
  un salto que deja una bomba.
- **Otra arena.** El juego final tiene tres en `ARENAS` (desguace, azotea con
  un andamio que se mueve y fundición con chorros de vapor). Añade la tuya:
  su plataforma, sus finas, su cielo y, si quieres, un truco en
  `update_arena`.
- **Tus frases.** Cambia las de `PHRASES` o las onomatopeyas de `WORDS`, o
  dale a cada titán su propia palabra al golpear.
- **Una máquina más lista.** Ahora mira solo al rival y a los objetos. Podría
  esquivar los rayos láser o alejarse cuando tiene mucho porcentaje.
