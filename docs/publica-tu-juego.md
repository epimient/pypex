# Publica tu juego

Del juego terminado a una página en [itch.io](https://itch.io) donde
cualquiera puede descargarlo y jugarlo **sin instalar Python**. Cumplir las
licencias va incluido: la exportación lo hace por ti y aquí se explica qué no
debes romper.

Necesitas un juego que funcione con `pypex run`; si aún no lo tienes, empieza
por el [inicio rápido](inicio-rapido.md). `pypex export` existe desde PyPex 0.6.

## 1. Antes de exportar

```bash
pypex doctor mi_juego
```

Arregla los `[error]` que aparezcan: la exportación hace la misma revisión y
no sigue si hay errores. Comprueba además:

- **Rutas relativas.** Carga los archivos como `"assets/nave.png"`, desde la
  carpeta del juego, nunca con rutas de tu equipo como `/home/ana/...` o
  `C:\Users\...`.
- **Recursos de otras personas.** Si usas imágenes, sonidos, música o fuentes
  que no hiciste tú, guarda su licencia y comprueba que permite distribuirlos
  (y venderlos, si vas a cobrar). Anota a quién dar el crédito.
- **Tu licencia (opcional).** Si pones un archivo `LICENSE` en la carpeta del
  juego, la exportación lo copia. Tu juego puede tener la licencia que
  quieras, también privativa, y puedes venderlo.

## 2. Exportar

La exportación usa PyInstaller, que se instala aparte, una sola vez:

```bash
pip install "pypex-engine[export]"
pypex export mi_juego
```

Tarda alrededor de un minuto. Con Invasores, el juego de ejemplo:

```text
$ pypex export games/invaders
Exportando para Linux con PyInstaller (tarda un minuto)…

Listo. En games/invaders/exportado:
  Invasores de PyPex-linux/      la carpeta del juego, con LICENCIAS/ y AVISOS.txt
  Invasores de PyPex-linux.zip   para compartir o subir a itch.io
Ábrelo con: "games/invaders/exportado/Invasores de PyPex-linux/Invasores de PyPex"
```

El nombre sale del título de `px.run("…")`; con `--name` puedes poner otro.
Dentro de la carpeta hay:

| Archivo | Qué es |
| --- | --- |
| `Invasores de PyPex` (`.exe` en Windows) | El ejecutable: se abre con doble clic. |
| `_internal/` | Python, pygame-ce, PyPex y los archivos de tu juego. El ejecutable no funciona sin ella. |
| `LICENCIAS/` | Los textos de licencia de todo lo que lleva dentro. |
| `AVISOS.txt` | Quién hizo cada parte y dónde está su código, en español e inglés. |

**Pruébalo antes de subirlo:** abre el ejecutable desde la carpeta exportada,
no desde tu proyecto, y juega una partida. Invasores ocupa unos 38 MB (20 MB
el `.zip`).

### Windows y Linux

`pypex export` crea el juego para el sistema en el que lo ejecutas: en Linux,
un juego para Linux; en Windows, uno para Windows. No se puede crear la
versión de Windows desde Linux ni al revés. Si quieres las dos, exporta una
vez en cada sistema: en Windows bastan Python, `pip install
"pypex-engine[export]"` y el mismo `pypex export`. macOS no está incluido por
ahora.

### En el navegador

Desde 0.13 (D-078), `--web` crea una página que se juega en el navegador, sin
descargar nada, con [pygbag](https://github.com/pygame-web/pygbag):

```bash
pip install "pypex-engine[web]"
pypex export mi_juego --web
```

```text
Listo. En mi_juego/exportado:
  Mi juego-web/      la página del juego (index.html), con LICENCIAS/ y AVISOS.txt
  Mi juego-web.zip   para subirlo a itch.io como juego HTML
```

Para probarla en tu equipo, sírvela y ábrela en el navegador (abrir
`index.html` directamente no funciona):

```bash
python -m http.server --directory "mi_juego/exportado/Mi juego-web"
```

y abre `http://localhost:8000`. La primera vez tarda unos segundos: el
navegador descarga Python y pygame-ce de los servidores de pygbag, así que
hace falta conexión. Luego hay que hacer clic para empezar; los navegadores
no dejan sonar nada antes.

En itch.io, sube el `.zip` y marca «This file will be played in the browser».

Lo que todavía **no** funciona en el navegador:

- **La física** (`px.physics` o pymunk): pygbag trae pymunk 6, que no arranca.
  `pypex export --web` se niega y lo dice.
- **Los mandos:** `px.gamepad` responde como si no hubiera ninguno.
- **Guardar entre visitas:** `px.save` guarda mientras la página está abierta;
  al recargarla se pierde.
- `px.system.get_os()` responde `"linux"`.

Probado con Invasores y The Blood Hunt en Chrome, en Linux.

## 3. Qué piden las licencias

Tu juego lleva dentro PyPex, Python, pygame-ce y unas treinta bibliotecas, cada
una con su licencia. `pypex export` ya pone todo lo necesario en `LICENCIAS/`
y `AVISOS.txt`. A ti te toca:

| Debes | No hace falta |
| --- | --- |
| Repartir la carpeta entera o el `.zip`, **con `LICENCIAS/` y `AVISOS.txt`**. | Enseñar el código de tu juego. |
| Si cambiaste archivos de PyPex (los de `src/pypex`), publicar esos cambios, por ejemplo en un repositorio, y decir dónde en la página del juego. | Pedir permiso para usar PyPex ni pagar nada. |
| Cumplir las licencias de los recursos de otras personas y darles el crédito que pidan, por ejemplo en la descripción de la página. | Poner «Hecho con PyPex», aunque se agradece. |
| No usar el nombre de PyPex como si tu juego fuera oficial o lo respaldara el proyecto. | Elegir una licencia concreta para tu juego. |

El código de tu juego va dentro del ejecutable, pero **no está protegido**:
quien sepa puede extraerlo. Detalles en la [licencia](licencia.md) y en las
[preguntas frecuentes](licencia-preguntas.md).

## 4. Crear la página en itch.io

itch.io es una tienda de juegos independientes. Crear la cuenta y publicar es
gratis, y el juego puede ser gratuito, de pago o «paga lo que quieras». La web
está en inglés; abajo van los nombres exactos de cada opción. itch.io cambia
su web de vez en cuando, así que algún nombre puede variar.

1. Crea tu cuenta en <https://itch.io/register> y confirma el correo.
2. Arriba a la derecha, en el menú de tu cuenta, elige **Upload new project**
   (o entra en <https://itch.io/game/new>).
3. Rellena la página:

   | Campo | Qué poner |
   | --- | --- |
   | **Title** | El nombre del juego. |
   | **Project URL** | La dirección de la página: `tu-usuario.itch.io/nombre-del-juego`. |
   | **Short description or tagline** | Una frase que diga de qué va. |
   | **Classification** | **Games**. |
   | **Kind of project** | **Downloadable**: se descarga y se juega en el equipo. |
   | **Release status** | **Released** si está terminado; **In development** si no. |
   | **Pricing** | **No payments** (gratis), **$0 or donate** (gratis con donación) o **Paid** (de pago). |

4. En **Uploads**, pulsa **Upload files** y sube el `.zip` (por ejemplo,
   `Invasores de PyPex-linux.zip`). Cuando termine, marca debajo del archivo
   su sistema: **Linux** para el de Linux, **Windows** para el de Windows. Si
   tienes los dos, sube los dos `.zip` y marca cada uno.
5. Más abajo:
   - **Description:** cómo se juega, los controles y los créditos de los
     recursos de otras personas.
   - **Genre** y **Tags:** ayudan a que lo encuentren.
   - **Cover image:** la portada (itch.io recomienda 630 × 500 píxeles).
   - **Screenshots:** dos o tres capturas del juego.
6. En **Visibility & access** elige:
   - **Draft:** solo tú ves la página. Úsalo para revisarla.
   - **Restricted:** solo quien tenga el enlace (o una clave que tú des).
   - **Public:** cualquiera, y aparece en las búsquedas de itch.io.
7. Pulsa **Save & view page**. Desde ahí, descarga tu propio `.zip`, ábrelo y
   juega: es exactamente lo que recibirá quien lo descargue.

Para cambiar algo más tarde, entra en tu página y pulsa **Edit game**.

## 5. Lo que verá quien lo descargue

- **Windows:** descomprime el `.zip` y abre el `.exe`. La primera vez Windows
  puede avisar «Windows protegió su PC», porque el ejecutable no está firmado
  (firmarlo cuesta dinero). Se abre con **Más información → Ejecutar de todas
  formas**. Conviene decirlo en la descripción.
- **Linux:** descomprime el `.zip` y abre el ejecutable. Si el sistema no lo
  deja abrir, se le da permiso de ejecución con
  `chmod +x "Invasores de PyPex"`.

En los dos casos hay que descomprimirlo entero: el ejecutable no funciona
fuera de su carpeta.

## 6. Publicar una versión nueva

Vuelve a exportar (`pypex export` sustituye la exportación anterior), entra
en **Edit game**, sube el `.zip` nuevo, marca su sistema y borra el antiguo.
Quien ya lo descargó tendrá que bajarlo otra vez.

Si publicas a menudo, itch.io tiene un programa de terminal, `butler`, que
sube solo los cambios:

```bash
butler login
butler push "games/invaders/exportado/Invasores de PyPex-linux" tu-usuario/nombre-del-juego:linux
```

Las instrucciones para instalarlo están en
<https://itch.io/docs/butler/>.

## 7. Si algo falla

| Problema | Qué hacer |
| --- | --- |
| «Para exportar hace falta PyInstaller» | `pip install "pypex-engine[export]"` en el mismo entorno donde está PyPex. |
| La exportación se detiene nombrando una biblioteca sin licencia | Tu sistema trae una biblioteca que PyPex aún no conoce. No exporta para no repartir nada sin su licencia. Abre una incidencia en <https://github.com/epimient/pypex/issues> con el mensaje completo. |
| En Windows, el juego se cierra al abrirlo sin decir nada | Exporta con `pypex export mi_juego --console`: se abre una consola que muestra el error. |
| El juego no encuentra una imagen o un sonido | Revisa que la ruta sea relativa a la carpeta del juego y que el archivo esté dentro de ella. |
