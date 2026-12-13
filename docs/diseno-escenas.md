# Escenas en PyPex 0.5 — diseño

**Estado:** acordado con el usuario el 13 de diciembre de 2026 (D-038,
D-039). Implementado; el comportamiento exacto está en el
[contrato](contrato-api.md). Guía para quien aprende:
[`tutorial/escenas.md`](tutorial/escenas.md).

## 1. El problema

Medido en los tres juegos de referencia antes de 0.5:

| Juego | Líneas | Funciones | Preguntas por `state` | `global` |
| --- | --- | --- | --- | --- |
| Invasores | 314 | 21 | 7 | 12 |
| Brinco | 388 | 21 | 11 | 9 |
| Fortín | 673 | 44 | 19 | 25 |

En Fortín, seis pantallas viven en una variable de texto; cada pantalla está
repartida entre `update`, `draw`, `keypressed` y `mousepressed`, y la pausa
recuerda a mano de dónde venía (`paused_from`). El motor no ofrecía otra forma
de hacerlo: el contrato decía «una variable `state` y un `if`».

## 2. Principios

- **Code first** (usuario): un juego se hace con código; nada de editor.
- **LÖVE** (D-022): sin clases obligatorias ni registros; las mismas
  funciones de siempre. En LÖVE esto lo resuelven librerías como
  `hump.gamestate`; en Python un módulo ya es una «tabla de funciones».
- **Opcional:** un juego de un archivo no cambia en nada.

## 3. La API

```python
px.scene.switch(escena, *args, **kwargs)   # quita todas, pone esta; args → enter
px.scene.push(escena, *args, **kwargs)     # encima de la actual, que se congela
px.scene.pop()                             # quita la de arriba
px.scene.current()                         # la de arriba, o None
```

Una escena es un módulo, un diccionario o un objeto (no una clase) con
cualquiera de `load`, `update(dt)`, `draw`, `keypressed(key)`,
`keyreleased(key)`, `mousepressed(x, y, button)`, `mousereleased(x, y, button)`
y, solo en escenas, `enter(...)`, `leave()`, `pause()` y `resume()`.

| Decisión | Por qué |
| --- | --- |
| Solo la de arriba recibe `update` y la entrada; **todas** se dibujan, de abajo arriba. | La pausa y «mapa superado» de Fortín se ven encima de la partida congelada sin código extra. Si una escena tapa toda la pantalla, basta con que dibuje un fondo. |
| Cada escena empieza a dibujar sin el desplazamiento de cámara de la anterior. | Si la partida usa `translate`, la pausa no debe heredarlo. |
| `load()` una vez por escena y por `run`, la primera vez que se usa. | Es el sitio de cargar imágenes, como en el juego. |
| `enter` recibe los argumentos de `switch` o `push`. | Pasar datos a la escena nueva (`switch(partida, 1)`, `push(resultado, won=True)`) sin variables globales. |
| `pause()` y `resume()` al cubrir y descubrir. | Fortín necesita saber si tiene algo encima para no dibujar la torre bajo el puntero ni los botones. Son los nombres de `hump.gamestate`. |
| Los cambios son inmediatos. | Tras `switch`, la escena nueva ya está activa: lo que quede del fotograma (más teclas, `draw`) va a ella. Es lo más fácil de explicar. |
| Las funciones de `main.py` se siguen llamando, antes que las de la escena. | Un atajo global (F11, una captura) puede vivir en `main.py`. |
| Al terminar `run`, la pila se vacía sin llamar a `leave`. | Igual que el juego no recibe nada al cerrar la ventana. |
| Los avisos de nombres parecidos solo usan coincidencia exacta (sin mayúsculas ni `_`) para `enter`, `leave`, `pause` y `resume`. | Con parecido aproximado, `resumen` o `entra`, nombres españoles normales, daban falsos avisos. |

## 4. Compartir datos

Un módulo propio (`estado.py`) que todas importan con `import estado` y usan
como `estado.score`. Se enseña el error de `from estado import score` (copia
el valor). Lo que no cambia va en `datos.py` y se puede traer con
`from datos import ...`; los recursos se cargan una vez en `main.load()` y se
usan como `recursos.images`.

## 5. Fortín reorganizado (caso de referencia)

`main.py` (40 líneas), `datos.py`, `recursos.py`, `estado.py`, `interfaz.py` y
cinco escenas: `titulo.py`, `partida.py` (500), `pausa.py`, `mapa_superado.py`
y `resultado.py`.

| Medida | Antes | Después |
| --- | --- | --- |
| Preguntas por la pantalla actual | 19 | 0 (quedan 4 por la fase de la partida, preparación u oleada) |
| Variable `paused_from` | Sí | No: «Continuar» es `px.scene.pop` |
| `global` | 25 | 28, repartidas en 10 archivos |
| Archivo más largo | 673 | 500 |

No todo mejora: el número de `global` no baja, porque cada escena guarda su
propio estado en variables de módulo. Las reglas y cifras son las mismas; el
bot sigue ganando los dos mapas.

**Cambio visible:** el título dibuja el mapa 1 sin el panel inferior (antes
era la partida con un velo encima). El resto de pantallas se ve igual.

## 6. Alternativas descartadas

- **Studio con jerarquía e inspector:** sin escenas en el motor no hay nada
  que mostrar; contradice *code first* (D-038).
- **Clases `Scene` con herencia:** es lo que D-022 retiró.
- **Solo `switch`, sin pila:** obligaba a cada juego a guardar el estado de la
  partida durante la pausa, que es justo lo que se quería evitar.
- **Que el título fuera una escena encima de una partida nueva** (como se veía
  en 0.3): obliga a una escena a ponerse a sí misma con `push`, algo raro de
  explicar.
