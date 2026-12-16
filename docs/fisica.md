# Física con pymunk

Desde 0.8, PyPex se lleva bien con [pymunk](https://www.pymunk.org), una
biblioteca de física 2D (Chipmunk2D por dentro, licencia MIT). Con ella hay
objetos que caen, ruedan, rebotan y se apilan, cuerpos que giran al chocar y
puzles de física. Para plataformas y juegos de casillas sigue bastando
`px.tilemap.move` y `px.Rect`, que dan un control más preciso.

PyPex aún no tiene un módulo `px.physics` (está previsto para 1.1, ver
[el diseño](diseno-fisica.md)). Hoy se usa pymunk directamente: el juego
crea el mundo, lo avanza en `update` y dibuja los cuerpos en `draw` con
`px.graphics`.

## Instalar

```bash
pip install "pypex-engine[physics]"
```

`pip install pypex-engine` no instala pymunk: solo lo necesitan los juegos que
lo usan. El ejemplo completo está en
[`examples/fisica`](../examples/fisica/main.py):

```bash
pypex run examples/fisica
```

Para un juego completo, sigue el [tutorial de Derribo](tutorial/derribo.md):
una honda, torres de cajas y dianas que se rompen.

## Un mundo, un suelo y una bola

```python
import pymunk
import pypex as px

STEP = 1 / 120
space = pymunk.Space()
space.gravity = (0, 900)  # píxeles por segundo²; y positiva es hacia abajo
pending = 0.0

def load():
    global ball
    floor = pymunk.Segment(space.static_body, (40, 440), (600, 440), 4)
    ball = pymunk.Body()
    ball.position = (320, 50)
    shape = pymunk.Circle(ball, 20)
    shape.density, shape.elasticity = 1, 0.8
    floor.elasticity = 0.8
    space.add(floor, ball, shape)

def update(dt):
    global pending
    pending += dt
    while pending >= STEP:  # pasos fijos: estable y siempre igual
        space.step(STEP)
        pending -= STEP

def draw():
    px.graphics.line(40, 440, 600, 440)
    x, y = ball.position
    px.graphics.circle("fill", x, y, 20)

px.run("Bola", 640, 480)
```

Tres cosas que conviene saber:

- **Unidades.** pymunk trabaja en las que le des. Con píxeles y la gravedad
  hacia abajo (`(0, 900)`), sus coordenadas son las de `px.graphics`: no hay
  que convertir nada.
- **Pasos fijos.** `space.step` con un `dt` que cambia en cada fotograma hace
  la simulación inestable. Avanza siempre con el mismo paso (1/120 s) y
  acumula el tiempo que sobra, como en `update` de arriba. Así, además, con
  `pypex run --headless` dos ejecuciones dan el mismo resultado.
- **Masa.** Un `pymunk.Body()` sin argumentos toma la masa de sus formas:
  basta con poner `density` a cada forma.

## Más piezas

| Para… | En pymunk |
| --- | --- |
| Una caja | `pymunk.Poly.create_box(body, (ancho, alto))`; sus esquinas, con `body.local_to_world(v)` para cada `v` de `shape.get_vertices()` |
| Un cuerpo que no se mueve | `space.static_body`, o `pymunk.Body(body_type=pymunk.Body.STATIC)` |
| Una plataforma que se mueve sola | `pymunk.Body(body_type=pymunk.Body.KINEMATIC)` y su `velocity` |
| Empujar | `body.apply_impulse_at_local_point((0, -400))` |
| Girar | `body.angle` (radianes); para dibujar, `px.graphics.draw(imagen, x, y, angle=body.angle)` |
| Rozamiento y rebote | `shape.friction` y `shape.elasticity` |
| Saber qué choca | `space.on_collision(…)`; ver la [documentación de pymunk](https://www.pymunk.org/en/latest/overview.html#collision-handlers) |
| Quitar un cuerpo | `space.remove(body, *body.shapes)` |

Bisagras, cuerdas y muelles están en `pymunk.constraints`.

## Exportar

`pypex export` reconoce pymunk: el juego exportado lleva en `LICENCIAS/` y
`AVISOS.txt` los avisos de pymunk y Chipmunk2D (MIT) y de cffi y libffi
(MIT-0 y MIT), que pymunk usa. Ocupa unos 3,5 MB más, y solo en los juegos
que importan pymunk.
