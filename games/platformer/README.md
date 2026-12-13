# Brinco (en construcción)

Juego de plataformas de referencia de PyPex 0.2. El diseño aprobado está en
[`docs/diseno-plataformas.md`](../../docs/diseno-plataformas.md) y el avance, en
[`docs/plan-0.2.md`](../../docs/plan-0.2.md).

```bash
source .venv/bin/activate
python games/platformer/main.py
```

Controles: flechas o `A`/`D` para correr; espacio, flecha arriba o `W` para
saltar (mantener para saltar más alto); `Escape` para salir.

## Estado

| Pieza | Estado |
| --- | --- |
| Nivel 1 (`levels/1.txt`) y mosaicos | Hecho (P02-03): se dibuja la primera pantalla. |
| Cámara | Hecho (P02-04): las flechas mueven el punto que sigue la cámara; el marcador queda fijo. |
| Personaje, enemigos, monedas y animaciones | Hecho (P02-05): el personaje corre y se gira con las flechas; monedas, enemigo y meta animados. Sin física todavía: camina sobre su fila. |
| Movimiento y choques con el escenario | Hecho (P02-06): correr, saltar (altura variable, margen al borde y salto anticipado), suelo, techos y paredes. Al caer por un hueco reaparece al principio. |
| Reglas, niveles 2 y 3, pantallas y sonido | Pendiente (P02-07). |

## Organización

- `main.py`: todo el juego, como en Invasores.
- `levels/`: niveles como texto (formato en la sección 7 del diseño).
- `assets/`: imágenes originales y `generate_assets.py`, que las crea.
