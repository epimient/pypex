# Polvareda

Carreras de motos vistas de lado, hechas con los muelles y motores de
`px.physics` (desde 0.12, D-075; desde 0.13, `group`, D-076): tres circuitos, tres rivales, saltos,
volteretas que cargan el turbo y el mejor tiempo de cada circuito. Se construye
paso a paso en el [tutorial de Polvareda](../../docs/tutorial/polvareda.md).

```bash
pip install "pypex-engine[physics]"
python games/motocross/main.py
```

| Acción | Teclado | Mando |
| --- | --- | --- |
| Gas | `↑` o `W` | `A` o gatillo derecho |
| Freno y marcha atrás | `↓` o `S` | `B` o gatillo izquierdo |
| Inclinar la moto | `←` `→` o `A` `D` | palanca izquierda o cruceta |
| Saltar: mantener carga, soltar salta | `Espacio` | `RB` |
| Turbo | `Mayúsculas` | `X` |
| Elegir circuito | `←` `→` en la portada | cruceta |
| Empezar y seguir | `Espacio` o `Enter` | `A` o `Start` (en la carrera, `Start` es la pausa) |
| Repetir la carrera | `R` | `Y` |
| Pausa: poner y quitar | `Escape` | `Start` |
| En la pausa: volver a la portada | `Q` | `Back` |
| Salir | `Escape` en la portada | — |
| Pantalla completa | `F11` | — |

## Reglas

- Gana quien llega primero a la meta. Las motos no chocan entre sí.
- En el suelo, el piloto mantiene la moto paralela a la pista. En el aire la
  colocas tú: un toque corrige un poco, mantener gira cada vez más rápido hasta
  dar la voltereta y, al soltar, se queda como la has puesto.
- Una marca en el suelo enseña dónde vas a caer y tu inclinación: en verde,
  caerás limpio.
- Un salto cargado del todo (0,4 segundos) sube más y empuja hacia delante.
  Los troncos hay que saltarlos: frenan la moto o la tiran.
- Si el casco toca el suelo, caída: 1,5 segundos perdidos.
- Turbo: se sale con el 30 % del depósito. Aterrizar limpio, paralelo a la pista
  y tras 0,4 segundos de vuelo, da del 3 % al 10 %, más cuanto más largo el vuelo;
  una voltereta entera, un 40 %.
  Empuja hacia donde apunta la moto, también en el aire.
- Los rivales cumplen las mismas reglas. Son más rápidos en cada circuito, y dos
  de ellos fallan algún tronco.
- El mejor tiempo de cada circuito se guarda con `px.save`.

## Estructura

| Archivo | Qué hay |
| --- | --- |
| `main.py` | Pantallas, carrera, entrada, marcador y dibujo. |
| `moto.py` | Toda la física: `build_track`, la clase `Bike` y el piloto automático. |
| `circuitos.py` | Los circuitos: piezas (`ramp`, `hill`, `slope`, `bumps`, `log`), colores y nivel. |

La moto es un chasis, dos brazos con `new_revolute_joint`, dos ruedas y dos
muelles con `new_spring_joint`; las ruedas giran con `set_motor`. Todas las
motos comparten mundo y pista, y se cruzan sin chocar porque sus piezas van en
el mismo grupo, `group="motos"` (desde PyPex 0.13). El motor es una sola
grabación en bucle que sube de tono con la velocidad, con `set_pitch` en cada
fotograma (desde PyPex 0.13). El color de cada una es `draw(..., color=)` sobre una carrocería blanca.

Para otro circuito, añade una entrada a `TRACKS`. La inclinación de una cuesta
no debe pasar de unos 35 grados: con más, la moto no arranca desde parada.

- `assets/`: cuatro PNG originales, ver su [`README.md`](assets/README.md).
- `sounds/`: nueve WAV originales, ver su [`README.md`](sounds/README.md).

## Exportar

```bash
pip install "pypex-engine[export,physics]"
pypex export games/motocross
```
