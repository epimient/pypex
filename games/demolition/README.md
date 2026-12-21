# Derribo

Juego de ejemplo de física con [pymunk](https://www.pymunk.org) (desde 0.8,
D-060): tensa la honda, lanza piedras contra torres de cajas y rompe todas las
dianas verdes. Se construye paso a paso en el
[tutorial de Derribo](../../docs/tutorial/derribo.md).

```bash
pip install "pypex-engine[physics]"
python games/demolition/main.py
```

| Acción | Ratón y teclado | Mando |
| --- | --- | --- |
| Tensar la honda y apuntar | mantener pulsado el botón izquierdo y arrastrar | palanca izquierda |
| Lanzar | soltar el botón (un clic sin arrastrar no lanza) | `A`, con la palanca tensada |
| Empezar, seguir, volver a empezar | clic, `Espacio` o `Enter` | `A` o `Start` |
| Repetir el nivel | `R` | `Y` |
| Pantalla completa | `F11` | — |
| Pausa: poner y quitar | `Escape` | `Start` |
| En la pausa: volver al inicio | `Q` | `Back` |
| Salir | `Escape` en la portada o cerrar la ventana | — |

El botón `A` es siempre el de abajo (en un mando de Switch lleva la letra B).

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
- `sounds/`: cuatro WAV originales (lanzar, romper, golpe y nivel superado),
  ver su `README.md`.

## Exportar

```bash
pip install "pypex-engine[export,physics]"
pypex export games/demolition
```
