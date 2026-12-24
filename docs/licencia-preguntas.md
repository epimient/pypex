# Licencia de PyPex: preguntas para la revisión legal

**Para quién:** la persona que revise la licencia antes de publicar PyPex
(tarea P00-07). **Estado:** preparado el 13 de diciembre de 2026;
respondido en [`licencia-revision.md`](licencia-revision.md) y resuelto en
D-040 (MPL-2.0). Las preguntas sobre la excepción ya no aplican. Este
documento ordena las dudas; no es asesoramiento jurídico ni da respuestas.

## 1. Qué se pide revisar

PyPex es un motor de videojuegos 2D en Python, sobre la biblioteca pygame-ce.
Quien hace un juego escribe un archivo `main.py` que hace `import pypex` y lo
ejecuta. La intención del proyecto (decisión D-008) es doble:

- **El motor es software libre con copyleft:** GPL-3.0-only. Quien modifique
  el motor y lo distribuya debe compartir esos cambios.
- **Los juegos son libres de elegir su licencia,** también privativa, y no
  tienen que publicar su código.

Para conseguir las dos cosas hay un **permiso adicional** según la sección 7
de la GPLv3, redactado en borrador. Los textos son:

| Archivo | Qué es |
| --- | --- |
| `LICENSE` | GPLv3 oficial, sin cambios. |
| `LICENSE.exception` | «PyPex Game Exception», versión 1.0, **borrador** en inglés. |
| `docs/licencia.md` | Explicación en español del alcance y de lo que permite y exige. |

Nada está adoptado todavía: el paquete no declara licencia y no se ha
publicado.

## 2. Hechos que pueden importar

- **Cómo se usa el motor:** el juego importa PyPex (`import pypex as px`) y
  llama a sus funciones. No hay compilación ni enlace en sentido clásico.
- **Cómo se distribuirán los juegos:** hoy, como carpeta con código Python que
  necesita PyPex instalado. La versión 1.0 prevé **ejecutables** que llevan
  dentro Python, PyPex, pygame-ce y sus bibliotecas.
- **Dependencias incluidas:** pygame-ce declara LGPL v2.1, pero su paquete
  (wheel 2.5.8) no trae los textos de licencia. Lleva unas 28 bibliotecas
  compiladas: SDL2, SDL2_image, SDL2_mixer y SDL2_ttf (zlib), FreeType,
  HarfBuzz, libpng, libjpeg, libwebp, libtiff, FLAC, Vorbis, Opus, libsndfile,
  mpg123 (LGPL), FluidSynth (LGPL), libxmp, PortMidi, ALSA y otras.
- **Fuente por defecto:** si un juego no elige fuente, PyPex usa la que trae
  pygame-ce, `freesansbold.ttf`, de GNU FreeFont (© 2002 Free Software
  Foundation). Todos los juegos de ejemplo la usan.
- **Recursos de los ejemplos:** las imágenes y los sonidos de los juegos de
  ejemplo los generan scripts del propio repositorio (en The Blood Hunt, a
  partir de dibujos del autor, también CC0). No hay recursos de terceros.
- **Autoría:** el código y la documentación se han escrito con un asistente
  de IA (Claude, de Anthropic), dirigido y revisado por el autor del proyecto.
- **Archivos que acaban en los juegos de otros:**
  - la plantilla de `pypex new` (`src/pypex/plantilla/`), que se copia en
    cada proyecto nuevo;
  - el código de los tutoriales y ejemplos, pensado para copiarse.

## 3. Preguntas

### A. El permiso adicional

1. **¿Es válido** `LICENSE.exception` como permiso adicional de la sección 7
   de la GPLv3? ¿Conviene acercarlo a un modelo conocido, como la GCC Runtime
   Library Exception o la excepción de GNU Classpath?
2. **¿Cubre los casos reales?** «Combine» debe abarcar estos tres:
   - un juego que hace `import pypex`;
   - una carpeta que se distribuye con PyPex dentro;
   - un ejecutable que lo empaqueta todo.

   ¿Basta la definición de «Work» («links to, imports, embeds or otherwise
   combines»)?
3. **Forks sin la excepción:** la sección 7 permite a quien redistribuye
   **quitar** los permisos adicionales. Si alguien publica una versión de
   PyPex sin la excepción, ¿qué pasa con los juegos hechos sobre ella? ¿Hay
   que advertirlo o hacer algo?
4. **Obligación de dar el código del motor:** la condición 1.b exige poner a
   disposición el código de PyPex al distribuir un juego, aunque no se haya
   modificado. Para quien publica en itch.io o Steam, ¿basta con enlazar la
   versión exacta del repositorio oficial? ¿Se puede simplificar en el texto
   para el motor sin cambios?
