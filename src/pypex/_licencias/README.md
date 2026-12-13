# Textos de licencia de terceros para `pypex export`

Copias literales que `pypex export` añade a los juegos exportados (diseño en
`docs/diseno-empaquetado.md`, P10-07). No son código de PyPex: cada archivo
es la licencia de su componente.

| Archivos | Origen (descargados el 13/12/2026) |
| --- | --- |
| `LICENSE.pygame-ce-LGPL-2.1.txt` | `docs/LGPL.txt` de pygame-ce, etiqueta `2.5.8` |
| `LICENSE.FLAC`, `fluidsynth`, `freetype`, `jpeg`, `mpg123`, `ogg-vorbis`, `opus`, `opusfile`, `png`, `portmidi`, `sdl2`, `sdl2_image`, `sdl2_mixer`, `sdl_gfx`, `tiff`, `webp`, `zlib` | `docs/licenses/` de pygame-ce, etiqueta `2.5.8` |
| `LICENSE.harfbuzz`, `brotli`, `xmp`, `sndfile`, `wavpack`, `alsa` | `docs/licenses/` de pygame-ce, rama `main`: el paquete 2.5.8 incluye estas bibliotecas, pero su etiqueta aún no traía los textos |
| `LICENSE.python.txt` | `LICENSE` de CPython, rama `3.12` |

Al cambiar de versión de pygame-ce hay que revisar esta carpeta: la prueba
de exportación falla si aparece una biblioteca sin texto.
