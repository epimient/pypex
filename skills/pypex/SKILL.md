---
name: pypex
description: Crea, modifica, depura y comprueba juegos 2D con PyPex, un motor en Python que se importa como pypex (paquete pypex-engine). Úsala cuando el código tenga «import pypex as px» o px.run(), cuando se pida un juego con PyPex o cuando pypex doctor o pypex run den un error. No sirve para Pygame solo, LÖVE ni Godot.
---

# Juegos con PyPex

PyPex abre la ventana, lleva el bucle y llama a las funciones del juego. Un
juego es un `main.py` con funciones normales. Responde en el idioma de la
persona; los mensajes del motor están en español.

## El contrato en un ejemplo

```python
import pypex as px

WIDTH, HEIGHT = 640, 480
SPEED = 200  # píxeles por segundo


def load():
    global x, coins
    x = 300
    coins = 0


def update(dt):
    global x
    if px.keyboard.is_down("right", "d"):
        x += SPEED * dt
    if px.keyboard.is_down("left", "a"):
        x -= SPEED * dt
    x = min(max(x, 0), WIDTH - 40)


def draw():
    px.graphics.set_color(1, 0.8, 0.2)
    px.graphics.rectangle("fill", x, 400, 40, 40)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Monedas: {coins}", 16, 12)


def keypressed(key):
    if key == "escape":
        px.quit()


px.run("Mi juego", WIDTH, HEIGHT)
```

- `load()` se llama una vez con la ventana abierta. Carga ahí imágenes, fuentes
  y sonidos: fuera de `px.run()` no hay ventana.
- `update(dt)` cambia el estado; `draw()` solo dibuja. `dt` va en segundos:
  multiplica por él las velocidades y descuenta con él los tiempos.
- Una pulsación (saltar, disparar, elegir) va en `keypressed(key)`; mantener una
  tecla, en `px.keyboard.is_down(...)` dentro de `update`.
- Los colores van de 0 a 1 y el color fijado sigue activo hasta el siguiente
  `set_color`. El origen está arriba a la izquierda y la `y` crece hacia abajo.
- Las rutas parten de la carpeta de `main.py`.
- No crees tu propio bucle ni llames a `pygame.init()`, `pygame.event.get()` o
  `pygame.display.flip()`: se quedarían con los eventos del motor.

## Flujo de trabajo

1. **Mira lo que hay.** Lee `main.py`, `AGENTS.md` y la lista de recursos. Si no
   hay juego, créalo con `pypex new carpeta`. Comprueba la versión con
   `pypex version`: cada función dice desde cuál existe.
2. **Consulta la API antes de escribir.** No supongas nombres de Pygame ni de
   LÖVE. Por orden de preferencia:
   - la herramienta `api` del servidor `pypex mcp`, que lee la versión instalada;
   - `python -c "import pypex as px; help(px.graphics)"`;
   - <https://epimient.github.io/pypex/llms.txt>, que puede ir por delante de la
     versión instalada.
3. **Haz el cambio más pequeño que se pueda probar.** Conserva las funciones y
   el estilo del juego. No añadas clases, escenas ni módulos si no se piden.
4. **Comprueba después de cada cambio** con las herramientas `doctor` y `run`, o:

   ```bash
   pypex doctor carpeta
   pypex run carpeta --headless --frames 60 --seed 1 --screenshot captura.png
   ```

   Abre la captura y mírala: que no falle no significa que se vea bien.
   Para probar los controles, añade `--press tecla@N+M` (pulsa en el fotograma
   `N` durante `M`; desde 0.14), por ejemplo `--press right@1+60 --press space@20`.
5. **Di lo que no has probado.** Las teclas simuladas no reaccionan a la partida,
   no hay ratón, mando ni sonido, y el `dt` es fijo. Pide a la persona que juegue y dile qué debe mirar.

## Qué módulo usar

| Necesidad | Módulo |
| --- | --- |
| Dibujar, texto, imágenes, cámara, animaciones, partículas | `px.graphics` |
| Teclado, ratón, mando | `px.keyboard`, `px.mouse`, `px.gamepad` |
| Un mismo control en teclado y mando | `px.input` |
| Sonidos y música | `px.audio` |
| Choques entre rectángulos | `px.Rect` y `overlaps` |
| Niveles de mosaicos, no atravesar muros, buscar un camino | `px.tilemap` |
| Cuerpos que caen, muelles, bisagras (extra `physics`) | `px.physics` |
| Varias pantallas en archivos separados y pausa | `px.scene` |
| Guardar récord u opciones | `px.save` |
| Pantalla completa, tamaño, tiempo | `px.window`, `px.timer` |

Empieza con una variable `state` (`"title"`, `"play"`, `"pause"`, `"result"`) y
pasa a `px.scene` solo cuando un archivo se quede pequeño.

## Fallos habituales

| Señal | Causa |
| --- | --- |
| `UnboundLocalError` en `update` | Falta `global` para la variable que cambias. |
| La pantalla sale vacía | `draw` mal escrito, o dibujas en `update`: la pantalla se limpia después. |
| Todo sale teñido | Falta volver a `set_color(1, 1, 1)`. |
| Va más rápido en otro equipo | Falta multiplicar por `dt`. |
| Algo falla al borrar enemigos | Se cambia la lista mientras se recorre: crea una lista nueva. |
| «solo funciona con el juego en marcha» | Cargas recursos fuera de `load()`. |

Lee el mensaje entero: PyPex señala la línea del juego y sugiere el nombre
correcto.

## Cuidados

- Crea recursos propios o de licencia libre y apunta su origen. No copies
  personajes, niveles ni arte de otro juego.
- No instales el paquete `pypex` de PyPI: es otro proyecto. El motor es
  `pypex-engine`.
- No publiques ni exportes el juego si no te lo piden. `pypex export` crea la
  versión para compartir.
- Para menús, marcadores, foco y accesibilidad usa la skill `pypex-ux-ui`.
