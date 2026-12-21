# Luciérnaga

Pinball en un jardín de noche, hecho con `px.physics` (desde 0.11, D-072): la
bola es una luciérnaga que alumbra lo que tiene cerca, las palas son hojas,
los rebotadores son setas y las dianas, flores que se abren. Se construye paso
a paso en el [tutorial de Luciérnaga](../../docs/tutorial/luciernaga.md).

```bash
pip install "pypex-engine[physics]"
python games/pinball/main.py
```

| Acción | Teclado | Ratón | Mando |
| --- | --- | --- | --- |
| Hoja izquierda | `←` o `A` | botón izquierdo | `LB`, cruceta izquierda o `X` |
| Hoja derecha | `→` o `D` | botón derecho | `RB`, cruceta derecha o `B` |
| Lanzar: mantener carga, soltar lanza | `Espacio` o `↓` | botón izquierdo | `A` |
| Sacudir el jardín, una vez por segundo | `↑` o `W` | — | `Y` o cruceta arriba |
| Empezar | `Espacio` o `Enter` | clic | `A` o `Start` |
| Pantalla completa | `F11` | — | — |
| Pausa: poner y quitar | `Escape` | — | `Start` |
| En la pausa: empezar de nuevo, volver al inicio | `R`, `Q` | — | `Y`, `Back` |
| Salir | `Escape` en la portada | — | — |

## Reglas

- Tres luciérnagas por partida. Si una se pierde en los 8 segundos después de
  lanzarla, se rescata; una vez por luciérnaga.
- Seta, 50 puntos; zarza (los triángulos), 10; flor que se abre, 100. El
  molinillo solo desvía.
- Con las seis flores abiertas: 1000 puntos, el multiplicador sube uno (hasta
  ×5) y sale otra luciérnaga, hasta tres a la vez. Las flores se cierran y
  se puede repetir.
- Al perder la última luciérnaga que vuela, el multiplicador vuelve a ×1.
- El récord se guarda con `px.save`.

## Estructura

`main.py` es todo el juego, y enseña estas piezas de `px.physics`:

| Pieza | Dónde |
| --- | --- |
| Paredes con `new_edge` | `WALLS` y `build` |
| Palas: cuerpos `"kinematic"` que giran con `set_angular_velocity` | `new_leaf` y `move_leaves` |
| Molinillo: cuerpo `"dynamic"` con `new_revolute_joint` | `build` |
| Choques con `set_callbacks` y `data` | `touch` y `hit` |
| Límite de velocidad, para no atravesar paredes | `follow` |

Además usa el modo de mezcla `"add"` y `draw(..., color=)` para las luces, `set_pan` para que cada
sonido venga de su lado, partículas, `push`/`rotate` y `px.save`.

- `assets/`: siete PNG originales, ver su [`README.md`](assets/README.md).
- `sounds/`: siete WAV originales, ver su [`README.md`](sounds/README.md).

## Exportar

```bash
pip install "pypex-engine[export,physics]"
pypex export games/pinball
```
