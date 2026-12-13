# Avisos de terceros

PyPex incluye en su paquete un solo archivo de terceros, la fuente por
defecto. El resto lo usa como dependencias que `pip` instala por separado,
cada una con su licencia.

| Componente | Cómo lo usa PyPex | Licencia |
| --- | --- | --- |
| [Noto Sans](https://github.com/notofonts/latin-greek-cyrillic) Bold (`src/pypex/fonts/NotoSans-Bold.ttf`), © 2022 The Noto Project Authors | **Incluida.** Fuente por defecto de `new_font()` y de `--stats` (D-042). | [OFL-1.1](LICENSES/OFL-1.1.txt) |
| [pygame-ce](https://github.com/pygame-community/pygame-ce) | Dependencia (`pygame-ce>=2.5.8,<2.6`). | LGPL-2.1-or-later |
| SDL2 y las bibliotecas que trae el paquete de pygame-ce (SDL2_image, SDL2_mixer, SDL2_ttf, FreeType, HarfBuzz, libpng, libjpeg, libwebp, libtiff, FLAC, Vorbis, Opus, libsndfile, mpg123, FluidSynth, libxmp, PortMidi, ALSA…) | Dentro de pygame-ce. Varían según el sistema. | Las suyas: zlib, LGPL, BSD, MIT y otras |
| GNU FreeFont (`freesansbold.ttf`) | Dentro de pygame-ce. PyPex ya no la usa (D-042), pero viaja con pygame-ce si se empaqueta. | GPL con excepción para incrustar la fuente en documentos |
| Python | Entorno de ejecución. | PSF License |

**Para quien distribuye un juego como carpeta con código:** basta con que
quien lo juegue instale PyPex con `pip`; las dependencias llegan con sus
avisos.

**Para quien empaqueta un juego con Python, PyPex y pygame-ce dentro**
(ejecutable o carpeta autocontenida): debe incluir los textos de licencia de
cada componente empaquetado, ofrecer el código de los archivos MPL-2.0 de
PyPex que distribuya y cumplir la LGPL de pygame-ce y de las bibliotecas LGPL
(entre otras cosas, que se puedan sustituir). El paquete de pygame-ce 2.5.8
no trae esos textos, así que hay que reunirlos aparte. PyPex aún no ofrece
una herramienta que lo haga; está prevista con el empaquetado de juegos de
la versión 1.0.
