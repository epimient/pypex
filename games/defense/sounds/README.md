# Sonidos de Fortín

Originales del proyecto, generados por `generate_sounds.py` con la biblioteca
estándar de Python (`wave`, `math`, `random`); el resultado es siempre el
mismo. No incluyen grabaciones ni sonidos de terceros. Desde la raíz del
repositorio:

```bash
python games/defense/sounds/generate_sounds.py
```

| Archivo | Cuándo suena | Cómo se genera |
| --- | --- | --- |
| `place.wav` | Al colocar una torre | Tono grave corto con ruido. |
| `sell.wav` | Al vender una torre | Dos notas que bajan. |
| `deny.wav` | Si no se puede construir | Dos notas graves iguales. |
| `shoot.wav` | Disparo de la Ballesta | Silbido que baja, con un poco de ruido. |
| `boom.wav` | Explosión de la Bombarda | Ruido grave y un tono que cae. |
| `castle.wav` | Un enemigo llega al castillo | Tono que baja con ruido. |
| `wave.wav` | Empieza una oleada | Cuatro notas alternas (sol, do). |
