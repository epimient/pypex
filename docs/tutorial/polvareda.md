# Tutorial: Polvareda, carreras de motos

En este tutorial construirás **Polvareda**, carreras de motos vistas de lado:
la moto tiene suspensión de verdad, salta troncos y corre contra rivales. Cada
paso es un programa completo que puedes ejecutar, y al terminar tendrás lo
esencial de [`games/motocross/`](../../games/motocross/).

Conviene haber hecho antes el [tutorial de Luciérnaga](luciernaga.md): aquí se
dan por sabidos los mundos, los cuerpos, las formas y los avisos de choque. La
guía [Física](../fisica.md) resume todo `px.physics`.

| Paso | Idea nueva | De PyPex |
| --- | --- | --- |
| 1 | Una pista hecha con piezas | `new_edge`, `apply_force`, cámara con `translate` |
| 2 | Una moto con suspensión y motor | `new_spring_joint`, `set_motor` |
| 3 | Equilibrio, salto y caídas | `set_callbacks`, `set_angular_velocity` |
| 4 | Troncos, rivales y meta | un mundo por moto |
| 5 | Turbo, guía de caída, color y sonido | `color=`, `set_looping`, `px.save` |
| 6 | Repartir el juego | `pypex export` |

Los programas de los pasos 1 a 4 están en
[`examples/tutorial_polvareda/`](../../examples/tutorial_polvareda/); el paso 5
muestra las partes que añade el juego final.

## Antes de empezar

**Necesitas PyPex 0.12**, que todavía no está en PyPI: los muelles, los motores
y `centered=True` son nuevos. Mientras tanto, instala la versión de desarrollo:

```bash
pip install --force-reinstall "pypex-engine[physics] @ git+https://github.com/epimient/pypex"
```

`--force-reinstall` hace falta si ya tenías PyPex: las dos versiones dicen ser la
0.11.0 y, sin esa opción, `pip` no cambia nada.

Crea una carpeta para tu juego y copia dentro la carpeta `assets/` de
`examples/tutorial_polvareda/`. Los pasos del repositorio también se pueden
ejecutar directamente:

```bash
python examples/tutorial_polvareda/paso1_pista.py
```

## Paso 1 · La pista por piezas

Una pista es una lista de alturas, una cada 20 píxeles. Escribirlas a mano sería
eterno, y sacarlas al azar forma paredes imposibles de subir. Lo cómodo es
montarla con **piezas**, cada una con su clase, su largo y su altura:

```python
PIECES = [  # clase, largo y altura
    ("hill", 700, 70), ("flat", 300, 0), ("ramp", 320, 60), ("flat", 500, 0), ("hill", 800, 130), ("bumps", 480, 16),
```

`piece` calcula las alturas de una. `t` va de 0 a 1 a lo largo de la pieza, y el
coseno da curvas suaves, que empiezan y acaban planas y encajan entre sí:

```python
        if kind == "hill":  # loma, o badén si la altura es negativa
            yield height * (1 - math.cos(math.tau * t)) / 2
        elif kind == "slope":  # cuesta: el circuito sigue a otra altura
            yield height * (1 - math.cos(math.pi * t)) / 2
        elif kind == "ramp":  # rampa de salto, con caída detrás del labio
            yield height * (t / 0.75) ** 2 if t <= 0.75 else height * (1 - t) / 0.25
```

`build_track` las une. Recuerda que en PyPex la `y` crece hacia abajo: por eso
la altura se **resta**:

```python
    for kind, length, height in [("flat", 600, 0), *pieces, ("flat", 1400, 0)]:
        ground += [level - up for up in piece(kind, length, height)]
        if kind == "slope":
            level -= height
```

Cada dos alturas seguidas forman una línea del mundo:

```python
    world = px.physics.new_world(gravity_y=900)
    for i in range(len(ground) - 1):
        px.physics.new_edge(world, i * GAP, ground[i], (i + 1) * GAP, ground[i + 1], restitution=0, data="ground")
```

`height_at` da la altura en cualquier `x`, entre dos puntos. La usaremos todo el
tiempo: para montar la moto, para saber si toca el suelo y para los rivales.

Al dibujar, solo se recorre el trozo que se ve:

```python
    first = max(0, int(camera[0] / GAP) - 1)
    last = min(len(ground), first + WIDTH // GAP + 4)
    points = [(i * GAP, ground[i]) for i in range(first, last)]
```

Ejecuta el paso y empuja la rueda con las flechas. Cambia `PIECES` y vuelve a
probar: ya tienes un editor de circuitos.

## Paso 2 · La moto

La moto son cinco cuerpos: el chasis, dos brazos y dos ruedas. Cada rueda cuelga
así:

1. una **bisagra** une el chasis con el brazo;
2. otra, en la punta del brazo, sujeta la **rueda**;
3. un **muelle** entre el chasis y la rueda aguanta el peso.

