# Sonidos de Brinco

Originales del proyecto, generados por `generate_sounds.py` con la biblioteca
estándar de Python (`wave`, `math`, `random`); el resultado es siempre el
mismo. No incluyen grabaciones ni sonidos de terceros. Desde la raíz del
repositorio:

```bash
python games/platformer/sounds/generate_sounds.py
```

| Archivo | Cuándo suena | Cómo se genera |
| --- | --- | --- |
| `jump.wav` | Al saltar | Tono cuadrado que sube de 330 a 760 Hz. |
| `coin.wav` | Al recoger una moneda | Dos notas agudas seguidas. |
| `stomp.wav` | Al pisar un escarabajo | Tono que baja con un poco de ruido. |
| `hit.wav` | Al perder una vida | Tono largo que baja de 520 a 70 Hz. |
| `flag.wav` | Al llegar a la bandera | Cuatro notas que suben (do, mi, sol, do). |
