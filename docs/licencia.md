# Licencia de PyPex

**Estado:** borrador para revisión. Los textos están redactados, pero **no se
declaran vigentes** hasta que una persona responsable los revise y los adopte
formalmente. Este documento no es asesoramiento jurídico.

## Textos

| Archivo | Contenido |
| --- | --- |
| `LICENSE` | Texto oficial de la GNU General Public License, versión 3, sin cambios. |
| `LICENSE.exception` | Permiso adicional de PyPex para juegos, complementos y herramientas, redactado como permiso de la sección 7 de GPLv3. |

La licencia del motor es **GPL-3.0-only**: se aplica la versión 3 exacta, no
“o cualquier versión posterior”. El permiso adicional no sustituye a GPLv3 ni
relicencia el motor; añade una excepción para el software que se combina con
él.

## Alcance

| Componente | Licencia | Notas |
| --- | --- | --- |
| `src/pypex` y empaquetado | GPL-3.0-only + `LICENSE.exception` | Código del motor. Las modificaciones al motor se distribuyen con la misma licencia. |
| `tests/` | GPL-3.0-only + `LICENSE.exception` | Pruebas del motor. |
| `examples/` y sus recursos | GPL-3.0-only + `LICENSE.exception` | Los ejemplos se distribuyen con el motor. El permiso adicional permite incorporar su código y recursos a un juego propio. |
| Juegos, complementos y herramientas de terceros | La licencia que elija su autor | Deben cumplir GPLv3 para PyPex y las licencias de terceros. |
| `pygame-ce` y SDL | LGPL-2.1 y licencias de SDL | No se relicencian; se distribuyen con sus propios textos. |
| Python | PSF License | Requisito del entorno de ejecución, no del repositorio. |

## Qué permite el permiso adicional

- Combinar PyPex con un juego, complemento o herramienta y distribuir el conjunto
  bajo los términos que elija el autor, incluidos términos propietarios.
- Copiar o adaptar el código y los recursos de los ejemplos dentro de ese
  trabajo.
- Mantener el código propio del juego sin publicarlo.

## Qué exige

- Cumplir GPLv3 para PyPex y para cualquier modificación del motor.
- Poner a disposición el código fuente de PyPex —incluidas las modificaciones
  al motor— bajo GPLv3 con el permiso adicional cuando se distribuya el
  conjunto.
- Conservar avisos de copyright, licencia y el propio permiso.
- No relicenciar PyPex ni presentar una versión modificada como si fuera el
  PyPex oficial.
- No sugerir respaldo de los autores con sus nombres, marcas o logotipos.
- Respetar las licencias de terceros.

## Qué no permite

- Distribuir PyPex, solo o como parte de otro paquete, sin GPLv3 y sin el
  permiso adicional.
- Cambiar la licencia de PyPex o de sus ejemplos como se distribuyen en este
  repositorio.
- Usar el nombre o los logotipos de PyPex para promocionar un trabajo derivado
  como si fuera oficial.
- Omitir el código fuente de PyPex cuando se distribuye un juego que lo
  incorpora.

## Publicación: lista de comprobación

Antes de publicar el paquete o declarar que los juegos pueden usar cualquier
licencia:

1. Revisión humana del texto de `LICENSE.exception`, incluida su validez como
   permiso de la sección 7 de GPLv3.
2. Confirmar que los ejemplos y recursos tienen derechos suficientes para
   distribuirse con el repositorio.
3. Incluir `LICENSE` y `LICENSE.exception` en el sdist y en el wheel, o
   enlazarlos desde los metadatos del paquete. El wheel ya los incluye
   automáticamente en `pypex-0.0.0.dist-info/licenses/`; falta comprobar el
   sdist.
4. Declarar la licencia en `pyproject.toml` y en la ficha del paquete.
5. Añadir el aviso de la sección 6 de `LICENSE.exception` a los archivos de
   código del motor.
6. Registrar la decisión final en `docs/decisiones/README.md` y cerrar P00-07.

## Situación actual

Las dudas para la revisión legal están ordenadas en
[`licencia-preguntas.md`](licencia-preguntas.md) (13 de diciembre de 2026).
La primera revisión recomienda cambiar a MPL-2.0 y está resumida en
[`licencia-revision.md`](licencia-revision.md); pendiente de decisión.


D-008 fija la intención: GPL-3.0-only para el motor y libertad de licencia
para los juegos. A-002 sigue abierta hasta que la revisión anterior termine.
Mientras tanto, el repositorio no se publica y `pyproject.toml` no declara
metadatos de licencia.

El wheel `pypex-0.0.0-py3-none-any.whl` incluye `LICENSE` y
`LICENSE.exception` en `pypex-0.0.0.dist-info/licenses/`. Esa inclusión no
implica que el permiso esté adoptado.
