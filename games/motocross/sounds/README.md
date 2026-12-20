# Sonidos de Polvareda

Los nueve WAV de esta carpeta son originales del proyecto. Los fabrica
`generate_sounds.py` solo con la biblioteca estándar de Python (ondas y ruido
calculados), sin muestras de terceros. El resultado es siempre el mismo.

| Archivo | Uso |
| --- | --- |
| `engine.wav` | El motor, en bucle; el juego sube su tono con la velocidad |
| `beep.wav`, `go.wav` | Cuenta atrás y salida |
| `jump.wav` | Salto |
| `land.wav` | Aterrizaje |
| `clean.wav` | Aterrizaje limpio |
| `crash.wav` | Caída |
| `flip.wav` | Voltereta |
| `finish.wav` | Meta |

Desde la raíz del repositorio:

```bash
python games/motocross/sounds/generate_sounds.py
```
