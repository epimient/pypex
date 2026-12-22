# Instrucciones para agentes de IA

Este juego usa [PyPex](https://epimient.github.io/pypex/), un motor 2D en
Python. El código está en `main.py`.

## Cómo es un juego de PyPex

- Funciones normales, sin clases que heredar: `load()` carga imágenes y
  sonidos, `update(dt)` mueve cosas y `draw()` dibuja. `px.run(...)` va al final.
- `dt` son los segundos desde el fotograma anterior: multiplica las
  velocidades por `dt`.
- PyPex abre la ventana y lleva el bucle. No uses `pygame.init()`,
  `pygame.event.get()` ni `pygame.display.flip()`.
- Los colores van de 0 a 1. Las rutas (`"assets/player.png"`) parten de la
  carpeta de `main.py`.
- Las funciones que cambian una variable de fuera necesitan `global`.

## Antes de usar una función

No supongas nombres de Pygame ni de LÖVE. Compruébalos con la herramienta `api`
del servidor `pypex mcp`, con `python -c "import pypex as px; help(px.graphics)"`
o en <https://epimient.github.io/pypex/llms.txt>.

## Después de cada cambio

```bash
pypex doctor .
pypex run . --headless --frames 60 --seed 1 --screenshot captura.png
```

Para probar los controles, pulsa teclas en fotogramas concretos:
`--press right@1+60 --press space@20` (derecha 60 fotogramas, espacio en el 20).

Mira la captura y bórrala. Las teclas simuladas no reaccionan a la partida y no
hay sonido: di qué partes no has podido probar y pide a la persona que juegue.
