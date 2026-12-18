# Noche de titanes

Juego de ejemplo de lucha en plataformas (desde 0.9), para jugar solo
contra la máquina o entre dos en el mismo PC. Cuatro titanes de chatarra,
cada uno con su poder, se pelean de noche en un desguace: cada golpe sube el porcentaje del rival y,
cuanto más alto, más lejos sale volando. Quien sale de la pantalla pierde
una vida. La carpeta se llama `robots`.

```bash
python games/robots/main.py
```

Para construirlo paso a paso, sigue el
[tutorial de Noche de titanes](../../docs/tutorial/titanes.md).

| Acción | Jugador 1 (teclado) | Jugador 2 (teclado) | Mando (1 y 2) |
| --- | --- | --- | --- |
| Moverse | `A` `D` | flechas | palanca izquierda o cruceta |
| Saltar (y otra vez en el aire) | `W` | `↑` | `A` |
| Bajar de una plataforma fina | `S` | `↓` | palanca o cruceta abajo |
| Golpe normal | `G` | `K` | `X` |
| Golpe fuerte | `H` | `L` | `B` |
| Poder | `Y` | `O` | `Y` |
| Moverse por los menús | flechas o `W` `S` (`A` `D` cambian la opción) | | cruceta o palanca |
| Aceptar | `Enter` o `Espacio` | | `A` o `Start` |
| Volver, pausa en la pelea | `Escape` | | `B` o `Back`; en la pelea, `Start` |
| Pantalla completa | `F11` | | — |
| Salir | «SALIR» en el menú, `Escape` en la portada o cerrar la ventana | | — |

Contra la máquina, tu robot responde a las dos filas de teclas. Dos personas
juegan en un teclado, con dos mandos o con uno de cada. El botón `A` es
siempre el de abajo (en un mando de Switch lleva la letra B). Si el mando
vibra, se nota cada golpe fuerte que recibes y, más fuerte, cada vida que
pierdes.

## Titanes

| Robot | Estilo | Poder (botón de poder, recarga) |
| --- | --- | --- |
| Tuerca | Equilibrado, con orugas. | **Embestida** (4 s): carga recta hacia delante, 8 %. Sirve para volver al escenario. |
| Voltio | Rápido, con bobina en la cabeza. | **Descarga** (5 s): campo eléctrico de 44 px que lanza hacia arriba, 10 %. Casi flota mientras descarga. |
| Yunque | Pesado: vuela menos (peso 1,35) y pega un 25 % más, pero corre y salta menos. | **Pisotón** (5 s): salta, cae en picado y al tocar suelo suelta una onda de 66 px, 15 %. |
| Hélice | Ligero: corre más y tiene dos saltos en el aire, pero vuela más (peso 0,8). | **Hélice** (3,5 s): sube girando y golpea hacia arriba, 6 %. Sirve para volver. |

**Presentación del poder.** Al usarlo, el juego para medio segundo y cruza
la pantalla una franja con el titán en grande, el nombre del poder y una de
sus frases («¡Alto voltaje!», «¡Peso pesado!»…). Se quita en el menú.

**Onomatopeyas.** Cada golpe suelta una palabra de cómic que sube y se
apaga: «¡PAF!» o «¡TOC!» en los normales, «¡CLANK!» o «¡CRASH!» en los
fuertes, y la suya para el láser, la bomba, el pisotón, el vapor y cada
poder.

Antes de cada pelea, cada jugador elige su titán; la máquina elige otro al
azar. La barra bajo el porcentaje es la recarga del poder: brilla cuando está
listo. Un golpe recibido corta el poder.

## Arenas

| Arena | Cómo es | Truco |
| --- | --- | --- |
| Desguace | Pilas de chatarra bajo la luna. Plataforma ancha y tres finas. | Ninguno: la arena clásica. |
| Azotea | Un tejado entre rascacielos. Plataforma más estrecha. | La fina de arriba es un andamio colgado que va y viene, y lleva consigo a quien esté encima. |
| Fundición | Chimeneas y metal fundido. Plataforma más ancha y dos finas. | Dos rejillas en el suelo echan un chorro de vapor por turnos cada 5 s: brillan un segundo antes y lanzan hacia arriba (8 %). La máquina se aparta. |

Al empezar la pelea, su nombre sale arriba un momento. La cámara se acerca
cuando los robots pelean juntos y se aleja cuando se separan; con TEMBLOR en
«No» se queda quieta.

## Marcador

Abajo, una tarjeta por jugador sobre fondo oscuro: retrato del titán (con
cara de golpeado si le dan), «J1», «J2» o «CPU», nombre, vidas, objeto con
sus usos, porcentaje grande con sombra (tiembla al recibir un golpe) y la
barra del poder, que dice «¡PODER LISTO!» cuando se puede usar. Abajo de
cada pantalla, las teclas y botones que valen ahí.

## Menús

- **Portada** «Noche de titanes»: `Enter` o `Start` abre el menú.
- **Menú principal:** 1 JUGADOR (contra la máquina), 2 JUGADORES,
  DIFICULTAD de la máquina (Fácil, Normal o Difícil), ARENA (una de las
  tres o «Al azar»; se ve de fondo al cambiarla), OBJETOS (Sí o No),
  TEMBLOR DE PANTALLA (Sí o No, por si marea; también quita el zoom), PRESENTACIÓN DEL PODER (Sí o
  No), CÓMO SE JUEGA y SALIR.
  La opción elegida lleva una franja y, debajo, una frase dice qué hace.
- **Cómo se juega:** cuatro páginas (objetivo, controles con las teclas y
  botones dibujados, titanes y poderes, objetos y arenas) que se pasan con
  izquierda y derecha, o con `Enter` o `A`.
- **Elige tu titán:** después de 1 o 2 jugadores.
- **Pausa** (`Escape` o `Start` en la pelea): SEGUIR, REVANCHA, ELEGIR
  ROBOT y MENÚ PRINCIPAL.
- **Final de la pelea:** REVANCHA, ELEGIR ROBOT o MENÚ PRINCIPAL.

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
  Los titanes están en `ROBOTS` y sus poderes en `POWERS` (`use_power`,
  `power_motion` y `check_power`). Las arenas están en `ARENAS`:
  `set_arena` pone su `FLOOR` y sus `LEDGES`, y `update_arena` mueve el
  andamio y los chorros (`VENT`). Los objetos están en `ITEMS`; `update_items` los hace caer y coger y mueve
  rayos y bombas, y `hurt` aplica el daño y el retroceso de cualquier golpe.
- `assets/`: siete PNG originales (cuatro robots y tres objetos), hechos
  con un sistema visual común; ver su `README.md`.
- `sounds/`: diez WAV originales, ver su `README.md`.

Faltan hasta 4 jugadores.
