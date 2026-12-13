# Fortín (en construcción)

Juego de defensa de torres de referencia de PyPex 0.3. El diseño aprobado
está en [`docs/diseno-defensa.md`](../../docs/diseno-defensa.md) y el avance,
en [`docs/plan-0.3.md`](../../docs/plan-0.3.md).

```bash
source .venv/bin/activate
python games/defense/main.py
```

## Estado

| Pieza | Estado |
| --- | --- |
| Mapas 1 y 2 (`maps/`) | Hechos y validados (20×13, camino de cada salida al castillo). |
| Menú de inicio, panel, pausa y botones | Hecho (P03-06), con colores provisionales. |
| Colocar y vender torres sin cerrar el camino | Hecho (P03-06): vista previa verde o roja con su motivo. |
| Enemigos, oleadas, disparos, partículas, sonido, arte y pantallas de resultado | Pendiente (P03-08). |

## Controles actuales

| Acción | Ratón | Teclado |
| --- | --- | --- |
| Elegir torre | Botón del panel | `1`, `2` |
| Colocar / vender | Clic izquierdo / derecho en el mapa | — |
| Pausa | — | `Escape` |
