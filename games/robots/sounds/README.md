# Sonidos de Batalla de robots

Los diez WAV de esta carpeta son originales del proyecto. Los fabrica
`generate_sounds.py` solo con la biblioteca estándar de Python (ondas y ruido
calculados), sin muestras de terceros. El resultado es siempre el mismo.

| Archivo | Uso | Cómo se genera |
| --- | --- | --- |
| `jump.wav` | Salto | Tono cuadrado que sube de 300 a 700 Hz en 0,12 s. |
| `punch.wav` | Golpe normal | Ruido corto (semilla 5) con un tono que baja de 220 a 110 Hz, 0,07 s. |
| `smash.wav` | Golpe fuerte | Ruido (semilla 8) con un tono grave que baja de 160 a 50 Hz, 0,22 s. |
| `ko.wav` | Un robot sale de la pantalla | Tono que cae de 900 a 80 Hz con ruido (semilla 13), 0,5 s. |
| `win.wav` | Fin de la pelea | Cinco notas que suben (sol, do, mi, sol, do). |
| `pickup.wav` | Coger un objeto | Dos notas cortas que suben (660 y 990 Hz). |
| `laser.wav` | Disparo láser | Tono cuadrado que baja de 1400 a 300 Hz en 0,14 s. |
| `zap.wav` | Descarga de Voltio | Ruido (semilla 34) con un tono que baja de 1800 a 900 Hz, 0,25 s. |
| `whoosh.wav` | Embestida, pisotón y hélice al empezar | Ruido (semilla 55) con un tono suave que sube de 200 a 600 Hz, 0,3 s. |
| `boom.wav` | Explosión de la bomba y onda del pisotón | Ruido (semilla 21) con un tono muy grave que baja de 120 a 30 Hz, 0,6 s. |

Desde la raíz del repositorio:

```bash
python games/robots/sounds/generate_sounds.py
```
