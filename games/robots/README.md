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
| Moverse por los menús | flechas o `W` `S` (`A` `D` cambian la dificultad) | | cruceta o palanca (a los lados, cambia la opción) |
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
  DIFICULTAD de la máquina (Fácil, Normal o Difícil), OBJETOS (Sí o No),
  CONTROLES y SALIR.
- **Pausa** (`Escape` o `Start` en la pelea): SEGUIR, REVANCHA y MENÚ
  PRINCIPAL.
- **Final de la pelea:** REVANCHA o MENÚ PRINCIPAL.

## Objetos

Cada 6 a 10 segundos cae un objeto del cielo (como mucho dos a la vez). Se
coge pasando por encima, si no llevas otro, y cambia lo que hacen los dos
botones de golpe. Si nadie lo coge, parpadea y desaparece a los 12 s; si
pierdes una vida, pierdes el objeto.

| Objeto | Qué hace | Usos |
| --- | --- | --- |
| Espada | Golpes con 18 px más de alcance y más daño (+3 %, +5 % el fuerte). | 10 golpes |
| Pistola láser | Dispara un rayo verde (5 %); con golpe fuerte, uno grande (9 %) que empuja más. | 8 disparos |
| Bomba | Se lanza en arco y explota al tocar un robot o el suelo, o a los 2 s: 16 % y un buen empujón a todos los cercanos, también a quien la lanzó. | 1 |

La máquina va a por un objeto si lo tiene más cerca que a ti, dispara cuando
estás a su altura, lanza la bomba a media distancia y con la espada golpea
desde más lejos.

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
  Los objetos están en `ITEMS`; `update_items` los hace caer y coger y mueve
  rayos y bombas, y `hurt` aplica el daño y el retroceso de cualquier golpe.
- `assets/`: cinco PNG originales (dos robots y tres objetos), ver su
  `README.md`.
- `sounds/`: ocho WAV originales, ver su `README.md`.

Faltan poderes, más robots y escenarios, y hasta 4 jugadores.
