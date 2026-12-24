# PyPex

**Motor 2D en Python, sencillo.** Escribes tres funciones,
`load`, `update(dt)` y `draw`, y PyPex se encarga de la ventana, el bucle, el
teclado, el ratón, las imágenes y el sonido. Funciona sobre
[pygame-ce](https://pypi.org/project/pygame-ce/). La documentación, en
español, está en [epimient.github.io/pypex](https://epimient.github.io/pypex/):
[inicio rápido](https://epimient.github.io/pypex/docs/inicio-rapido/),
[tutoriales](https://epimient.github.io/pypex/docs/tutorial/),
[publica tu juego](https://epimient.github.io/pypex/docs/publica-tu-juego/) y
[referencia de la API](https://epimient.github.io/pypex/docs/referencia/). El código está en
[github.com/epimient/pypex](https://github.com/epimient/pypex).

> Versión 0.15, beta. Probada en Linux y Windows con Python 3.10 a 3.14
> (pruebas automáticas; en Windows aún sin jugar a mano). macOS sin comprobar.

## Instalación

```bash
python -m pip install pypex-engine
```

El paquete se llama `pypex-engine` (en PyPI, `pypex` es otro proyecto), pero
en tu código es `import pypex` y el comando es `pypex`.

## Tu primer juego en un minuto

```bash
pypex new mi_juego      # crea main.py, README.md, AGENTS.md y assets/player.png
pypex run mi_juego      # lo abre; mueve al personaje con las flechas
```

Un juego de PyPex es un archivo como este:

```python
import pypex as px

x = 300

def update(dt):
    global x
    if px.keyboard.is_down("right"):
        x += 200 * dt
    if px.keyboard.is_down("left"):
        x -= 200 * dt

def draw():
    px.graphics.set_color(1, 0.8, 0.2)
    px.graphics.rectangle("fill", x, 220, 40, 40)
    px.graphics.print("Flechas para moverte", 10, 10)

px.run("Mi juego", 640, 480)
```

## Qué incluye

- **Gráficos:** imágenes, formas, texto, colores, cámara (`translate`),
  animaciones por fotogramas y partículas.
- **Entrada:** teclado, ratón y mandos (Xbox, PlayStation, Switch y
  genéricos), por consulta (`px.keyboard.is_down`, `px.gamepad.is_down`) o
  por aviso (`keypressed`, `mousepressed`, `gamepadpressed`).
- **Sonido:** efectos y música (`px.audio`).
- **Mapas de mosaicos** desde texto, con choques y búsqueda de caminos
  (`px.tilemap`).
- **Escenas opcionales** para repartir un juego en un archivo por pantalla:
  `px.scene.switch`, `push` y `pop` para la pausa.
- **El comando `pypex`:** `new`, `run` (con `--watch` para reiniciar al
  guardar, `--stats`, `--profile`, `--headless`, `--screenshot`, `--seed`),
  `doctor` para diagnosticar el entorno y el proyecto, `export` y `version`.
- **Ventana y tiempo:** pantalla completa sin deformar el juego, título y
  tamaño (`px.window`); tiempo de juego y FPS (`px.timer`). Imágenes que
  giran y se escalan; texto escrito (`textinput`) y rueda del ratón. Desde
  0.7: grosor de línea, recorte, modos de mezcla (`"add"` para luces) e
  icono de la ventana. Desde 0.8: ventana al doble y nítida sin cambiar las
  coordenadas del juego (`px.window.set_scale`).
- **Guardar partidas** en la carpeta del usuario, sin que un cierre a medias
  las estropee (`px.save`).
- **Física opcional** (`px.physics`, desde 0.11): cosas que caen, ruedan,
  rebotan y se apilan, cuerdas, bisagras y, desde 0.12, muelles y motores. Se instala con
  `pip install "pypex-engine[physics]"`, también se exporta, y tiene tres
  juegos de ejemplo con tutorial: Derribo, Luciérnaga y Polvareda.
- **Nueve juegos de ejemplo con tutorial,** del más sencillo al más
  completo: Invasores, Brinco (plataformas), Fortín (defensa de torres),
  Derribo (física) y, desde 0.9, Noche de titanes (lucha en plataformas
  contra la máquina o entre dos, con poderes) y, desde 0.10, The Blood Hunt
  (supervivencia contra hordas). Desde 0.11, Luciérnaga
  (un pinball), desde 0.12, Polvareda (carreras de motos), y desde 0.15, Guardianes del
  Reino Antiguo (combate por turnos escrito con clases).
- **`pypex export`:** tu juego en una carpeta y un `.zip` que se abren sin
  instalar Python, en Linux y Windows, con los avisos de licencia ya puestos.
  Se instala con `pip install "pypex-engine[export]"`; guía hasta itch.io en
  [publica tu juego](https://epimient.github.io/pypex/docs/publica-tu-juego/).
- **Errores en español** que señalan la línea de tu juego y sugieren el
  nombre correcto («¿Quisiste decir…?»).

## Inspiración

La forma de trabajar con tres funciones se inspira en [LÖVE](https://love2d.org),
el motor 2D de Lua. PyPex es independiente y no contiene código de LÖVE.

## Licencia

El motor es **MPL-2.0**. **Tu juego puede tener la licencia que quieras**,
también privativa, y puedes venderlo. Solo si distribuyes archivos de PyPex,
modificados o no, debes ofrecer su código. La plantilla que crea
`pypex new` es 0BSD: es tuya sin obligaciones. La fuente por defecto, Noto
Sans Bold, es OFL-1.1. Los avisos de terceros van en el paquete
(`THIRD_PARTY_NOTICES.md`).

© 2026 Eduardo Pimienta León.
