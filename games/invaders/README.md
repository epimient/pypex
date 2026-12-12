# Invasores de PyPex

Juego de referencia de PyPex 0.1, construido con la API pública del motor.
La partida usa 4 filas de 8 enemigos, 3 vidas y una bala propia activa. No
necesita audio, barreras ni archivos de puntuación. Las reglas completas están
en [el diseño](../../docs/diseno-space-invaders.md).

## Ejecutar

Desde la raíz del repositorio y con las dependencias instaladas:

```bash
python -m games.invaders.main
```

Flechas o `A`/`D` mueven la nave; Espacio dispara y empieza o reinicia la
partida; Escape cierra el juego. Una victoria exige destruir los 32 enemigos.
Se pierde al agotar las vidas o cuando un enemigo alcanza la línea de defensa.

Para verificar el arranque sin pantalla real:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
  python -m games.invaders.main --frames 3
```

## Organización

- `main.py` crea `Game`, vincula las acciones y carga la portada.
- `scenes.py` define las pantallas, la puntuación y el avance de la formación.
- `entities.py` define nave, enemigos y proyectiles con colisión `Rect`.
- `config.py` reúne medidas y reglas puras.
- `assets/` contiene gráficos originales y su generador reproducible.

El juego solo importa la API pública de `pypex`; no administra la ventana, los
eventos ni la presentación de fotogramas. Los gráficos se cargan al entrar en
la escena. El tutorial progresivo y la referencia completa de API corresponden
a P01-04.
