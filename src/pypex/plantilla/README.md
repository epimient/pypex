# Mi juego

Proyecto creado con `pypex new`. Es un juego mínimo que ya funciona: un
personaje que se mueve con las flechas o con WASD. Pulsa Escape para salir.

## Ejecutarlo

Con el entorno virtual de PyPex activado, dentro de esta carpeta:

```bash
pypex run            # o bien: python main.py
pypex run --watch    # se reinicia solo cada vez que guardas un archivo
pypex run --stats    # muestra FPS y milisegundos encima del juego
pypex doctor .       # revisa el proyecto y dice qué falla y cómo arreglarlo
```

Si `pypex` no se encuentra, usa `python -m pypex run`.

## Qué hace cada función de `main.py`

| Función | Cuándo la llama PyPex |
| --- | --- |
| `load()` | Una vez, con la ventana ya abierta. Carga aquí imágenes y sonidos. |
| `update(dt)` | En cada fotograma. `dt` son los segundos desde el anterior: multiplica las velocidades por `dt`. |
| `draw()` | En cada fotograma, después de `update`, con la pantalla ya limpia. |
| `keypressed(key)` | Una vez al pulsar una tecla. |

Hay más: `keyreleased(key)`, `mousepressed(x, y, button)` y
`mousereleased(x, y, button)`. Todas son opcionales.

## Archivos

- `main.py`: el juego.
- `AGENTS.md`: instrucciones para un agente de IA que te ayude con el juego. Si
  no usas ninguno, puedes borrarlo.
- `assets/player.png`: la imagen del personaje. Cámbiala por la tuya (mismo
  nombre) o carga otra con `px.graphics.new_sprite("assets/otra.png")`.

## Siguientes pasos

La guía de inicio rápido, la referencia de la API y los tutoriales (Invasores,
Brinco y Fortín) están en la carpeta `docs/` del repositorio de PyPex.
