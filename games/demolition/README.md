# Derribo

Juego de ejemplo de física con [pymunk](https://www.pymunk.org) (desde 0.8,
D-060): tensa la honda, lanza piedras contra torres de cajas y rompe todas las
dianas verdes. Se construye paso a paso en el
[tutorial de Derribo](../../docs/tutorial/derribo.md).

```bash
pip install "pypex-engine[physics]"
python games/demolition/main.py
```

| Acción | Control |
| --- | --- |
| Tensar la honda y apuntar | mantener pulsado el botón izquierdo del ratón y arrastrar |
| Lanzar | soltar el botón (un clic sin arrastrar no lanza) |
| Empezar, seguir, volver a empezar | clic, `Espacio` o `Enter` |
| Repetir el nivel | `R` |
| Salir | `Escape` o cerrar la ventana |

Sin control con mando: es una idea del tutorial («¿Y ahora qué?»).

## Reglas

- Tres niveles, cuatro piedras por nivel.
- Una diana se rompe con un golpe fuerte (impulso mayor que 60): de la piedra,
  de una caja que le cae encima o del suelo al caer de lo alto. También si se
  cae de la pantalla.
- Puntos: 100 por diana y, al superar un nivel, 50 por cada piedra que sobra.
- Sin dianas se pasa de nivel; sin piedras y con dianas en pie, se pierde.
- El récord se guarda con `px.save`.

## Estructura

- `main.py`: todo el juego. Los niveles son texto en `LEVELS` (`#` caja,
  `o` diana); `build` los coloca y `hit` recibe los choques de las dianas.
- `assets/`: tres PNG originales, ver su `README.md`.

## Exportar

```bash
pip install "pypex-engine[export,physics]"
pypex export games/demolition
```
