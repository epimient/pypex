# Plan de trabajo para PyPex 1.0 — Versión estable

**Estado:** iniciado el 13 de diciembre de 2026, a petición del autor
(«trabajemos para la 1»), tras la revisión de lo que faltaba. Sustituye al
renglón de 1.0 del plan maestro como lista de tareas (D-044).

## Criterio de salida

Del plan maestro: **la documentación y la matriz de pruebas permiten a un
tercero crear y publicar un juego sin apoyo directo del equipo.** En concreto,
una persona ajena al proyecto, en Linux o en Windows:

1. instala PyPex desde PyPI,
2. hace un juego siguiendo la documentación pública,
3. lo empaqueta con un comando y
4. lo sube a una tienda (por ejemplo, itch.io) cumpliendo las licencias,

sin preguntarnos nada.

## Punto de partida (13/12/2026)

| Ámbito | Estado |
| --- | --- |
| API | 6 módulos con `__all__`, todo lo público documentado en el contrato; sin política de cambios. |
| Compatibilidad | Linux con Python 3.10–3.14 (286 pruebas). Windows nunca probado (P01-05); macOS sin evaluar. Sin integración continua. |
| Empaquetado de juegos | No existe. |
| Documentación | Completa, pero solo dentro del repositorio, que no es público. |
| Publicación | `pypex-engine` 0.5.0 preparado; falta la subida (token del autor). |

## Tareas

| ID | Tarea | Depende de | Criterio de aceptación |
| --- | --- | --- | --- |
| P10-01 | Plan de 1.0. | — | Este documento; D-044. |
| P10-02 | Política de versiones y de cambios de la API. | P10-01 | Sección en el contrato y D-045: qué es público, qué garantiza cada tipo de versión, cómo se avisa antes de quitar algo. |
| P10-03 | Registro de cambios. | P10-02 | `CHANGELOG.md` con 0.5.0 como primera versión publicada; se actualiza en cada tarea con cambios visibles. |
| P10-04 | Revisión final de la API. | P10-02 | Cada nombre público revisado (nombres, parámetros, errores, coherencia con LÖVE); los cambios que salgan, aplicados antes de 1.0 con su decisión. Lista congelada en el contrato. |
| P10-05 | Diseño del empaquetado de juegos. | P10-01 | `docs/diseno-empaquetado.md`: herramienta, formato de salida, avisos de licencia, qué se prueba. Aprobado por el autor (A-018). |
| P10-06 | `pypex export` en Linux. | P10-05 | Los tres juegos y el ejemplo de escenas se exportan, el resultado arranca en un Linux limpio sin Python instalado y lleva los avisos de licencia de todo lo que incluye. |
| P10-07 | Avisos de licencia automáticos. | P10-06 | El exportado incluye `LICENCIAS/` y `AVISOS.txt` (nombres fijados en D-054) con PyPex, Python, pygame-ce y sus bibliotecas, y cómo obtener el código de PyPex; una prueba falla si falta alguno. |
| P10-08 | Windows. | P10-06 | Pruebas automáticas en Windows (integración continua, A-020) y prueba manual de un juego exportado en un PC con Windows. Cierra P01-05. |
| P10-09 | Documentación pública. | A-020 | La documentación se puede leer sin clonar nada; los enlaces de `PYPI.md` apuntan allí. |
| P10-10 | Guía «Publica tu juego». | P10-07 | Del juego terminado a una página de itch.io, con lo que exigen las licencias. |
| P10-11 | Prueba con una persona ajena. | P10-09, P10-10 | Alguien que no ha visto el proyecto sigue la guía de inicio rápido, un tutorial y «Publica tu juego»; lo que le bloquee se corrige. |
| P10-12 | Publicación de 1.0. | Todas | Guía de cambios de 0.5 a 1.0, `CHANGELOG.md`, paquete en PyPI. |

## Decisiones del autor

Resueltas el 13/12/2026 como se proponía: A-018 → D-046, A-019 → D-047,
A-020 → D-048.

| ID | Pregunta | Propuesta del agente (aceptada) |
| --- | --- | --- |
| A-018 | ¿Con qué herramienta se empaquetan los juegos? | PyInstaller en modo carpeta (`--onedir`): el más usado con pygame, su licencia permite distribuir el resultado con cualquier licencia, y la carpeta deja sustituir las bibliotecas LGPL. |
| A-019 | ¿Entra macOS en 1.0? | No: 1.0 es Linux y Windows; macOS después, sin fecha. |
| A-020 | ¿Repositorio público (GitHub) con integración continua? | Sí: da la documentación pública (P10-09) y pruebas automáticas en Windows (P10-08) sin tener un PC con Windows. |

## Fuera de alcance de 1.0

Studio, web (aplazada por decisión del autor; D-078 documenta el prototipo), móviles, física y un ejecutable de un solo archivo
(dificulta cumplir la LGPL). Los mandos estaban fuera y entraron en 0.7 por
decisión del autor (D-059). La física con pymunk, sin API nueva, llega en
0.8 y `px.physics` en 0.11 (D-060 y D-072, [diseño](diseno-fisica.md)).

## Avance (16/12/2026)

- **Hechas:** P10-01 a P10-07, P10-09 (web pública) y P10-10 (guía «Publica
  tu juego»). Publicadas en PyPI 0.5.0, 0.6.0, 0.7.0, 0.8.0, 0.9.0, 0.9.1, 0.10.0,
  0.11.0, 0.12.0, 0.13.0 y 0.14.0. La 0.15.0 está preparada. La
  guía de cambios de P10-12 (`cambios-1.0.md`) está escrita hasta 0.15.0.
- **Pendientes, dependen de otras personas o equipos:** P10-08 (jugar un
  juego exportado en un PC con Windows; las pruebas automáticas en Windows
  ya pasan), P10-11 (prueba con una persona ajena, con
  [esta hoja](prueba-externa.md)) y P10-12 (publicar la 1.0 cuando las dos
  anteriores estén cerradas).
- **Prueba a mano pendiente de 0.10:** la vibración del mando (D-064) con un
  mando real, y The Blood Hunt con mando y en pantalla completa; qué
  comprobar, en [compatibilidad](compatibilidad.md#0100-18122026).
- **Prueba a mano pendiente:** Luciérnaga y Polvareda con un mando real
  (sin él, el autor jugó las dos); ver
  [compatibilidad](compatibilidad.md#0120-20122026).
- **Para más adelante (decisión del autor, 20/12/2026):** la física en el
  navegador. Se espera a que pygbag cargue pymunk (hoy no lo consigue, ver
  [compatibilidad](compatibilidad.md#sin-publicar-camino-a-013)); cuando salga
  una versión nueva de pygbag, repetir la prueba mínima y decidir si se retoma
  `pypex export --web` (D-078).
- **Añadido fuera del plan inicial:** guardado (`px.save`), sistema
  (`px.system`), mandos (`px.gamepad`, probado con un mando real de Switch
  en Linux), mezcla, recorte y grosor de línea, e icono de ventana (0.7,
  D-056 a D-059); física con pymunk y Derribo, ocultar el puntero y
  ventana ampliada y nítida (0.8, D-060 a D-062).
