# Sonidos de The Blood Hunt

Todos los genera `generate_sounds.py` con la biblioteca estándar de Python
(ondas, ruido y envolventes); no hay grabaciones de terceros. Desde la raíz:

```bash
python games/blood/sounds/generate_sounds.py
```

| Archivo | Cuándo suena |
| --- | --- |
| `slash.wav`, `bolt.wav`, `reload.wav` | Espada, virote y recarga. |
| `hit.wav`, `kill.wav`, `heavy.wav` | Golpe, baja y golpe de un desollado o un barón. |
| `hurt.wav`, `dodge.wav`, `death.wav` | El cazador recibe daño, esquiva o cae. |
| `gem.wav`, `levelup.wav` | Recoger experiencia y subir de nivel. |
| `announce.wav`, `toll.wav` | Rango de racha y campana de la Luna de Sangre. |
| `music.wav` | Bucle de 16 s en re menor (órgano, latido y campanas); se reproduce en streaming. |

Los golpes, las bajas, los cortes, los virotes y las gemas se cargan varias
veces con un tono distinto (`set_pitch`). Suenan desde el lado de la pantalla
donde ocurren (`set_pan`).
