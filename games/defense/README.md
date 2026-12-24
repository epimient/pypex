# Fortín

Juego de defensa de torres de referencia de PyPex 0.3, organizado en escenas
desde 0.5: **coloca torres para
que los enemigos no lleguen al castillo**. Las torres son obstáculos: al
poner una, los enemigos buscan otro camino, pero nunca se puede cerrar el paso
del todo. Dos mapas de cinco oleadas; una partida dura unos minutos.

```bash
source .venv/bin/activate
python games/defense/main.py      # o: pypex run games/defense
```

El diseño está en [`docs/diseno-defensa.md`](../../docs/diseno-defensa.md).

## Controles

| Acción | Ratón | Teclado | Mando (desde 0.7) |
| --- | --- | --- | --- |
| Mover el puntero | Ratón | — | palanca izquierda o cruceta |
| Elegir torre | Botón del panel | `1` Ballesta, `2` Bombarda | `L` Ballesta, `R` Bombarda |
| Colocar torre o pulsar un botón | Clic izquierdo | en los menús, flechas y `Enter` | `A` |
| Vender torre (por la mitad) | Clic derecho sobre ella | — | `B` |
| Empezar oleada | Botón **Empezar oleada** | `Espacio` | `X` |
| Velocidad ×2 | Botón **×2** | `F` | `Y` |
| Pausa / continuar | — | `Escape` | `Start` |
| Pantalla completa | — | `F11` | — |

Con mando aparece un cursor propio, una flecha blanca, y el puntero del
sistema se oculta (`px.mouse.set_visible`, desde 0.8); en cuanto se mueve el
ratón, vuelve a mandar el ratón, y desde 0.15 el puntero aparece donde estaba
la flecha (`px.mouse.set_position`). `main.py` mueve el cursor y convierte `A` y
`B` en clics de la escena de arriba (`px.scene.current()`); `interfaz.pointer()`
da la posición del cursor o del ratón. Los nombres de botón son los de un
mando de Xbox: en uno de Switch, `A` es el de abajo (con la letra B).

Al pasar el puntero por el mapa se ve la torre y su alcance: en verde si se
puede construir; en rojo si no, con el motivo en el panel.

## Reglas

- 60 de oro y 10 vidas de castillo al empezar cada mapa; +10 de oro al
  superar una oleada.
- **Ballesta** (20 de oro): alcance de 3 casillas, virote que persigue.
  **Bombarda** (40): alcance de 4 casillas, bala lenta que explota y daña a
  todos los que estén cerca.
- Las torres disparan al enemigo más avanzado.
- **Caracol** (lento), **liebre** (rápida, frágil) y **jabalí** (resistente,
  quita 3 vidas). En el mapa 2 tienen la mitad más de vida y hay dos salidas.
- Puntos: 10 por enemigo (30 por jabalí) y 50 por vida del castillo al
  superar cada mapa.

## Estructura

| Archivo | Qué contiene |
| --- | --- |
| `main.py` | Arranca: carga los recursos y abre el título (40 líneas). |
| `titulo.py` | Escena del título: «Jugar» y «Salir». |
| `partida.py` | Escena de la partida: mapa, torres, enemigos, oleadas, panel y dibujo. |
| `pausa.py` | Escena de pausa, encima de la partida congelada (`px.scene.push`). |
| `mapa_superado.py` | Escena «¡Mapa superado!», encima de la partida; pasa al mapa 2. |
| `resultado.py` | Escena de victoria o derrota, encima de la partida. |
| `datos.py` | Medidas, torres, enemigos y oleadas: lo que no cambia. |
| `recursos.py` | Imágenes, sonidos y fuentes, cargados una vez para todas las escenas. |
| `estado.py` | Lo que comparten las escenas: puntos, enemigos derrotados y mapa actual. |
| `interfaz.py` | Botones y pantallas con velo. |
| `maps/1.txt`, `maps/2.txt` | Mapas de 20×13: `.` hierba, `#` roca, `~` agua, `S` salida, `C` castillo. |
| `assets/` | Imágenes originales y su generador ([README](assets/README.md)). |
| `sounds/` | Sonidos originales y su generador ([README](sounds/README.md)). |

Solo usa la API pública de PyPex: ratón, `find_path`, partículas, `printf`,
`circle`, `line`, `px.audio` y, desde 0.5, `px.scene`. El mismo juego en un
solo archivo es el paso 7 del tutorial
([`paso7_juego.py`](../../examples/tutorial_fortin/paso7_juego.py)); la
[guía de escenas](../../docs/tutorial/escenas.md) explica cómo se pasa de uno a
otro. Las pruebas están en `tests/test_defense.py`,
con un bot que gana los dos mapas.
