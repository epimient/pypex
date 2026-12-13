# Plan de trabajo para PyPex 0.5 — Estructura: escenas y proyectos de varios archivos

**Estado:** acordado con el usuario el 13 de diciembre de 2026 en conversación
(«va las 3. si hagamosla compartir, ok me aprece, procedamos»). Todas las
tareas están cerradas en Linux, incluida la prueba manual del usuario;
Windows sigue pendiente (P01-05). Diseño en
[`diseno-escenas.md`](diseno-escenas.md).

## Qué cambia respecto al plan maestro

El plan maestro reservaba 0.5 para **Studio** («jerarquía de escenas,
inspector y explorador de recursos»). Eso se escribió antes de D-022: desde
entonces PyPex no tiene escenas ni entidades que un editor pueda mostrar. El
usuario lo reformuló así: *code first*; un juego se hace con código, y
«escenas» debe entenderse como **organización del código**, para que un juego
no tenga que ser un solo `main.py`. Studio pasa a una versión posterior
(D-038).

Criterio de salida de 0.5: **un juego con varias pantallas se reparte en
archivos con las funciones de siempre, sin que ninguna pregunte en qué
pantalla está, y un juego de un solo archivo sigue igual.**

## Lo acordado con el usuario

| Pregunta | Respuesta |
| --- | --- |
| ¿Una escena es un módulo, un diccionario o un objeto? | Las tres («va las 3»); se enseña el módulo. |
| ¿Pila con `push` y `pop`, para la pausa encima de la partida? | Sí («si hagamosla»). |
| ¿Datos compartidos en un módulo propio (`estado.py`)? | Sí («compartir, ok me parece»). |
| ¿Caso de referencia? | Reorganizar Fortín (propuesta; el usuario dijo «procedamos»). |

## Tareas

| ID | Tarea | Criterio de aceptación |
| --- | --- | --- |
| P05-01 | Plan de 0.5 y cambio de la hoja de ruta. | Este documento; D-038 registrada; plan maestro actualizado. |
| P05-02 | Diseño de las escenas. | [`diseno-escenas.md`](diseno-escenas.md); D-039 con la API. |
| P05-03 | `px.scene`: `switch`, `push`, `pop`, `current`, y `enter`, `leave`, `pause`, `resume` en las escenas. | Orden de llamadas, pila, quién recibe `update`, entrada y `draw`, cámara por escena, errores en español y avisos de nombres parecidos, probados; un juego sin escenas no cambia. |
| P05-04 | Fortín organizado en escenas. | Mismas reglas y cifras: las pruebas de 0.3 adaptadas pasan y el bot gana los dos mapas; ninguna función pregunta en qué pantalla está; el juego en un archivo se conserva como paso 7 del tutorial. |
| P05-05 | Guía «Organizar un juego en escenas» y ejemplo pequeño. | [`tutorial/escenas.md`](tutorial/escenas.md) y `examples/escenas/`; cada línea de código de la guía existe en el código real (prueba). |
| P05-06 | `pypex doctor` con proyectos de varios archivos. | Revisa los recursos de todos los `.py` de la carpeta y las funciones de cada archivo usado como escena. |
| P05-07 | Verificación manual. | El usuario juega a Fortín reorganizado y al ejemplo en Linux; Windows con P01-05. |

## Fuera de alcance

Studio y cualquier editor visual (D-038), entidades o componentes, un árbol
de nodos, transiciones animadas entre escenas, guardar partidas y una segunda
plantilla de `pypex new` (A-013 sigue: una sola).

## Estado a 13 de diciembre de 2026

| ID | Estado | Evidencia |
| --- | --- | --- |
| P05-01 | Cerrada | Este documento; D-038. |
| P05-02 | Cerrada | `diseno-escenas.md`; D-039. |
| P05-03 | Cerrada | `src/pypex/scene.py`; `tests/test_scene.py` (8 pruebas). |
| P05-04 | Cerrada en Linux | `games/defense/` en 10 archivos; `tests/test_defense.py` (23 pruebas, el bot gana con `dt` 0,1 y 1/30); capturas del título, la pausa y «mapa superado» revisadas. |
| P05-05 | Cerrada | `docs/tutorial/escenas.md`, `examples/escenas/`, `tests/test_guia_escenas.py` (6 pruebas). |
| P05-06 | Cerrada | `src/pypex/_doctor.py`; Fortín y el ejemplo pasan sin avisos de proyecto. |
| P05-07 | Cerrada en Linux | El usuario probó Fortín reorganizado y el ejemplo con ventana real: «todo va bien según mis pruebas» (13/12/2026). Windows con P01-05. |