```python
    px.physics.new_revolute_joint(frame, arm, pivot_x, pivot_y)
    hub = px.physics.new_revolute_joint(arm, wheel, wheel_x, wheel_y)
    top_x, top_y = x + side * (BASE - 8), y - 10
    px.physics.new_spring_joint(frame, wheel, top_x, top_y, wheel_x, wheel_y, frequency=SPRING, damping=0.6,
                                length=math.dist((top_x, top_y), (wheel_x, wheel_y)) + 5)
```

`frequency` dice cuántas veces oscila por segundo, o sea, lo duro que es.
`damping` frena el rebote: con 0 la moto no pararía de botar. El muelle mide 5
píxeles más que el hueco que tiene, y así ya nace apretado y sostiene la moto.

El brazo lleva `sensor=True` para que no choque con la pista: solo está para
guiar la rueda.

El motor va en la segunda bisagra. `set_motor` recibe la velocidad de giro y la
fuerza máxima:

```python
    for hub, share in zip(bike["hubs"], (0.6, 0.4)):
        force = bike["mass"] * WHEEL * share
        if bike["throttle"] > 0:
            hub.set_motor(TOP_SPEED / WHEEL, POWER * force)
        elif bike["throttle"] < 0:
            hub.set_motor(-120 / WHEEL, 700 * force)
        else:
            hub.set_motor(0, 40 * force)
```

Una rueda que avanza a `TOP_SPEED` píxeles por segundo gira a
`TOP_SPEED / WHEEL` radianes por segundo. Y para acelerar una masa hace falta una
fuerza de giro de masa × aceleración × radio. La rueda de atrás hace el 60 %.

Ejecuta el paso y acelera. La suspensión trabaja, pero la moto **se encabrita** y da
bandazos, y en algún salto puede volcar: no lleva a nadie que la equilibre. `R`
empieza otra vez.

## Paso 3 · Equilibrio, salto y caídas

En el suelo, el piloto busca la inclinación de la pista. `miss` es lo que falta
para estar paralelo, y cuanto más falta, más empuja:

```python
        miss = turned(slope_at(ground, frame.get_position()[0]) - frame.get_angle())
        push = miss * GRIP - speed * GRIP / 7
        frame.set_angular_velocity(speed + max(-60, min(60, push)) * dt)
```

Restar una parte de `speed` evita que se pase y oscile. `max` y `min` ponen un
tope: si aterrizas muy torcido, el piloto no hace milagros.

En el aire mandas tú. Aquí hay una trampa: si giras solo el chasis, las ruedas,
que pesan, lo frenan. Hay que girar **la moto entera** alrededor de su centro de
masas. Cada parte recibe la velocidad que le toca por lo lejos que está:

```python
    for body, x, y, _ in places:
        vx, vy = body.get_velocity()
        body.set_velocity(vx - spin * (y - center_y), vy + spin * (x - center_x))
        if body not in bike["wheels"]:
            body.set_angular_velocity(body.get_angular_velocity() + spin)
```

Para poder colocarla con cuidado, un toque gira poco y mantener gira cada vez
más, hasta la voltereta. Al soltar, `lean` vale 0 y la moto se queda como está:

```python
    same_way = direction and direction * bike["lean"] > 0
    bike["held"] = bike["held"] + dt if same_way else 0.0
    bike["lean"] = direction * (TAP + (1 - TAP) * min(1.0, bike["held"] / HOLD_TIME))
```

El **salto** se carga manteniendo `Espacio`. Al soltarlo, todas las partes
reciben el mismo empujón, hacia fuera de la pista:

```python
            slope = slope_at(ground, bike["frame"].get_position()[0])
            up = JUMP * (0.4 + 0.6 * bike["charge"])
            for body in bike["parts"]:
                vx, vy = body.get_velocity()
                body.set_velocity(vx + up * math.sin(slope), vy - up * math.cos(slope))
```

Y si el piloto toca el suelo, **caída**. El mundo avisa del choque, y las formas
se reconocen por su `data`:

```python
    if {a.data, b.data} == {"rider", "ground"} and bike["fallen"] == 0:
        bike["fallen"] = FALL_TIME
```

Pasado ese tiempo, `mount` destruye las cinco partes y monta la moto de nuevo en
el mismo sitio.

`mount` sirve también de **rescate**. La física avanza a pasos, y muy de vez en
cuando una rueda se cuela entre dos líneas de la pista, o la moto se queda
encajada. Es raro, pero si pasa, la moto ya no llegaría nunca:

```python
    moving = abs(bike["frame"].get_velocity()[0]) > 25 or bike["throttle"] <= 0
    bike["stuck"] = 0.0 if moving else bike["stuck"] + dt
    if bike["stuck"] > 2.5:  # un poco más adelante: en el mismo sitio se volvería a encajar
        mount(bike, x + 60)
    elif y > height_at(ground, x) + 60:
        mount(bike, x)
```

