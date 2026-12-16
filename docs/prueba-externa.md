# Prueba PyPex: instrucciones para quien prueba

Gracias por ayudar. Queremos saber si alguien que **no conoce PyPex** puede
instalarlo, hacer un juego y compartirlo **solo con la documentación**, sin
preguntarnos nada. Si te atascas, eso es justo lo que buscamos: anótalo y
sigue como puedas.

Dura entre una y dos horas. Sirve Linux o Windows (macOS aún no está
incluido). Necesitas Python 3.10 o posterior; si no lo tienes, instalarlo
también forma parte de la prueba.

## Qué hacer

Sigue la web en orden: <https://epimient.github.io/pypex/>

1. **Instalar y primer juego.** Haz el [inicio rápido](inicio-rapido.md):
   instalar, `pypex new`, `pypex run` y `pypex doctor`.
2. **Aprender.** Haz al menos los tres primeros pasos del
   [tutorial de Invasores](tutorial/README.md). Si te apetece, termínalo.
3. **Hacer algo tuyo.** Cambia el juego de `pypex new` (o el del tutorial):
   otro color, otra velocidad, una imagen tuya, un sonido. Lo que se te
   ocurra, aunque sea pequeño.
4. **Compartirlo.** Sigue [Publica tu juego](publica-tu-juego.md) hasta tener
   el `.zip`. Descomprímelo en otra carpeta y abre el juego desde allí.
5. **Opcional: itch.io.** Si quieres, súbelo a itch.io **en borrador**
   (Draft), como dice la guía, y descárgalo desde tu página.

**Si usas Windows**, fíjate además en esto al abrir el juego exportado:

- ¿Avisa Windows al abrirlo («Windows protegió su PC»)? ¿Pudiste abrirlo igual?
- ¿Se ve bien la ventana? ¿Funcionan el teclado y, si lo usa, el ratón?
- ¿Se oye el sonido?

## Qué anotar

Mientras pruebas, apunta en cualquier sitio:

- **Dónde te atascaste:** el paso, qué esperabas y qué pasó. Copia el error
  completo si apareció alguno.
- **Qué tuviste que buscar fuera** (en Google, en otra web, preguntando a
  alguien).
- **Qué te sobró o te confundió** de la documentación.
- **Cuánto tardaste** en cada parte, más o menos.
- **Tu sistema:** Linux o Windows (y versión), y la salida de `pypex version`.

## Cómo enviarlo

Abre un informe en GitHub con la plantilla «Informe de prueba»:
<https://github.com/epimient/pypex/issues/new?template=prueba.yml>

Si no tienes cuenta de GitHub, envía tus notas a la persona que te pidió la
prueba. No hace falta que esté bien redactado: valen las notas tal cual.

## Qué no hace falta

- Saber programar juegos. Basta con saber un poco de Python.
- Terminar todo: si te quedas bloqueado en un paso, ese bloqueo ya es un
  resultado.
- Publicar nada en público.
