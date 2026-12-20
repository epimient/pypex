# Empaquetado de juegos: `pypex export` — diseño

**Estado:** aprobado por el autor el 15 de diciembre de 2026 (D-054) e
implementado en `src/pypex/_export.py` (P10-06, P10-07), sobre D-046
(PyInstaller en modo carpeta) y D-047 (Linux y Windows). Diferencias con lo
escrito abajo: los textos de `LICENCIAS/` se llaman como en
`src/pypex/_licencias/` sin el prefijo `LICENSE.` (`pypex-MPL-2.0.txt`,
`sdl2.txt`…) y solo se copian los de las bibliotecas que de verdad lleva el
juego; la comprobación previa la hace el comando, no la función `export`.

## 1. Qué debe conseguir

Que quien termina un juego lo convierta, con un comando, en algo que otra
persona descarga y abre **sin instalar Python**, y que eso cumpla las
licencias de todo lo que lleva dentro sin que el autor tenga que saber de
licencias.

```bash
pypex export mi_juego
```

```text
Exportado «Mi juego» para Linux en mi_juego/exportado/:
  Mi juego-linux/        la carpeta del juego (38 MB)
  Mi juego-linux.zip     para subir a itch.io (15 MB)
Ábrelo con: "mi_juego/exportado/Mi juego-linux/Mi juego"
```

## 2. El comando

```text
pypex export [carpeta] [--name NOMBRE] [--output CARPETA] [--console]
```

| Opción | Por defecto | Para qué |
| --- | --- | --- |
| `carpeta` | la actual | Carpeta del juego, con su `main.py` (como `pypex run`). |
| `--name` | el título de `px.run("…")` si es un texto fijo; si no, el nombre de la carpeta | Nombre del ejecutable y de la carpeta. |
| `--output` | `carpeta/exportado` | Dónde dejar el resultado. Se crea; si ya existe una exportación anterior para esta plataforma, se sustituye. |
| `--console` | no | En Windows, deja la ventana de consola para ver errores. En Linux no cambia nada. |

- **Exporta para el sistema en el que se ejecuta.** PyInstaller no puede
  crear un ejecutable de Windows desde Linux ni al revés. La guía explica
  cómo exportar para Windows sin tener Windows: con la integración continua
  de GitHub, como hace el propio PyPex (P10-08).
- **PyInstaller es opcional:** se instala con
  `pip install "pypex-engine[export]"`. Si falta, el comando lo dice en
  español con esa orden y termina con código 1. El juego exportado no lo
  incluye.
- Antes de exportar comprueba el proyecto como `pypex doctor` (P10-06):
  un error de sintaxis o un recurso con nombre fijo que no existe detienen la
  exportación con el mismo mensaje.

## 3. Qué hay dentro

```text
Mi juego-linux/
├── Mi juego                 ejecutable (Mi juego.exe en Windows)
├── _internal/               Python, PyPex, pygame-ce, sus bibliotecas y el juego
│   ├── main.py y los demás .py, compilados
│   ├── assets/, sounds/, maps/…   copiados tal cual
│   └── pypex/fonts/NotoSans-Bold.ttf
├── LICENCIAS/               un texto por componente
│   ├── PyPex-MPL-2.0.txt
│   ├── NotoSans-OFL-1.1.txt
│   ├── Python-PSF.txt
│   ├── pygame-ce-LGPL-2.1.txt
│   └── SDL2-zlib.txt, freetype.txt, mpg123-LGPL.txt…
├── AVISOS.txt               qué componentes lleva, su licencia y dónde está su código
└── LICENSE                  la licencia del juego, si la carpeta del juego tiene una
```

- **Archivos del juego:** todos los de la carpeta salvo los `.py` (que
  PyInstaller compila a partir de las importaciones de `main.py`, incluidas
  las escenas), `exportado/`, `__pycache__`, carpetas ocultas y entornos
  virtuales. Se colocan en la misma posición relativa, así que
  `new_sprite("assets/nave.png")` funciona igual. Comprobado con Invasores el
  13/12/2026.
- **De PyPex** solo la fuente; la plantilla de `pypex new` no se incluye.
- **Nunca un único ejecutable** (D-046): la carpeta deja a cualquiera
  sustituir las bibliotecas LGPL, como exige esa licencia.

## 4. Licencias del exportado (P10-07)

El juego exportado lleva software de muchos autores. El comando incluye sus
avisos sin que el autor del juego haga nada:

| Componente | Licencia | De dónde sale el texto |
| --- | --- | --- |
| PyPex | MPL-2.0 | Del propio paquete. |
| Noto Sans Bold | OFL-1.1 | Del propio paquete. |
| Python | PSF License | Copia incluida en PyPex. |
| pygame-ce | LGPL-2.1 | Copia incluida en PyPex. |
| Bibliotecas de pygame-ce (SDL2, SDL2_image, SDL2_mixer, SDL2_ttf, FreeType, HarfBuzz, libpng, libjpeg, libwebp, libtiff, FLAC, Ogg/Vorbis, Opus, libsndfile, mpg123, FluidSynth, libxmp, PortMidi, WavPack, Brotli, zlib, ALSA) | Las suyas | Copias de `docs/licenses/` del repositorio de pygame-ce 2.5.8, incluidas en PyPex. |
| Bibliotecas del sistema que PyInstaller copia en Linux (OpenSSL, bzip2, expat, xz, libgcc… y, desde 0.11, libuuid, libffi, SQLite y libmpdec) | Las suyas | Copias incluidas en PyPex. |
| GNU Readline | GPL-3.0 | No se incluye: se excluye el módulo `readline`, que solo sirve en la terminal. |

**Regla de seguridad:** al terminar, el comando recorre las bibliotecas
(`.so`, `.dll`, `.pyd`) que quedaron en `_internal/` y busca cada una en una
tabla de nombres conocidos. Si alguna no está en la tabla, **la exportación
termina con error** y dice cuál falta, en vez de producir un juego sin su
aviso. Una prueba exporta los juegos de referencia en Linux y en Windows y
falla si aparece una biblioteca nueva sin licencia (por ejemplo, al subir de
versión pygame-ce).

**`AVISOS.txt`** dice, en español y en inglés:
- que el juego usa PyPex `X.Y.Z` (MPL-2.0) y que su código está en
  `https://github.com/epimient/pypex/tree/vX.Y.Z` y en PyPI; con eso se
  cumple la oferta de código de la MPL para el motor sin modificar;
- que pygame-ce y las bibliotecas LGPL están en `_internal/` como archivos
  separados y cómo sustituirlos;
- la lista de componentes con su licencia.

Si el autor **modificó** PyPex, debe publicar esos archivos él mismo; el
comando no puede saberlo, y la guía «Publica tu juego» lo explica.

## 5. Cómo se prueba

- **Prueba automática (Linux y Windows, en la integración continua):**
  exportar Invasores y el ejemplo de escenas; abrir el ejecutable con
  `SDL_VIDEODRIVER=dummy` y comprobar que sigue vivo a los 3 s sin errores;
  comprobar que están `LICENCIAS/`, `AVISOS.txt` y un texto por cada
  biblioteca. Es lenta (unos 30 s por juego), así que va en un trabajo propio
  de la integración continua y se puede saltar en local.
- **Prueba manual:** el autor abre un juego exportado en un PC con Windows y
  en un Linux sin Python de desarrollo.

## 6. Fuera de este diseño

Icono propio del ejecutable (posible después con `--icon`), firma de código
en Windows (el aviso de SmartScreen la primera vez es normal sin firma),
instaladores, macOS y web.
