# Noche de titanes

Juego de ejemplo de lucha en plataformas (desde 0.9), para jugar solo
contra la máquina o entre dos en el mismo PC. Dos robots de chatarra se
pelean de noche en un desguace: cada golpe sube el porcentaje del rival y,
cuanto más alto, más lejos sale volando. Quien sale de la pantalla pierde
una vida. La carpeta se llama `robots`.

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
| Moverse por los menús | flechas o `W` `S` (`A` `D` cambian la dificultad) | | cruceta o palanca |
| Aceptar | `Enter` o `Espacio` | | `A` o `Start` |
| Volver, pausa en la pelea | `Escape` | | `B` o `Back`; en la pelea, `Start` |
| Pantalla completa | `F11` | | — |
| Salir | «SALIR» en el menú, `Escape` en la portada o cerrar la ventana | | — |

Contra la máquina, el robot azul lo lleva ella y tú puedes usar cualquiera
de los dos juegos de teclas. Dos personas juegan en un teclado, con dos
mandos o con uno de cada. El
botón `A` es siempre el de abajo (en un mando de Switch lleva la letra B).

## Menús

- **Portada** «Noche de titanes»: `Enter` o `Start` abre el menú.
- **Menú principal:** 1 JUGADOR (contra la máquina), 2 JUGADORES,
  DIFICULTAD de la máquina (Fácil, Normal o Difícil), CONTROLES y SALIR.
- **Pausa** (`Escape` o `Start` en la pelea): SEGUIR, REVANCHA y MENÚ
  PRINCIPAL.
- **Final de la pelea:** REVANCHA o MENÚ PRINCIPAL.

## Reglas

- Tres vidas por robot. Gana el último que conserve alguna.
- El golpe normal es rápido y hace 4 %; el fuerte tarda en salir (se ve un
  círculo que se cierra), hace 12 % y lanza mucho más. Un golpe normal
  interrumpe uno fuerte que se está preparando.
- El retroceso crece con el porcentaje: el golpe fuerte saca de la pantalla
  desde un 130 % en el centro, o un 75 % junto al borde. Al salir volando se
  puede volver con el salto en el aire.
- Al volver, el robot parpadea y no recibe golpes durante 1,5 s.
- La máquina persigue, salta a las plataformas, golpea cuando estás cerca
  (más golpes fuertes cuando tienes más de 80 %) y vuelve al escenario si la
  lanzan. Tras cada golpe espera un poco, para que se le pueda ganar: entre
  0,55 y 0,9 s en Fácil, 0,25 y 0,5 s en Normal y 0,08 y 0,2 s en Difícil.

## Estructura

- `main.py`: todo el juego. Los menús son listas en `MENUS`; `confirm`,
  `back` y `navigate` los manejan y la dificultad está en `LEVELS`. Los
  ajustes de la pelea están arriba: física, plataformas
  (`FLOOR` maciza y `LEDGES` finas) y golpes (`ATTACKS`, con tiempos, daño y
  retroceso). `move` mueve a cada robot, `check_hits` y `strike` resuelven los
  golpes y `lose_stock` las vidas. `think` es la máquina: cada fotograma
  decide moverse, saltar, bajar o golpear, y lo guarda en `robot["cpu"]`
  para que `move` lo use como si viniera del teclado.
- `assets/`: dos PNG originales, ver su `README.md`.
- `sounds/`: cinco WAV originales, ver su `README.md`.

Es la primera parte. Faltan objetos (espada, pistola láser, bomba), poderes,
más robots y escenarios, y hasta 4 jugadores.
