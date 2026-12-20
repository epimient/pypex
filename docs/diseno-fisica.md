# Diseño de la física: integración con pymunk

**Estado:** aprobado por el autor el 16/12/2026 (D-060). La **fase 1** se
adelanta a **0.8** y está hecha: guía en `docs/fisica.md`. La **fase 2**
(`px.physics`), prevista para 1.1, se adelantó a **0.11** y está hecha; lo que
cambió frente a este diseño está en D-072.
La 1.0 no cambia su alcance.

## 1. Para qué

`px.tilemap.move` y `px.Rect` bastan para plataformas y juegos de
casillas, y para un juego de plataformas suelen ser mejores que una física
real: el control es más preciso. Lo que no se puede hacer hoy sin escribir
mucha matemática es:

- objetos que caen, ruedan, rebotan y se apilan (juegos de demoler torres,
  de lanzar, de tipo «pinball»);
- cuerpos que giran al chocar y cuerdas, bisagras o muelles;
- puzles de física.

Es la carencia de `love.physics` (Box2D en LÖVE) que recoge
`docs/comparacion-love.md`.

## 2. Biblioteca elegida: pymunk

| Opción | Por qué sí o no |
| --- | --- |
| **pymunk** (Chipmunk2D) | Licencia **MIT**, compatible con MPL-2.0 y con juegos de cualquier licencia. Versión 7.4.0 del 24/11/2026: hay paquetes para Python 3.10 a 3.14 en Linux, Windows y macOS (también ARM), así que no hace falta compilar. Una sola dependencia, `cffi` (MIT). Mantenida desde 2007. Trabaja en las unidades que elijas: con píxeles no hay que convertir a metros, al revés que Box2D. |
| Box2D para Python (`box2d-py`, `pybox2d`) | Sin paquetes para los Python actuales; habría que compilar. |
| Una física propia | Meses de trabajo para algo peor. No. |

**Comprobado el 16/12/2026** (Ubuntu 24.04, Python 3.12.3, entorno limpio
con `pypex-engine[export]==0.7.0` y `pymunk 7.4.0`, Chipmunk 2.4.1, cffi
2.1.1):

- Un juego de PyPex que usa pymunk directamente (una bola que cae y rebota
  sobre un segmento) funciona con `pypex run --headless --frames 60` sin
  ningún cambio en PyPex.
- `pypex export` **se detiene**, como debe, porque no conoce la licencia de
  la biblioteca nativa de pymunk:
  `El juego exportado llevaría bibliotecas sin su aviso de licencia… _chipmunk.abi3.so`.
  PyInstaller sí la había encontrado y empaquetado.

## 3. Propuesta en dos fases

### Fase 1: pymunk tal cual, también al exportar (pequeña)

1. Extra opcional: `pip install "pypex-engine[physics]"` instala
   `pymunk>=7.4,<8` (se fija la versión mayor porque pymunk cambió su API de
   6 a 7). `pip install pypex-engine` sigue sin pymunk.
2. `pypex export` conoce pymunk: añade sus avisos a `LICENCIAS/` y
   `AVISOS.txt` (pymunk y Chipmunk2D, MIT; cffi, MIT), con el mismo
   mecanismo que pygame-ce y SDL (D-054).
3. Una guía, «Física con pymunk», con un ejemplo (`examples/fisica`):
   crear el espacio, cuerpos y formas, avanzar en `update` y dibujar en
   `draw` con `px.graphics`.
4. La integración continua exporta ese ejemplo en Linux y Windows.

Así ya se pueden hacer juegos con física y compartirlos, sin API nueva en
PyPex.

### Fase 2: `px.physics`, una capa fina al estilo de PyPex

La capa existe para que la física se escriba como el resto de PyPex
(funciones, nombres de LÖVE, errores en español, píxeles y radianes), no para
esconder pymunk: quien necesite más lo tiene a mano.

```python
import pypex as px

def load():
    global world, ball
    world = px.physics.new_world(gravity_y=900)
    px.physics.new_edge(world, 0, 440, 640, 440)              # suelo fijo
    ball = px.physics.new_body(world, 320, 50)                 # dinámico
    px.physics.new_circle(ball, 20, density=1, restitution=0.8)

def update(dt):
    world.update(dt)

def draw():
    x, y = ball.get_position()
    px.graphics.circle("fill", x, y, 20)
```

