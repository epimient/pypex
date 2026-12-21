# Brinco

Juego de plataformas de referencia de PyPex 0.2: corre, salta, recoge monedas,
pisa escarabajos y llega a la bandera en tres niveles. El diseño aprobado está
en [`docs/diseno-plataformas.md`](../../docs/diseno-plataformas.md).

```bash
source .venv/bin/activate
python games/platformer/main.py
```

| Acción | Teclas | Mando (desde 0.7) |
| --- | --- | --- |
| Correr | flechas o `A` / `D` | palanca izquierda o cruceta |
| Saltar (mantener para saltar más alto) | `Espacio`, flecha arriba o `W` | `A` |
| Empezar / volver al inicio | `Espacio` o `Enter` | `A` o `Start` |
| Pantalla completa | `F11` | — |
| Pausa: poner y quitar | `Escape` | `Start` |
| En la pausa: empezar de nuevo, volver al inicio | `R`, `Q` | `Y`, `Back` |
| Salir | `Escape` en la portada o cerrar la ventana | — |

Con mando, `A` hace lo mismo que `Espacio` y `Start` lo mismo que `Enter` (o la pausa, en la partida):
`gamepadpressed` y `gamepadreleased` llaman a `keypressed` y `keyreleased`,
así que la lógica del juego no cambia. El botón `A` es siempre el de abajo
(en un mando de Switch lleva la letra B).

## Reglas

- 3 vidas para toda la partida. Se pierde una al tocar un escarabajo de lado o
  desde abajo, al tocar pinchos o al caer por un hueco; el personaje reaparece
  al principio del nivel y parpadea 1 s, sin poder recibir daño.
- Caer sobre un escarabajo lo elimina y hace rebotar.
- Puntos: moneda 10, escarabajo 50, nivel superado 100 + 20 por vida restante.
- Bandera del nivel 3: victoria. Sin vidas: derrota.

## Organización

| Ruta | Contenido |
| --- | --- |
| `main.py` | Todo el juego en funciones `load`, `update`, `draw`, como Invasores. Las pantallas se distinguen con la variable `state`. |
| `levels/` | Tres niveles como texto (formato en la sección 7 del diseño). |
| `assets/` | Imágenes originales y `generate_assets.py`, que las crea. |
| `sounds/` | Cinco efectos originales, la música de fondo (desde PyPex 0.10) y `generate_sounds.py`, que los crea. |

Solo usa la API pública de `pypex`: mapas (`px.tilemap`), cámara
(`translate`, `push`, `pop`), animaciones (`new_quad`, `flip_x`), choques
(`TileMap.move`) y sonido (`px.audio`, con la música en streaming desde 0.10).

## Cómo se comprueba

`tests/test_brinco.py` prueba las reglas y hace que un bot recorra los tres
niveles con `dt` de 1/60 y 0,1 sin perder vidas. `tests/test_tilemap.py`
valida los niveles contra el diseño y `tests/test_tile_collision.py`, el
movimiento.
