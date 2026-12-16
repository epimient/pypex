# Sonidos de Derribo

Los cuatro WAV de esta carpeta son originales del proyecto. Los fabrica
`generate_sounds.py` solo con la biblioteca estándar de Python (ondas y ruido
calculados), sin muestras de terceros. El resultado es siempre el mismo.

| Archivo | Uso | Cómo se genera |
| --- | --- | --- |
| `launch.wav` | La honda lanza la piedra | Tono suave que sube de 180 a 520 Hz en 0,18 s. |
| `pop.wav` | Una diana se rompe | Tono que baja de 900 a 200 Hz con un poco de ruido, 0,12 s. |
| `knock.wav` | La piedra golpea una caja | Ruido corto que se apaga en 0,08 s (semilla 11). |
| `clear.wav` | Nivel superado | Cuatro notas que suben (do, mi, sol, do). |

Desde la raíz del repositorio:

```bash
python games/demolition/sounds/generate_sounds.py
```
