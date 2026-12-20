# Física

Cosas que caen, ruedan, rebotan y se apilan, cuerdas, bisagras y puzles de
física. Desde 0.11 se hace con `px.physics`, que usa por debajo
[pymunk](https://www.pymunk.org) (Chipmunk2D, licencia MIT). Para plataformas
y juegos de casillas sigue bastando `px.tilemap.move` y `px.Rect`, que dan un
control más preciso.

## Instalar

```bash
pip install "pypex-engine[physics]"
```

`pip install pypex-engine` no instala pymunk: solo lo necesitan los juegos con
física. Si falta, `px.physics.new_world` lo dice con esa misma orden. El
ejemplo completo está en [`examples/fisica`](../examples/fisica/main.py):

```bash
pypex run examples/fisica
```

Para un juego completo, sigue el [tutorial de Luciérnaga](tutorial/luciernaga.md),
un pinball con palas, rebotadores y un molinillo con bisagra.

## Un mundo, un suelo y una bola

```python
import pypex as px

def load():
    global world, ball
    world = px.physics.new_world(gravity_y=900)    # píxeles por segundo², hacia abajo
    px.physics.new_edge(world, 40, 440, 600, 440)  # suelo
    ball = px.physics.new_body(world, 320, 50)
    px.physics.new_circle(ball, 20, restitution=0.8)

def update(dt):
    world.update(dt)

def draw():
    px.graphics.line(40, 440, 600, 440)
    x, y = ball.get_position()
    px.graphics.circle("fill", x, y, 20)

px.run("Bola", 640, 480)
```

Un **cuerpo** tiene posición, giro y velocidad; sus **formas** dicen con qué
choca. PyPex no dibuja los cuerpos: lo haces tú en `draw`, con su posición y
su giro:

```python
px.graphics.draw(image, *box.get_position(), angle=box.get_angle(),
                 origin_x=image.width / 2, origin_y=image.height / 2)
```

Desde 0.12, en lugar de los dos `origin` basta `centered=True`.

Las coordenadas son las de `px.graphics` y los ángulos van en radianes, así
que no hay que convertir nada. Para ver las formas que chocan de verdad, pon
`px.physics.debug_draw(world)` al final de `draw`.

## Tipos de cuerpo

| `kind` | Qué hace |
| --- | --- |
| `"dynamic"` | Cae, choca y lo empujan. Es el normal. |
| `"static"` | No se mueve: paredes, plataformas fijas. |
| `"kinematic"` | Se mueve con la velocidad que le des y nada lo frena: ascensores, plataformas móviles. |

`new_edge(world, x1, y1, x2, y2)` es el atajo para suelos, paredes y rampas.

## Material

| Opción | Qué es | Si no la pones |
| --- | --- | --- |
| `density` | Peso por píxel cuadrado; la masa es área × densidad. | 1 |
| `friction` | Rozamiento: 0 es hielo. | 0,7; en lo fijo, 1 |
| `restitution` | Rebote: 0 nada, 1 vuelve a la misma altura. | 0; en lo fijo, 1 |
| `sensor` | `True`: avisa del choque, pero no empuja. Monedas, metas. | `False` |
| `data` | Lo que quieras guardar, para saber qué es. | `None` |
| `group` | Desde 0.13. Las formas con el mismo grupo, por ejemplo `"motos"`, no chocan entre sí, pero sí con todo lo demás. | ninguno |

En cada choque se **multiplican** los valores de las dos formas. Como lo fijo
vale 1, contra el suelo decide lo que se mueve: una bola con
`restitution=0.8` bota en cualquier suelo. Entre dos cuerpos que se mueven,
para que reboten, ponles rebote a los dos.

Con `group`, las motos de una carrera se cruzan sin chocar, y las balas no le
dan a quien las dispara:

```python
px.physics.new_circle(bullet, 3, group="jugador")
px.physics.new_rectangle(hero, 20, 40, group="jugador")
```

## Empujar

```python
ball.apply_impulse(0, -400 * ball.get_mass())   # un golpe: sube a 400 px/s
ball.apply_force(300 * ball.get_mass(), 0)      # en cada update: acelera 300 px/s²
platform.set_velocity(60, 0)
```

La masa es grande (un círculo de radio 20 pesa unos 1257), así que multiplica
por `get_mass()` y piensa en velocidades. Llama a `apply_force` en cada
`update`, antes de `world.update(dt)`.

## Saber qué choca

```python
def begin(a, b):
    for shape, other in ((a, b), (b, a)):       # pueden llegar en cualquier orden
        if shape.data == "moneda" and other.data == "jugador":
            shape.get_body().destroy()

def load():
    ...
    world.set_callbacks(begin=begin)
```

`begin(a, b)` llega cuando dos formas empiezan a tocarse y `end(a, b)` cuando
se separan o se destruye una. Dentro puedes crear, mover y destruir cuerpos.

Para preguntar sin esperar un choque: `world.raycast(x1, y1, x2, y2)` da lo
primero que toca una línea, y `world.query_point(x, y)`, las formas que hay
bajo un punto, por ejemplo bajo el ratón. Si el rayo sale del jugador,
empiézalo fuera de su forma o lo primero que encuentre será él.

## Bisagras y cuerdas

```python
px.physics.new_revolute_joint(world, door, 200, 100)                  # gira alrededor de (200, 100)
px.physics.new_rope_joint(world, lamp, 320, 0, *lamp.get_position(), 150)  # cuelga de (320, 0)
```

El primer cuerpo puede ser el mundo, para colgar de un punto fijo. Dos cuerpos
unidos no chocan entre sí.

## Muelles y motores

Desde 0.12. Un **muelle** tira de dos cuerpos para que estén a su largo:

```python
px.physics.new_spring_joint(car, wheel, 280, 200, 280, 230, frequency=6, damping=0.6)
```

| Opción | Qué es |
| --- | --- |
| `length` | Largo en reposo. Si no lo pones, el que tiene al crearlo. |
| `frequency` | Cuántas veces oscila por segundo: 2 es blando; 10, duro. Hasta 30. |
| `damping` | Cuánto se frena: 0 oscila siempre, 1 vuelve sin pasarse. |

Valen lo mismo para cuerpos ligeros o pesados. La fuerza se calcula con la masa
del momento, así que crea antes las formas. Con un cuerpo colgado, el muelle cede
`gravedad / (6.28 * frequency) ** 2` píxeles.

Un **motor** hace girar una bisagra, en radianes por segundo. `torque` es la
fuerza máxima:

```python
hub = px.physics.new_revolute_joint(car, wheel, 280, 230)
hub.set_motor(600 / radius, torque=mass * 500 * radius)   # rueda a 600 px/s, acelera a 500 px/s²
hub.set_motor(0, torque=mass * 900 * radius)              # freno
hub.set_motor(0, torque=0)                                # suelto
```

Con esa cuenta, `mass` es la masa de todo el vehículo y `radius`, el radio de la
rueda. Sin `torque`, el motor hace la fuerza que haga falta: bien para un molino,
demasiado para un coche, que volcaría.

[Polvareda](tutorial/polvareda.md), un juego de carreras de motos, usa las
dos cosas: cada rueda cuelga de un brazo con bisagra y un muelle.

## Conviene saber

- **Tiempo.** `world.update(dt)` avanza en pasos fijos de 1/120 s. La
  simulación es estable y, con los mismos `dt`, se repite igual.
- **Cosas muy rápidas.** Algo pequeño que recorra más que su tamaño en un
  paso (una bala de 4 px a más de 480 px/s) puede atravesar una línea. Para
  balas, usa `raycast`.
- **Polígonos.** `new_polygon` solo admite convexos. Una figura con entrantes
  se hace con varias formas en el mismo cuerpo.
- **Cuántos.** 300 cuerpos apilados cuestan alrededor de 1 ms por fotograma
  en un PC de escritorio, sin contar el dibujo.

## Lo que PyPex no cubre: pymunk directamente

`world.get_space()` da el `pymunk.Space` y `body.get_body()`, el
`pymunk.Body`. Una unión rígida, por ejemplo:

```python
import pymunk

bar = pymunk.PinJoint(a.get_body(), b.get_body(), (0, 0), (0, 0))
world.get_space().add(bar)
```

También puedes no usar `px.physics` y manejar pymunk entero, como hace
[Derribo](tutorial/derribo.md): crea el `pymunk.Space`, avánzalo en `update`
con pasos fijos y dibuja en `draw`. Los juegos hechos así en 0.8 siguen igual.

## Exportar

`pypex export` reconoce pymunk: el juego exportado lleva en `LICENCIAS/` y
`AVISOS.txt` los avisos de pymunk y Chipmunk2D (MIT) y de cffi y libffi
(MIT-0 y MIT), que pymunk usa. Ocupa unos 3,5 MB más, y solo en los juegos
con física.
