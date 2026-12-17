# Batalla de robots

Juego de ejemplo de lucha en plataformas para dos jugadores en el mismo PC
(desde 0.9). Dos robots de chatarra se pelean en un desguace: cada golpe sube
el porcentaje del rival y, cuanto más alto, más lejos sale volando. Quien sale
de la pantalla pierde una vida.

```bash
python games/robots/main.py
```

| Acción | Naranja (teclado) | Azul (teclado) | Mando (1 naranja, 2 azul) |
| --- | --- | --- | --- |
| Moverse | `A` `D` | flechas | palanca izquierda o cruceta |
| Saltar (y saltar otra vez en el aire) | `W` | `↑` | `A` o `Y` |
| Bajar de una plataforma fina | `S` | `↓` | palanca o cruceta abajo |
| Golpe normal | `G` | `K` | `X` |
| Golpe fuerte | `H` | `L` | `B` |
| Empezar, revancha | `Espacio` o `Enter` | | `Start` o `A` |
| Pantalla completa | `F11` | | — |
| Salir | `Escape` o cerrar la ventana | | — |

Se juega con dos personas en un teclado, con dos mandos o con uno de cada. El
botón `A` es siempre el de abajo (en un mando de Switch lleva la letra B).

## Reglas

- Tres vidas por robot. Gana el último que conserve alguna.
- El golpe normal es rápido y hace 4 %; el fuerte tarda en salir (se ve un
  círculo que se cierra), hace 12 % y lanza mucho más. Un golpe normal
  interrumpe uno fuerte que se está preparando.
- El retroceso crece con el porcentaje: el golpe fuerte saca de la pantalla
  desde un 130 % en el centro, o un 75 % junto al borde. Al salir volando se
  puede volver con el salto en el aire.
- Al volver, el robot parpadea y no recibe golpes durante 1,5 s.

## Estructura

- `main.py`: todo el juego. Los ajustes están arriba: física, plataformas
  (`FLOOR` maciza y `LEDGES` finas) y golpes (`ATTACKS`, con tiempos, daño y
  retroceso). `move` mueve a cada robot, `check_hits` y `strike` resuelven los
  golpes y `lose_stock` las vidas.
- `assets/`: dos PNG originales, ver su `README.md`.
- `sounds/`: cinco WAV originales, ver su `README.md`.

Es la primera parte. Faltan objetos (espada, pistola láser, bomba), poderes,
más robots y escenarios, y hasta 4 jugadores.