| Pieza | Propuesta |
| --- | --- |
| Mundo | `new_world(gravity_x=0, gravity_y=0)`; `world.update(dt)` avanza con pasos fijos de 1/120 s (estable y repetible con `--headless`); `world.get_bodies()`. |
| Cuerpos | `new_body(world, x, y, kind="dynamic")` con `"dynamic"`, `"static"` o `"kinematic"`; `get_position`, `set_position`, `get_angle`, `get_velocity`, `set_velocity`, `apply_impulse`, `apply_force`, `destroy`. |
| Formas | `new_circle(body, radius, …)`, `new_rectangle(body, width, height, …)`, `new_polygon(body, points, …)`, `new_edge(world o body, x1, y1, x2, y2)`; parámetros por nombre `density`, `friction`, `restitution`, `sensor`. Cada forma guarda `data` para el juego (por ejemplo, `"moneda"`). |
| Choques | `world.set_callbacks(begin=…, end=…)` con funciones `begin(a, b)` que reciben las dos formas, como `World:setCallbacks` de LÖVE. |
| Consultas | `world.raycast(x1, y1, x2, y2)` y `world.query_point(x, y)`. |
| Ver las formas | `px.physics.debug_draw(world)` dibuja contornos: útil mientras se aprende. |
| Acceso avanzado | `world.get_space()` devuelve el `pymunk.Space`, como `px.graphics.get_surface()` devuelve la superficie de Pygame. |
| Sin pymunk | `px.physics` solo carga pymunk al usarse; si falta, un `ModuleNotFoundError` en español con el comando `pip install "pypex-engine[physics]"`. `import pypex` no cambia. |

Quedan para después: articulaciones (bisagras, cuerdas, muelles), que pymunk
ya tiene y se pueden usar con `get_space()`; y varios mundos con pasos
distintos.

## 4. Riesgos

- **Mantenedor único.** pymunk lo mantiene sobre todo una persona, aunque
  lleva casi veinte años activa. Fijar `<8` y la capa fina de la fase 2
  limitan el daño de un cambio grande.
- **Determinismo.** Con paso fijo y la misma versión, una simulación se
  repite igual; entre versiones de pymunk o sistemas puede variar un poco.
  Las pruebas comparan resultados con tolerancia, no píxel a píxel.
- **Tamaño del juego exportado.** Unos 3,5 MB más sin comprimir en Linux:
  la biblioteca nativa de pymunk ocupa 3,1 MB y la de cffi, 0,35 MB (medido
  el 16/12/2026). Poco al lado de los 38 MB de Invasores exportado, y solo
  en los juegos que importan pymunk: PyInstaller no lo incluye en los demás.

## 5. Pruebas previstas

- Sin pantalla: una bola cae y rebota hasta una altura esperada; una pila de
  cajas se queda quieta; un sensor avisa con `begin` y no empuja; con
  `--headless`, dos ejecuciones dan las mismas posiciones.
- Errores en español: forma sin cuerpo, densidad negativa, tipo de cuerpo
  desconocido, pymunk sin instalar.
- Exportación en la integración continua (Linux y Windows) con los avisos de
  licencia de pymunk, Chipmunk2D y cffi.

## 6. Para decidir (resuelto el 16/12/2026)

Respuestas del autor: fase 1 en 0.8 y fase 2 en 1.1; choques con
`world.set_callbacks`. Las preguntas eran:


1. ¿Se aprueban las dos fases, o solo la fase 1 (pymunk tal cual, también
   al exportar)?
2. ¿La fase 1 puede adelantarse a una 0.8 antes de la 1.0? No cambia la API
   de PyPex, solo añade un extra opcional y la exportación.
3. ¿Choques con `world.set_callbacks` (como LÖVE) o con funciones del juego
   (`begincontact(a, b)`, como `keypressed`)? La propuesta es la primera,
   porque un juego puede tener más de un mundo.
