# Sonidos de Invasores de PyPex

Los tres WAV de esta carpeta son originales del proyecto. Los fabrica
`generate_sounds.py` solo con la biblioteca estándar de Python (ondas y ruido
calculados), sin muestras de terceros. El resultado es siempre el mismo.

| Archivo | Uso | Cómo se genera |
| --- | --- | --- |
| `shoot.wav` | Disparo de la nave | Tono cuadrado que baja de 1200 a 400 Hz en 0,12 s. |
| `explosion.wav` | Enemigo destruido | Ruido suavizado que se apaga en 0,35 s (semilla 7). |
| `hit.wav` | La nave pierde una vida | Tono cuadrado que baja de 300 a 60 Hz en 0,45 s. |

Desde la raíz del repositorio:

```bash
python games/invaders/sounds/generate_sounds.py
```