Ejecuta el paso: salta en lo alto de una loma y prepara la caída con las flechas.

## Paso 4 · Troncos, rivales y meta

Un tronco es otra pieza, un escalón de 24 píxeles:

```python
LOG = ("log", 60, 24)
```

```python
        elif kind == "log":  # tronco: hay que saltarlo
            yield height if i else 0.0
```

Los **rivales** son motos como la tuya. Si corrieran en el mismo mundo chocarían
contigo, así que cada una tiene **el suyo**, con una copia de la pista. Se
dibujan juntas, pero no se tocan:

```python
    bikes = [new_bike((1.0, 0.35, 0.25))] + [new_bike(color, skill) for color, skill in RIVALS]
```

El piloto automático acelera siempre. Salta cuando le falta poco para un tronco:
`times` son los segundos que tardará en llegar a cada uno.

```python
    times = [(log - x) / max(1.0, vx) for log in logs if log > x]
    bike["jumping"] = bool(times) and 0.2 < times[0] < 0.2 + CHARGE_TIME
```

En el aire adelanta el tiempo poco a poco hasta ver dónde va a caer, y se inclina
hacia la pendiente de ese punto. `450` es la mitad de la gravedad:

```python
    while t < 2 and y + vy * t + 450 * t * t < height_at(ground, x + vx * t) - 35:
        t += 0.05  # cuándo y dónde va a caer
    miss = turned(slope_at(ground, x + vx * t) - bike["frame"].get_angle())
```

La clasificación se ordena con dos claves: primero quien ya llegó, por su tiempo;
después el resto, por lo lejos que va:

```python
    return sorted(bikes, key=lambda bike: (bike["time"] is None, bike["time"] or -bike["frame"].get_position()[0]))
```

Ejecuta el paso. Acelerar sin más no basta: salta los troncos y cae derecho.

## Paso 5 · Del tutorial al juego

[`games/motocross/`](../../games/motocross/) reparte el código en tres archivos
(`moto.py`, `circuitos.py` y `main.py`) y convierte la moto en una clase, `Bike`.
Estas son las piezas que añade.

**Guía de caída.** La misma cuenta que usan los rivales enseña al jugador dónde
va a caer, en verde si lo hará limpio:

```python
    x, _ = bike.landing()
    y = moto.height_at(ground, x)
    clean = abs(bike.tilt_at(x)) < moto.CLEAN
```

**Turbo.** Se llena al caer paralelo a la pista, más cuanto más largo fue el
vuelo, y con volteretas. `spin` suma lo girado desde que dejaste el suelo:

```python
        turns = round(abs(self.spin) / math.tau) if abs(self.spin) > math.tau * 0.75 else 0
        if turns:
            self.flips += 1
            self.turbo = min(1.0, self.turbo + FLIP_PRIZE * turns)
```

**Motos de colores.** La carrocería es una sola imagen blanca, y cada moto la
tiñe:

```python
    px.graphics.draw(images["body"], x, y, angle=angle, centered=True, color=bike.color)
```

**El motor suena.** Cuatro grabaciones en bucle suenan a la vez, de ralentí a
fondo, y solo una tiene volumen, según lo que gira la rueda:

```python
    gear = min(ENGINES - 1, int(turning * ENGINES))
    for i, source in enumerate(engines):
        source.set_volume((0.35 if bike.throttle > 0 else 0.18) if i == gear and state != "over" else 0)
```

**Mejor tiempo** de cada circuito, guardado en la carpeta del usuario:

```python
    if bikes[0].time < records.get(name, math.inf):
        new_record = True
        records[name] = round(bikes[0].time, 2)
        px.save.write("records", records)
```

Pruébalo desde la raíz del repositorio:

```bash
python games/motocross/main.py
```

## Paso 6 · Repartir el juego

`pypex export` incluye la física y sus avisos de licencia:

```bash
pip install pyinstaller
pypex export games/motocross
```

La guía [Publica tu juego](../publica-tu-juego.md) explica cómo subirlo a
itch.io.

## ¿Y ahora qué?

- **Tu circuito.** Añade uno a `TRACKS` en `circuitos.py`. Deja unos 300 píxeles
  llanos antes de cada tronco, para coger carrera.
- **Otra moto.** Cambia `SPRING` a 4 y tendrás un sofá; a 15, una piedra. Con
  `BASE` más larga cuesta más volcar.
- **Un todoterreno.** La misma `add_wheel` sirve con ruedas más grandes y un
  chasis más ancho.
- **Contrarreloj.** Guarda la posición de tu mejor carrera cada décima y dibújala
  como un fantasma, con `color=(1, 1, 1, 0.4)`.
