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
| `LICENSE.pypex-MPL-2.0.txt`, `LICENSE.noto-sans-OFL-1.1.txt` | `LICENSES/MPL-2.0.txt` y `LICENSES/OFL-1.1.txt` de este repositorio (el paquete instalado no trae esa carpeta) |
| `LICENSE.sdl2_ttf.txt` | `LICENSE.txt` de SDL_ttf, etiqueta `release-2.24.0` (pygame-ce 2.5.8 lo incluye y no trae su texto) |
| `LICENSE.openssl`, `expat`, `xz`, `bzip2`, `gcc-GPL-3.0`, `gcc-runtime-exception` | Bibliotecas del sistema que PyInstaller copia en Linux con el Python de Ubuntu 24.04. Descargados el 15/12/2026 de sus repositorios, en la versión de Ubuntu: OpenSSL `openssl-3.0.13` (`LICENSE.txt`), libexpat `R_2_6_1` (`expat/COPYING`), XZ `v5.4.5` (`COPYING`), bzip2 `bzip2-1.0.8` (`LICENSE`), GCC `releases/gcc-13.2.0` (`COPYING3` y `COPYING.RUNTIME`, para `libgcc_s` y `libstdc++`) |
| `LICENSE.zstd.txt` | `LICENSE` de Zstandard, etiqueta `v1.5.5`: el Python de la integración continua de GitHub (Ubuntu) lo lleva |
| `LICENSE.msvc-runtime.txt` | `PC/crtlicense.txt` de CPython, rama `3.12`: el aviso que el propio Python de Windows incluye para `VCRUNTIME140*.dll`, `ucrtbase.dll` y `api-ms-win-*.dll` |
| `LICENSE.pymunk.txt`, `LICENSE.cffi.txt` | `LICENSE.txt` de pymunk 7.4.0 y `LICENSE` de cffi 2.1.1, de sus paquetes instalados (16/12/2026) |
| `LICENSE.chipmunk2d.txt`, `LICENSE.libffi.txt` | `LICENSE.txt` de Chipmunk2D (rama `master`), que pymunk lleva dentro, y `LICENSE` de libffi (rama `master`), que cffi lleva enlazada; descargados el 16/12/2026 |

Qué biblioteca usa cada texto está en la tabla `LIBRARIES` de `src/pypex/_export.py`. Al cambiar de versión de pygame-ce, o con otro Python u otro sistema, puede aparecer una biblioteca nueva: `pypex export` se niega a terminar y dice cuál. Hay que añadir su texto aquí y su fila en la tabla.
