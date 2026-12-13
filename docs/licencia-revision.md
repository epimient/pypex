# Licencia de PyPex: primera revisión recibida

**Estado:** recibida el 13 de diciembre de 2026 en respuesta a
[`licencia-preguntas.md`](licencia-preguntas.md). Es una **propuesta
pendiente de aprobación del autor**: ninguna licencia está adoptada, y
`LICENSE`, `LICENSE.exception` y `pyproject.toml` no cambian hasta que el
autor decida (A-002, P00-07). La propia revisión advierte que parte de la
legislación colombiana, que no sustituye un concepto jurídico profesional y
que no vio el texto íntegro de `LICENSE.exception`.

## Recomendación principal

Sustituir GPL-3.0-only con permiso adicional por **MPL-2.0** (copyleft por
archivo): quien distribuya archivos del motor, modificados o no, debe dar su
código; los archivos propios del juego pueden ser privativos, incluso en un
mismo ejecutable. Así no hace falta una excepción propia.

**Lo que se acepta a cambio:** una extensión del motor escrita en archivos
nuevos, sin código MPL, puede quedar cerrada. Si eso no es aceptable, la
revisión propone estudiar LGPL-3.0 antes de decidir.

| Componente | Licencia propuesta |
| --- | --- |
| Motor (`src/pypex`), comando `pypex`, pruebas | MPL-2.0 |
| Plantilla de `pypex new`, ejemplos y código de tutoriales | 0BSD |
| Documentación | CC BY 4.0 |
| Imágenes y sonidos de ejemplo (generados por scripts propios) | CC0 1.0 |
| Fuente por defecto | Una con OFL 1.1 (propone Noto Sans) en lugar de GNU FreeFont |
| Nombre y logotipo | Política de marcas aparte |
| Dependencias | Las suyas |

## Respuestas a las preguntas

- **A1–A7 (si se mantuviera GPL + excepción):** la sección 7 lo permite; la
  excepción de GNU Classpath es el modelo más cercano; un enlace genérico a
  GitHub no basta como oferta de código; tiendas cerradas y DRM pueden chocar
  con la GPLv3 y la excepción no puede eximir de las obligaciones de
  pygame-ce. Son razones para preferir una licencia estándar.
- **B1, titularidad:** titular propuesto, el autor en persona (Colombia,
  2026), **a verificar**: si PyPex se hizo dentro de obligaciones laborales,
  de investigación o de un contrato con la universidad, el art. 28 de la
  Ley 1450 de 2011 puede presumir cesión de derechos patrimoniales. Sobre la
  IA: la Decisión Andina 351 reconoce como autor a la persona física; lo
  generado solo por IA puede no estar protegido. Conservar la evidencia de la
  aportación humana (commits, decisiones, diseños, pruebas) y revisar los
  términos de Anthropic del servicio usado.
- **B2, contribuciones:** DCO 1.1 y cada aporte con la licencia del componente;
  CLA solo si en el futuro se quiere relicenciar o vender licencias.
- **C:** la tabla anterior. 0BSD en lugar de dominio público porque en
  Colombia los derechos morales son irrenunciables.
- **D1, pygame-ce:** LGPL-2.1-or-later, usable en juegos cerrados. Instalar con
  `pip` no es lo mismo que redistribuir: el futuro exportador sí debe cumplir
  todas las licencias empaquetadas. Recomienda exportar en carpeta (con
  `licenses/`, `THIRD_PARTY_NOTICES.txt` y la forma de obtener el código), no
  un ejecutable de un solo archivo, y auditar las bibliotecas por plataforma.
  Propone un comando `pypex licenses` (`--tree`, `--verify`, `--export`,
  `--sbom`).
- **D2, fuente:** FreeFont es GPL con excepción de documentos; dibujar texto
  no convierte el juego en GPL, pero redistribuir el archivo tiene
  obligaciones. Cambiar la fuente por defecto no basta si el exportador sigue
  copiando la de pygame-ce.
- **E, nombre:** comprobar PyPI, GitHub, SIPI de la SIC, WIPO Global Brand
  Database y dominios; la herramienta PEX justifica estudiar la similitud.
  Clases de Niza 9 y, si hay servicios, 42.

## Observaciones del agente

- La estructura de repositorio propuesta menciona `physics/` y un editor
  visual, que no existen (Studio quedó sin fecha, D-038). Lo aplicable es
  `LICENSES/`, `THIRD_PARTY_NOTICES.md`, `REUSE.toml`, cabeceras SPDX y un
  `LICENSE` por carpeta con licencia distinta.
- Los commits llevan la línea `Co-Authored-By: Claude`. Es una atribución de
  herramienta en git, no una declaración de coautoría jurídica; si el autor
  prefiere otra redacción, debe indicarlo.
- La comprobación de licencias de las dependencias encaja con el empaquetado
  de juegos previsto para 1.0; no se implementa sin plan.

## Decisiones que quedan al autor

1. Licencia del motor: MPL-2.0 (recomendada por la revisión), LGPL-3.0,
   mantener GPL-3.0-only con excepción, o una permisiva (zlib, MIT).
2. Licencias de plantilla, ejemplos, documentación y recursos (tabla).
3. ~~Confirmar la titularidad.~~ **Confirmada por el autor el 13 de
   diciembre de 2026:** «los derechos son míos». PyPex no está sujeto a una
   cesión a la universidad ni a otro contratante.
4. Cambiar la fuente por defecto.
