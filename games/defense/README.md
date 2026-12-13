# Fortín

Juego de defensa de torres de referencia de PyPex 0.3: **coloca torres para
que los enemigos no lleguen al castillo**. Las torres son obstáculos: al
poner una, los enemigos buscan otro camino, pero nunca se puede cerrar el paso
del todo. Dos mapas de cinco oleadas; una partida dura unos minutos.

```bash
source .venv/bin/activate
python games/defense/main.py
```

El diseño está en [`docs/diseno-defensa.md`](../../docs/diseno-defensa.md).

## Controles

| Acción | Ratón | Teclado |
| --- | --- | --- |
| Elegir torre | Botón del panel | `1` Ballesta, `2` Bombarda |
| Colocar torre | Clic izquierdo en la hierba | — |
| Vender torre (por la mitad) | Clic derecho sobre ella | — |
| Empezar oleada | Botón **Empezar oleada** | `Espacio` |
| Velocidad ×2 | Botón **×2** | `F` |
| Pausa | — | `Escape` |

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
| `main.py` | Todo el juego: estados, botones, torres, enemigos, oleadas y dibujo. |
| `maps/1.txt`, `maps/2.txt` | Mapas de 20×13: `.` hierba, `#` roca, `~` agua, `S` salida, `C` castillo. |
| `assets/` | Imágenes originales y su generador ([README](assets/README.md)). |
| `sounds/` | Sonidos originales y su generador ([README](sounds/README.md)). |

Solo usa la API pública de PyPex: ratón, `find_path`, partículas, `printf`,
`circle`, `line` y `px.audio`. Las pruebas están en `tests/test_defense.py`,
con un bot que gana los dos mapas.
