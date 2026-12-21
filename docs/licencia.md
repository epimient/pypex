# Licencia de PyPex

**Estado:** vigente desde el 13 de diciembre de 2026 (decisión D-040).
Titular: Eduardo Pimienta León (Colombia). Este documento explica las
licencias; no es asesoramiento jurídico. Lo que vale es el texto de cada
licencia en [`LICENSES/`](../LICENSES).

## En una frase

**Tu juego es tuyo:** puedes ponerle la licencia que quieras, también
privativa, venderlo y no publicar su código. Lo único que pide PyPex es que,
si distribuyes archivos del motor (modificados o no), ofrezcas su código.

## Qué licencia tiene cada parte

| Parte | Licencia | Qué significa para ti |
| --- | --- | --- |
| Motor (`src/pypex`), comando `pypex` y pruebas | [MPL-2.0](../LICENSES/MPL-2.0.txt) | Si distribuyes archivos de PyPex, modificados o no, ofrece su código con la misma licencia. Tus archivos no se ven afectados. |
| Plantilla de `pypex new` | [0BSD](../LICENSES/0BSD.txt) | El `main.py` que te crea es tuyo: sin obligaciones, ni siquiera citar. |
| Ejemplos (`examples/`), juegos de referencia (`games/`) y código de los tutoriales | 0BSD | Copia y adapta lo que quieras en tu juego. |
| Imágenes y sonidos de los ejemplos y juegos | [CC0 1.0](../LICENSES/CC0-1.0.txt) | Úsalos libremente. |
| Documentación (`docs/`, guías, este archivo) | [CC BY 4.0](../LICENSES/CC-BY-4.0.txt) | Puedes copiarla, traducirla o usarla en cursos, también de pago, citando a PyPex. Los fragmentos de código que contiene son 0BSD. |
| Skills para agentes de IA (`skills/`) | CC BY 4.0; su código, 0BSD | Instálalas y adáptalas citando a PyPex. El juego que hagas con ellas es tuyo y no tiene que citarlas. |
| Fuente por defecto (Noto Sans Bold, `src/pypex/fonts/`) | [OFL 1.1](../LICENSES/OFL-1.1.txt) | Puedes usarla y distribuirla con tu juego; no puedes venderla sola. |
| Logotipo (`assets/PYPEX_logo.svg`) e isotipo de la web | [Marca reservada](../LICENSES/LicenseRef-PyPex-Marca.txt) | Puedes mostrarlo sin cambios para hablar de PyPex o de tu juego hecho con PyPex; no puedes modificarlo ni usarlo como logotipo de otro proyecto. |
| Web (`web/`): generador, plantilla, estilos y JavaScript | MPL-2.0 | Como el motor. Las capturas de `web/img/` son CC0 y las fuentes de `web/fuentes/` (VT323, IBM Plex), OFL 1.1. |
| pygame-ce, SDL y demás dependencias | Las suyas | Ver [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md). |

El reparto exacto por carpeta está en [`REUSE.toml`](../REUSE.toml) y se
comprueba con `reuse lint` (especificación REUSE 3.3).

## Qué puedes hacer con tu juego

- Elegir su licencia: privativa, libre o la que quieras.
- Venderlo, en cualquier tienda, sin pagar nada al proyecto.
- No publicar su código.
- Modificar PyPex para ti sin compartir nada mientras no lo distribuyas.

## Qué te pide la MPL-2.0 si distribuyes PyPex

Solo aplica a los **archivos del motor**, no a los tuyos:

- Si tu juego se reparte como carpeta con código y quien juega instala PyPex
  con `pip`, no repartes PyPex: no hay nada que hacer.
- Si incluyes PyPex dentro de tu juego (por ejemplo, un ejecutable o una
  carpeta autocontenida): conserva los avisos de licencia, di dónde obtener
  el código de esos archivos (por ejemplo, el enlace a la versión exacta) y,
  si modificaste alguno, ofrece también tus cambios en esos archivos.
- Lo que escribas en archivos nuevos, aunque amplíe el motor, puede tener
  tu licencia.

Al empaquetar también debes cumplir las licencias de pygame-ce y sus
bibliotecas (LGPL y otras): ver [`THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).

## Qué no se permite

- Distribuir archivos de PyPex, o versiones modificadas de ellos, cerrando su
  código.
- Usar el nombre de PyPex para sugerir que un proyecto ajeno es oficial o está
  respaldado por el proyecto.

## Contribuir

Cada contribución se entrega con la licencia de la carpeta que modifica, y
cada commit lleva `Signed-off-by` (`git commit -s`): quien contribuye certifica
el Developer Certificate of Origin 1.1 (D-043, `CONTRIBUTING.md`).

## El paquete

En PyPI el nombre `pypex` es de otro proyecto (una biblioteca de polígonos).
PyPex se publica como **`pypex-engine`** (D-041): se instala con
`pip install pypex-engine` y se sigue usando con `import pypex` y el comando
`pypex`. Publicado desde la 0.5.0: <https://pypi.org/project/pypex-engine/>.

## Historia

Hasta el 13 de diciembre de 2026 la intención era GPL-3.0-only con un permiso
adicional propio para los juegos (D-008, borrador nunca adoptado). Las dudas
se ordenaron en [`licencia-preguntas.md`](licencia-preguntas.md); la revisión
recibida ([`licencia-revision.md`](licencia-revision.md)) propuso MPL-2.0, que
consigue lo mismo con una licencia estándar, y el autor la adoptó (D-040).