5. **Tiendas y consolas:** la sección 6 de la GPLv3 pide «información de
   instalación» en productos de usuario, y la sección 3 trata las medidas
   técnicas de protección. ¿Impide esto publicar en tiendas cerradas
   (móviles, consolas) un juego que lleve PyPex? ¿El permiso debe eximirlo de
   forma explícita?
6. **Redacción:**
   - «PyPex» incluye la documentación y los ejemplos: ¿es correcto?
   - La condición 1.e trata nombres y logotipos.
   - La sección 5 dice que la GPLv3 sigue aplicándose si se anula una parte.

   ¿Algún término es ambiguo o poco práctico?
7. **GPL-3.0-only y no «or later»:** es una elección deliberada. ¿Tiene
   consecuencias que convenga conocer, por ejemplo con código GPL-3.0-or-later
   o con una futura GPLv4?

### B. Titularidad

8. **¿Quién es el titular de los derechos?** El borrador dice «the PyPex
   authors», que es vago. ¿Qué nombre debe figurar? Además, con código escrito
   con ayuda de IA, ¿qué partes tienen protección de derechos de autor y
   quién puede licenciarlas, según la jurisdicción del autor?
9. **Contribuciones futuras:** para que el permiso siga valiendo para todo el
   código, ¿basta con que cada contribución se acepte con la misma licencia y
   la excepción (por ejemplo, con un DCO), o hace falta un acuerdo de
   contribución (CLA)?

### C. Lo que no es el motor

10. **Plantilla y código para copiar:** ¿conviene ceder al dominio público la
    plantilla de `pypex new` y el código de tutoriales y ejemplos (CC0 o
    0BSD), para que un juego nuevo no empiece con código GPL, aunque la
    excepción lo permita?
11. **Documentación:** `docs/` y los tutoriales no tienen licencia asignada
    en `docs/licencia.md`. ¿Cuál? (La misma del motor, CC BY-SA 4.0, que es
    compatible en un sentido con la GPLv3, u otra.)
12. **Recursos generados por scripts:** ¿pueden ir con la misma licencia que
    los ejemplos sin más trámite?

### D. Terceros

13. **pygame-ce y sus bibliotecas:** ¿qué hay que incluir al distribuir PyPex
    y al distribuir un juego, sobre todo como ejecutable?
    - Textos de licencia, avisos y posibilidad de sustituir las bibliotecas
      LGPL.
    - Esto es urgente: el paquete de pygame-ce no trae esos textos.
14. **Fuente por defecto (GNU FreeFont):** ¿obliga a algo a los juegos que la
    usan y a los ejecutables que la incluyen? ¿Debe PyPex avisar, o traer
    otra fuente por defecto con licencia más sencilla?

### E. Nombre

15. **«PyPex»:** ¿hay que comprobar conflictos de nombre o de marca antes de
    publicar? Por ejemplo, en PyPI o con la herramienta de Python «PEX».
    ¿Conviene registrarlo?

### F. Alternativa

16. **¿Compensa el copyleft?** LÖVE, el motor que inspira a PyPex, usa la
    licencia zlib, que es permisiva. Con una licencia permisiva (zlib, MIT)
    los juegos serían libres sin necesidad de excepción, y las preguntas 3, 4
    y 5 desaparecen; a cambio, quien modifique el motor no tendría que
    compartir sus cambios. ¿Qué recomienda la persona que revisa? La decisión
    es del autor del proyecto.

## 4. Lo que debe responder el autor del proyecto

Antes o durante la revisión:

- Nombre del titular de los derechos que debe figurar.
- País o jurisdicción del autor.
- Si mantiene el copyleft del motor (pregunta 16).
- Si quiere que la plantilla y los ejemplos sean de dominio público
  (pregunta 10).

## 5. Qué se hará después de la revisión

Lo técnico lo puede hacer el proyecto en cuanto haya respuestas
(lista de `docs/licencia.md`):

1. Ajustar `LICENSE.exception` y `docs/licencia.md` con lo que salga.
2. Declarar la licencia en `pyproject.toml`.
3. Comprobar que el paquete de código fuente (sdist) incluye `LICENSE` y
   `LICENSE.exception`. El wheel ya los incluye.
4. Añadir el aviso de la sección 6 del permiso a los archivos del motor.
5. Incluir los avisos de terceros: pygame-ce, sus bibliotecas y la fuente.
6. Registrar la decisión final, cerrar la cuestión A-002 y la tarea P00-07.
