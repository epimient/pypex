# THE BLOOD HUNT
## La última cacería
### Documento maestro de diseño del videojuego (GDD + dirección artística + arquitectura)

**Versión:** 1.0 — diseño conceptual consolidado  
**Fecha:** 17 de diciembre de 2026  
**Autor del proyecto:** Eduardo Pimienta León  
**Estado:** preproducción. Documento de referencia para el desarrollo, el arte, el diseño de sistemas y las pruebas.

> «No puedes detener la noche. Solo puedes demostrar cuánto tiempo eres capaz de sobrevivir a ella.»

---

## Índice

1. [Visión y decisiones fundamentales](#1-visión-y-decisiones-fundamentales)
2. [Historia y universo](#2-historia-y-universo)
3. [El cazador](#3-el-cazador)
4. [Ciclo de juego y reglas](#4-ciclo-de-juego-y-reglas)
5. [Controles y combate](#5-controles-y-combate)
6. [Los tres escenarios](#6-los-tres-escenarios)
7. [Bestiario](#7-bestiario)
8. [Arsenal y efectos](#8-arsenal-y-efectos)
9. [Hordas infinitas y dificultad](#9-hordas-infinitas-y-dificultad)
10. [Puntuación](#10-puntuación)
11. [Rachas y combos](#11-rachas-y-combos)
12. [Narrador y mensajes de combate](#12-narrador-y-mensajes-de-combate)
13. [Acontecimientos especiales](#13-acontecimientos-especiales)
14. [Experiencia y mejoras](#14-experiencia-y-mejoras)
15. [Dirección artística](#15-dirección-artística)
16. [Interfaz, HUD y menús](#16-interfaz-hud-y-menús)
17. [Muerte, resultados y clasificación](#17-muerte-resultados-y-clasificación)
18. [Diseño sonoro](#18-diseño-sonoro)
19. [Arquitectura técnica](#19-arquitectura-técnica)
20. [Persistencia de puntuaciones](#20-persistencia-de-puntuaciones)
21. [Plan de producción](#21-plan-de-producción)
22. [Pruebas y criterios de aceptación](#22-pruebas-y-criterios-de-aceptación)
23. [Referencias visuales y registro de decisiones](#23-referencias-visuales-y-registro-de-decisiones)

---

# 1. Visión y decisiones fundamentales

**THE BLOOD HUNT** es un videojuego arcade de acción y supervivencia 2D, visto desde arriba, en el que un cazador humano se enfrenta a hordas de vampiros y criaturas sobrenaturales en una región medieval gótica condenada a una noche interminable.

El jugador no debe escapar, completar una campaña tradicional ni esperar a que amanezca. Debe resistir, combatir, encadenar eliminaciones, mejorar su arsenal durante la partida y conseguir la mayor puntuación posible antes de morir. Cada cacería es una nueva oportunidad de superar sus propios récords y los de otros cazadores.

## 1.1 Ficha del juego

| Característica | Diseño |
|---|---|
| Nombre de trabajo | THE BLOOD HUNT |
| Subtítulo provisional | La última cacería |
| Género | Arcade survival, acción de hordas, roguelite |
| Perspectiva | 2D top-down, vista elevada ligeramente oblicua |
| Ambientación | Europa medieval ficticia, horror gótico |
| Jugadores | Un jugador por partida; competición por puntuaciones |
| Escenarios | Tres mapas abiertos y seleccionables |
| Enemigos | Hordas infinitas, con élites y jefes recurrentes |
| Fin de partida | Muerte del cazador |
| Objetivo competitivo | Mayor puntuación registrada |
| Progresión | Experiencia y mejoras durante cada partida |
| Persistencia | Historial y récords sin límite fijo de registros |
| Plataformas iniciales propuestas | Linux y Windows |
| Motor | Pendiente de elegir entre Godot y PyPex, sin alterar el diseño del juego |

## 1.2 Pilares

1. **Acción inmediata:** el jugador entra en la cacería rápidamente. El movimiento, los ataques y las esquivas deben ser precisos y satisfactorios.
2. **Hordas infinitas:** nunca existe una última oleada. La amenaza crece y evoluciona mientras el cazador siga vivo.
3. **Libertad espacial:** cada mapa es una zona abierta, explorable, con múltiples rutas y sin desplazamiento forzado de cámara.
4. **Puntuación y maestría:** las eliminaciones, la supervivencia, los combos y los acontecimientos producen un resultado medible.
5. **Rachas espectaculares:** cada gran hazaña tiene un reconocimiento visual y sonoro, con vocabulario propio del universo vampírico.
6. **Identidad gótica:** oscuridad, criaturas pálidas, arquitectura medieval, plata, carmesí, niebla y música inquietante.
7. **Rejugabilidad justa:** repetir una partida supone nuevas decisiones, combinaciones y oportunidades de récord, no depender de recompensas artificiales, esperas obligatorias o compras.

## 1.3 Cambio respecto al concepto anterior

El concepto inicial incluía expediciones, extracción, fabricación y refugio. La dirección vigente es más clara: **un arcade de supervivencia infinita y récords**.

Por tanto, quedan fuera de la primera versión:

- Extracción y evacuación como condición de victoria.
- Refugio obligatorio, economía de expediciones e inventario de botín persistente.
- Fabricación compleja y necesidades de comida o agua.
- Campaña lineal con final obligatorio.
- Pérdida de equipo permanente por morir.
- Clasificación en línea obligatoria.
- Armas de fuego modernas: el arsenal inicial se mantiene medieval y sobrenatural.

Los antiguos conceptos de refugio, monasterios y catacumbas pueden aportar narrativa o contenido futuro, pero no deben complicar el núcleo arcade.

---

# 2. Historia y universo

## 2.1 Prólogo

Durante siglos, las aldeas del valle de Black Hollow habían vivido bajo la protección de la Orden del Último Sol. Sus campanas anunciaban el amanecer; sus caminos comunicaban los pueblos, monasterios y fortalezas de una región rodeada de bosques antiguos.

Bajo aquel territorio descansaba algo que los libros de la Orden llamaban la Sangre Primera: una estirpe de criaturas que precedía a los reinos humanos. Sus miembros no eran simples bestias. Poseían conciencia, jerarquía, memoria y una voluntad común: recuperar las tierras que alguna vez les pertenecieron.

Durante mucho tiempo, los sellos de la Orden mantuvieron su poder contenido. Pero una noche, las campanas se detuvieron.

La luna adquirió el color de la sangre. Las iglesias quedaron vacías. Los caminos se llenaron de viajeros que ya no respiraban. Los vecinos comenzaron a desaparecer y regresaron transformados: piel pálida, ojos encendidos y un hambre que había borrado sus nombres y recuerdos.

Los supervivientes llamaron a aquella calamidad **la Gran Conversión**.

Primero cayeron las aldeas. Después, los bosques se llenaron de criaturas. Finalmente, los estandartes del Castillo Carmesí volvieron a ondear. Desde sus torres, los nobles de sangre convocaron a sus servidores.

La Orden envió cazadores. Algunos jamás regresaron. Otros regresaron convertidos.

Cuando el último santuario quedó en silencio, un cazador cruzó las puertas de Black Hollow. Llevaba una espada de plata, una ballesta, reliquias consagradas y el juramento de quienes habían muerto antes que él.

No esperaba liberación. No esperaba recompensa.

Solo había una certeza: la noche no terminaría por sí sola.

**Y todavía quedaban monstruos que cazar.**

## 2.2 La Gran Conversión

La plaga vampírica parte de una maldición sobrenatural. Los afectados pierden gradualmente su humanidad y quedan sometidos a una red de influencia ejercida por los vampiros superiores.

La jerarquía de la amenaza explica también la progresión jugable:

- **Los Convertidos:** antiguos humanos, numerosos, hambrientos y sin voluntad propia.
- **Las criaturas especiales:** mutaciones, bestias y guerreros condenados con capacidades particulares.
- **La nobleza vampírica:** seres inteligentes capaces de dirigir hordas y utilizar sangre y magia.
- **Los Señores de Sangre:** criaturas antiguas cuyo despertar intensifica la plaga.

La noche infinita es tanto un fenómeno narrativo como una regla arcade. Los enemigos siguen llegando porque la corrupción no ha sido destruida y el territorio está dominado por los poderes de la sangre.

## 2.3 La Orden del Último Sol

La Orden es una fraternidad de cazadores que estudia y combate lo sobrenatural. Sus miembros utilizan plata, hierro, símbolos consagrados, alquimia y disciplina marcial. Su emblema representa una espada levantada contra una luna de sangre.

En sus archivos existe un registro denominado **el Salón de los Cazadores**, donde se conservan los nombres y las hazañas de quienes se enfrentaron a la noche.

El registro de puntuaciones no es solamente una tabla de posiciones: representa el legado de cada cacería, integrado dentro de la ficción del juego.

## 2.4 Forma de contar la historia

El juego no necesita largas cinemáticas ni interrumpir el combate para narrar.

- Prólogo breve opcional al iniciar una nueva cacería.
- Descripciones de los tres territorios.
- Entradas desbloqueables del bestiario y arsenal.
- Arquitectura, símbolos, ruinas y detalles ambientales.
- Frases del narrador sobrenatural.
- Títulos obtenidos al final de las partidas.

Las historias, personajes secundarios y nuevos territorios se pueden ampliar después sin modificar la naturaleza arcade.

---

# 3. El cazador

El protagonista es un humano entrenado por la Orden, no un vampiro. Su poder proviene de su habilidad, equipamiento y reliquias de cacería.

## 3.1 Diseño visual

- Sombrero negro de ala ancha con una banda carmesí.
- Abrigo largo de cuero oscuro, con interior rojo desaturado.
- Cinturón de cuero, hebillas metálicas y bolsas de herramientas.
- Botas, guantes y protección ligera.
- Pequeña cruz o símbolo de la Orden.
- Silueta fácilmente reconocible incluso entre decenas de enemigos.

El mismo diseño se mantiene al equipar espada, ballesta, látigo, hacha, lanza o agua bendita. Cambian las poses y el arma; no la identidad del personaje.

## 3.2 Atributos iniciales de referencia

| Atributo | Valor conceptual | Propósito |
|---|---:|---|
| Salud máxima | 100 | Determina cuánto daño puede soportar. |
| Resistencia máxima | 100 | Recurso para esquivas y acciones que lo requieran. |
| Velocidad | 100 % | Referencia para modificadores de movimiento. |
| Daño | Según el arma | Evita que todas las armas funcionen igual. |
| Probabilidad crítica | 5 % | Punto de partida para golpes especiales. |
| Nivel de experiencia | 1 | Crece durante la partida. |

Estos números son parámetros iniciales de balance, no especificaciones finales. La escala del mundo, la velocidad real y el daño se deben probar con el movimiento y las animaciones.

---

# 4. Ciclo de juego y reglas

## 4.1 Una cacería completa

1. El jugador selecciona **Nueva cacería**.
2. Introduce o selecciona su nombre de cazador.
3. Selecciona uno de los tres escenarios.
4. Comienza con el cazador, un arma inicial y atributos base.
5. Se desplaza libremente, ataca y esquiva a los enemigos.
6. Las criaturas derrotadas otorgan puntos y experiencia.
7. Encadena eliminaciones para aumentar su racha y multiplicador.
8. Sube de nivel y obtiene mejoras para el resto de esa partida.
9. El director de hordas incrementa la amenaza conforme transcurre el tiempo.
10. Aparecen acontecimientos especiales, élites y jefes.
11. La partida continúa hasta que la salud del jugador llega a cero.
12. Se registra el resultado, se calcula su título y se actualiza la clasificación.
13. El jugador puede iniciar otra cacería, cambiar de escenario o regresar al menú.

```mermaid
flowchart TD
    A[Menú principal] --> B[Nombre y escenario]
    B --> C[Iniciar cacería]
    C --> D[Combatir y explorar]
    D --> E[Puntos, experiencia y combos]
    E --> F{Sube de nivel}
    F -->|Sí| G[Elegir mejora]
    F -->|No| H[Hordas más peligrosas]
    G --> H
    H --> I{¿Sigue vivo?}
    I -->|Sí| D
    I -->|No| J[Resultados y título]
    J --> K[Guardar puntuación]
    K --> L[Salón de los Cazadores]
    L --> A
```

## 4.2 Condición de victoria competitiva

No hay un ganador absoluto frente al mundo porque la cacería es infinita. El ganador de la clasificación es el jugador cuya partida válida registra la puntuación más alta.

Derrotar a un jefe no finaliza la cacería. Después de su muerte aparecen nuevas amenazas y, con el tiempo, otros jefes.

## 4.3 Libertad del mapa

Cada escenario ofrece movimiento libre en ocho direcciones, con una cámara que sigue al jugador. El mapa tiene límites físicos coherentes con la ambientación; “mapa libre” no significa necesariamente que el terreno sea infinito o procedural.

No hay caminos lineales obligatorios. Las plazas, senderos y patios permiten escapar de grupos, reunir enemigos, elegir rutas y encontrar zonas de combate favorables. Los edificios y obstáculos son parte táctica del escenario.

## 4.4 Reinicio de la partida

Al iniciar una nueva cacería:

- Salud y resistencia vuelven a sus valores iniciales.
- Racha, tiempo, puntos y experiencia vuelven a cero; el nivel comienza en uno.
- Las mejoras temporales anteriores se pierden.
- Los enemigos, botines y acontecimientos se reinician.
- El historial de resultados, ajustes y mejores marcas se conserva.

Por defecto, no habrá mejoras permanentes de daño o salud que otorguen ventajas competitivas entre jugadores. Los desbloqueos futuros pueden ser cosméticos, narrativos o estar disponibles bajo reglas de clasificación explícitas.

---

# 5. Controles y combate

## 5.1 Controles propuestos para PC

| Entrada | Acción |
|---|---|
| WASD o flechas | Movimiento en ocho direcciones |
| Ratón | Dirección de apuntado |
| Clic izquierdo | Ataque principal |
| Clic derecho | Ataque secundario o habilidad |
| Barra espaciadora | Esquiva |
| 1–4 | Seleccionar arma o ranura equipada |
| R | Recargar la ballesta si corresponde |
| Q | Utilizar reliquia o consumible equipado |
| Esc | Pausa y opciones |

El combate es manual y directo. El jugador elige cuándo atacar, en qué dirección, cómo posicionarse y cuándo esquivar. Se debe poder atacar mientras se camina cuando el arma lo permita.

En el futuro pueden añadirse modos de apuntado asistido o ataque automático opcional, pero no son parte del diseño obligatorio inicial.

## 5.2 Sensación del combate

Cada arma debe sentirse diferente a través de la animación, alcance, cadencia, daño y respuesta sonora. El jugador debe saber cuándo un golpe conecta, incluso cuando haya muchos enemigos.

- Espada: cortes precisos y rápidos.
- Ballesta: proyectiles rectos y sensación de impacto.
- Látigo: barridos amplios que controlan el espacio.
- Hacha: golpes lentos, pesados y contundentes.
- Lanza: ataques concentrados que penetran grupos.
- Agua bendita: control temporal de una zona.

## 5.3 Daño y colisiones

Una acción de ataque crea una ventana activa de daño. Los enemigos poseen zonas receptoras de impacto. El sistema valida el contacto, calcula el daño, aplica las consecuencias y emite un evento de combate.

Reglas propuestas:

- Un ataque no golpea al mismo enemigo repetidamente por cada fotograma, salvo que esté diseñado como daño continuo.
- El daño crítico, el empuje y la penetración se calculan de manera explícita.
- La esquiva consume resistencia y ofrece una breve protección configurable.
- El cazador tiene un periodo corto de recuperación tras recibir daño para evitar pérdidas instantáneas ilegibles cuando se encuentra rodeado.
- Los ataques peligrosos de élites y jefes tienen anticipaciones visuales y sonoras.
- El número de partículas, vibración de cámara y destellos debe limitarse para conservar la visibilidad.

## 5.4 Supervivencia

La salud disminuye con los ataques enemigos. La resistencia se recupera al dejar de realizar acciones que la consumen. Los objetos de curación y algunas mejoras ayudan a prolongar la partida.

El propósito no es convertir el juego en un simulador de hambre o escasez. La supervivencia surge principalmente del control de hordas, de la gestión de la vida y de las decisiones de combate.

---

# 6. Los tres escenarios

Todos los escenarios son abiertos y tienen hordas infinitas. Constituyen tres niveles de dificultad y ambientes distintos; no son tres oleadas que deban completarse consecutivamente.

## 6.1 Nivel I — Black Hollow

**El pueblo donde comenzó la Gran Conversión.**

Una aldea de piedra y madera, plazas adoquinadas, casas oscuras, una iglesia profanada, lápidas, barreras de madera y antorchas. Las callejuelas desembocan en zonas amplias que permiten combatir a grandes grupos.

- Dificultad de entrada: baja.
- Enemigos predominantes: aldeanos, aldeanas y monjes convertidos.
- Amenazas posteriores: reptantes, acechadores, murciélagos, desollados y nobles.
- Elementos: plaza central, cementerio, iglesia, caminos, viviendas derruidas.
- Estilo: piedra fría, sombras grises y luz cálida de antorchas.
- Objetivo de diseño: enseñar el movimiento, las armas, las rachas y la lectura de hordas.

**Mensaje de entrada:** «Aquí comenzó la maldición. Aquí comenzará tu leyenda.»

## 6.2 Nivel II — Bosque de los Condenados

**El camino que los vivos dejaron de cruzar.**

Árboles retorcidos, senderos de tierra, ruinas, capillas abandonadas, tumbas ocultas y niebla. Las rutas se interconectan con claros abiertos donde el jugador puede reorganizarse.

- Dificultad de entrada: media.
- Enemigos predominantes: acechadores, reptantes, murciélagos y convertidos.
- Amenazas posteriores: desollados, monjes, nobles y sacerdotes de sangre.
- Elementos: claros, puentes pequeños, criptas, árboles y ruinas.
- Estilo: verdes enfermizos, marrones negros, niebla azul grisácea y carmesí.
- Objetivo de diseño: premiar la movilidad, las esquivas y el control de espacio.

**Mensaje de entrada:** «El bosque conoce tu nombre. Los muertos también.»

La niebla puede reducir el contraste ambiental, pero no debe ocultar ataques inevitables o impedir reconocer al cazador.

## 6.3 Nivel III — Castillo Carmesí

**El dominio de los antiguos señores.**

Un castillo gótico con patios, corredores de piedra, balcones, salas ceremoniales, estatuas y ventanales teñidos de rojo. Las hordas surgen de múltiples accesos y pueden incluir enemigos armados.

- Dificultad de entrada: alta.
- Enemigos predominantes: caballeros condenados, nobles, desollados y sacerdotes.
- Amenazas posteriores: hordas mixtas y señores de sangre recurrentes.
- Elementos: patio principal, claustros, grandes salas, puertas, altares y accesos a catacumbas.
- Estilo: piedra negra, plata envejecida, tapices carmesí y velas.
- Objetivo de diseño: exigir dominio del combate y planificación de rutas sin convertir el escenario en un laberinto injusto.

**Mensaje de entrada:** «Has entrado en el reino de los inmortales. Enséñales a morir.»

## 6.4 Criterios comunes

- Rutas alternativas y espacios suficientes para esquivar.
- Puntos de generación fuera del área visible o con aviso de aparición.
- Colisiones coherentes con los elementos visuales.
- Zonas de combate claras y obstáculos que no bloqueen arbitrariamente la cámara.
- Cada mapa puede seleccionarse y posee un historial independiente; la clasificación general también identifica el escenario.

---

# 7. Bestiario

Los enemigos comparten una estética de piel pálida, ojos rojos, ropajes medievales y materiales envejecidos, pero deben diferenciarse por silueta y comportamiento.

| Enemigo | Clase | Comportamiento | Puntos base propuestos |
|---|---|---|---:|
| Aldeano convertido | Común | Persigue, rodea y ataca a corta distancia. | 10 |
| Aldeana convertida | Común | Variante visual del convertido, misma función de horda. | 10 |
| Monje profanado | Común avanzado | Más resistente; puede tener resistencia parcial a efectos sagrados. | 25 |
| Reptante | Especial | Se mueve a cuatro patas, se aproxima velozmente. | 30 |
| Acechador | Especial | Intenta cerrar rutas y atacar desde ángulos laterales. | 50 |
| Desollado | Especial pesado | Lento, resistente, golpe contundente con aviso previo. | 150 |
| Murciélago de sangre | Enjambre | Vuela y dificulta la movilidad; vida baja individual. | 15 |
| Caballero condenado | Especial blindado | Armadura, ataques de espada y posible defensa frontal. | 100 |
| Barón de sangre | Élite / noble | Ataques sobrenaturales y desplazamientos breves por sombras. | 500 |
| Condesa carmesí | Élite / noble | Invoca convertidos o murciélagos y controla zonas. | 750 |
| Obispo profanado | Élite / soporte | Maldice al jugador y fortalece criaturas cercanas. | 1.000 |
| Rey de la noche | Jefe | Ataques por fases, invocaciones y áreas de peligro. | 5.000 |

Las cifras corresponden al balance inicial acordado como propuesta. La vida, velocidad, daño, resistencia y frecuencia de aparición se parametrizarán por especie.

## 7.1 Inteligencia artificial

Estados comunes:

- Aparición.
- Persecución.
- Aproximación y separación del grupo.
- Preparación del ataque.
- Ataque.
- Recuperación.
- Aturdimiento o retroceso, si corresponde.
- Muerte y liberación al sistema de reutilización.

Los enemigos comunes deben tener una lógica económica. Los especiales pueden emplear estados específicos; los jefes tienen patrones y fases.

## 7.2 Jefes recurrentes

Los jefes son momentos culminantes de una cacería, no un final. Derrotarlos concede una gran cantidad de puntos, experiencia y anuncios especiales. El director puede volver a invocar al mismo tipo o a variantes cuando transcurra suficiente tiempo.

Los enfrentamientos deben estar integrados con las hordas; puede reducirse temporalmente la aparición de criaturas comunes para evitar saturación excesiva.

---

# 8. Arsenal y efectos

El arsenal base se mantiene coherente con la ambientación medieval. Cada arma es un modo distinto de combatir contra la horda.

| Arma | Función | Característica | Efecto visual |
|---|---|---|---|
| Espada de plata | Cuerpo a cuerpo | Rápida, barrido de arco y daño moderado. | Corte dorado o marfil en arco. |
| Ballesta | Distancia | Precisión, alcance y ciclo de recarga. | Virote de plata con estela luminosa. |
| Látigo consagrado | Control | Barrido amplio, alcance intermedio y empuje. | Trayectoria curva de luz sagrada. |
| Hacha de ejecución | Cuerpo a cuerpo pesado | Ataque lento, daño elevado y retroceso. | Media luna carmesí y plata. |
| Lanza de plata | Penetración | Estocada estrecha de largo alcance. | Estela lineal y destello de impacto. |
| Agua bendita | Daño de área | Arroja un vial que crea una zona sagrada temporal. | Salpicadura azul clara y círculo dorado. |

## 8.1 Datos mínimos de cada arma

- Identificador y nombre.
- Tipo de ataque.
- Daño de base.
- Intervalo entre ataques.
- Alcance, área o tamaño del proyectil.
- Duración del ataque y ventana de impacto.
- Número de objetivos máximos o penetración.
- Retroceso y consumo de resistencia, cuando aplique.
- Recarga y capacidad, cuando aplique.
- Sprite, animación, efecto visual y sonido.
- Mejoras compatibles.
- Condiciones de evolución.

La ballesta tendrá un ciclo de recarga para diferenciarla de las armas cuerpo a cuerpo. El acceso a virotes y munición debe ser suficiente para mantener el ritmo arcade; el diseño inicial no depende de fabricar munición.

## 8.2 Animaciones y efectos desacoplados

El arte del personaje y el efecto del ataque se implementan como componentes independientes. El efecto se activa con el ataque y sigue su dirección, duración y posición.

Esto permite ampliar el alcance, añadir proyectiles, cambiar colores por mejoras y reutilizar VFX sin redibujar todo el personaje. Un efecto visual no debe sustituir la lógica de impacto: cada sistema sigue siendo verificable por separado.

## 8.3 Evoluciones propuestas

- Espada de plata → Espada del Último Sol: barrido más amplio y posibilidad de segundo corte.
- Ballesta → Ballesta de repetición: varios virotes o mayor cadencia.
- Látigo → Azote de los condenados: alcance y control ampliados.
- Hacha → Verdugo carmesí: ondas de corte adicionales.
- Lanza → Lanza de la aurora: penetración creciente.
- Agua bendita → Círculo de purificación: zona sagrada más extensa y persistente.

Las evoluciones son propuestas para una versión con mayor profundidad. El prototipo debe validar primero el comportamiento base.

---

# 9. Hordas infinitas y dificultad

## 9.1 El director de hordas

El **HordeDirector** controla qué criaturas aparecen, cuándo lo hacen, en qué puntos y en qué cantidades. No es una secuencia cerrada de oleadas. Utiliza el tiempo transcurrido, el escenario, los enemigos activos y un presupuesto de aparición para generar un flujo continuo de amenazas.

El sistema debe hacer que la noche parezca viva y cambiante. El cazador no siempre tendrá enemigos a la misma distancia o del mismo tipo.

## 9.2 Progresión temporal propuesta

| Tiempo de supervivencia | Amenaza predominante |
|---|---|
| 0–2 minutos | Convertidos comunes. |
| 2–5 minutos | Acechadores y mayor densidad. |
| 5–10 minutos | Desollados, reptantes y enjambres. |
| 10–15 minutos | Caballeros condenados, más enemigos mixtos. |
| 15–20 minutos | Vampiros nobles y ataques especiales. |
| 20–30 minutos | Señores de sangre y amenazas combinadas. |
| Desde 30 minutos | Composiciones variables, jefes recurrentes y escalado progresivo. |

Cada escenario altera la composición y la dificultad de entrada. Los tiempos son referencias y deberán calibrarse según la duración real de las primeras partidas.

## 9.3 Escalado controlado

Pueden modificarse:

- Frecuencia de aparición.
- Número de criaturas por grupo.
- Peso de especies especiales.
- Salud y daño enemigos dentro de rangos configurados.
- Frecuencia de élites y jefes.
- Presión sobre las rutas.

El sistema no debe incrementar todas las estadísticas sin límite de forma exponencial. La velocidad tiene que conservar ventanas razonables para esquivar; el número de entidades activas tiene un límite técnico. Cuando se alcance ese límite, se ajusta el presupuesto de aparición y la composición de la horda.

No se fija una cantidad máxima total de enemigos a lo largo de una partida: **la cantidad acumulada es ilimitada en diseño; la cantidad simultánea está limitada por rendimiento y legibilidad.**

## 9.4 Aparición justa

- Evitar que criaturas se materialicen encima del cazador.
- Usar accesos, bordes de cámara o zonas con aviso.
- Comprobar que los puntos de aparición sean navegables.
- Dar tiempo de reacción a las amenazas especiales.
- Mantener períodos relativos de menor densidad, sin detener por completo la cacería.
- Evitar bloquear todas las rutas de escape mediante generación instantánea.

---

# 10. Puntuación

## 10.1 Fuentes de puntos

El sistema de puntuación es el corazón competitivo:

1. Eliminación de criaturas según su valor base.
2. Multiplicador activo de la racha.
3. Bonificación de acontecimientos cuando corresponda.
4. Supervivencia: recompensa periódica moderada.
5. Recompensas específicas por hitos o jefes si están declaradas en las reglas.

La puntuación se incrementa exclusivamente mediante eventos válidos del juego. Pausar, abrir menús o reproducir animaciones de interfaz no suma puntos.

## 10.2 Fórmula de referencia

```text
Puntos de eliminación = floor(puntos_base × multiplicador_racha × multiplicador_evento)

Puntuación total = suma de puntos de eliminación
                 + bonificaciones válidas de supervivencia
                 + bonificaciones de objetivos especiales
```

Reglas concretas propuestas para evitar ambigüedad:

- Primero se confirma una eliminación única y se actualiza la racha.
- Si con esa eliminación se cruza un umbral, se aplica el nuevo multiplicador a esa misma eliminación.
- Los puntos se redondean hacia abajo al entero más cercano.
- Las bonificaciones de supervivencia no reciben multiplicador de racha: no se quiere premiar quedarse inmóvil.
- La recompensa de jefe corresponde inicialmente a su valor de enemigo; no se duplica mediante un bono adicional salvo que un evento lo declare.
- Un enemigo derrotado emite un único evento de puntuación, aunque reciba múltiples impactos en el mismo instante.
- Para una primera prueba se propone un bono de supervivencia de 100 puntos por minuto completo de juego activo. Es pequeño frente al valor de combatir.

### Ejemplo

Un convertido de 10 puntos eliminado con una racha de 50 y multiplicador ×3 concede 30 puntos. Si está activa la Luna de Sangre con ×2, concede 60.

Un desollado de 150 puntos eliminado con multiplicador ×3 concede 450 puntos en condiciones normales.

La puntuación del mapa se almacena junto con el identificador de escenario y las reglas de balance. No se propone aplicar un multiplicador adicional fijo de escenario hasta comprobar la comparabilidad de las tres dificultades.

## 10.3 Clasificación general y por mapa

- **Por mapa:** compara cacerías en las mismas condiciones de escenario.
- **General:** muestra la mayor puntuación de cualquier cacería, indicando su mapa y versión de reglas.

El mérito de superar una puntuación debe entenderse de inmediato. Si se modifica sustancialmente el balance, se puede conservar la clasificación antigua y mostrar resultados filtrados por temporada o versión de reglas, sin borrar las partidas.

---

# 11. Rachas y combos

## 11.1 Frenesí de sangre

Una racha representa varias eliminaciones consecutivas dentro de una ventana temporal. Cada eliminación válida reactiva la duración de esa ventana. Cuando se agota el tiempo sin otra eliminación, la racha se rompe y el multiplicador vuelve a ×1.

**Propuesta inicial de ventana:** 4 segundos de tiempo de juego activo. Puede aumentarse durante las pruebas si dificulta injustamente el combate con ciertos tipos de arma.

El HUD muestra la racha actual, el multiplicador y una barra que se consume. El jugador puede anticipar la pérdida de la cadena y decidir si continúa atacando o prioriza sobrevivir.

## 11.2 Categorías

| Eliminaciones consecutivas | Multiplicador | Anuncio |
|---:|---:|---|
| 0–4 | ×1 | CACERÍA INICIADA |
| 5 | ×1,2 | LA CACERÍA HA COMENZADO |
| 10 | ×1,5 | SED DE JUSTICIA |
| 25 | ×2 | VERDUGO DE LA NOCHE |
| 50 | ×3 | FRENESÍ CARMESÍ |
| 100 | ×5 | MASACRE SAGRADA |
| 200 | ×7 | AZOTE DE LOS INMORTALES |
| 500 | ×10 | LA MUERTE TE TEME |
| 1.000 | ×15 | LEYENDA DEL ÚLTIMO SOL |

El multiplicador se mantiene hasta alcanzar el siguiente umbral o perder la racha. La cantidad de eliminaciones de una racha puede seguir creciendo después de 1.000, pero el multiplicador máximo de esta propuesta permanece en ×15.

## 11.3 Reglas de respuesta

- Cada umbral se anuncia una sola vez por racha.
- Al superar varios umbrales simultáneamente, se muestra el anuncio de mayor nivel alcanzado.
- El daño recibido no rompe automáticamente el combo en la primera versión; así se preserva la separación entre supervivencia y velocidad de eliminación.
- El tiempo de racha no avanza durante una pausa legítima ni durante la selección de mejoras si la simulación se detiene.
- Al perder la racha, los puntos ya ganados se conservan.
- La racha máxima de la cacería se registra dentro de sus resultados.
- La interfaz no debe lanzar anuncios a cada eliminación. El contador normal refleja las eliminaciones de forma continua; los hitos disparan mensajes especiales.

## 11.4 Ejemplo de aparición en pantalla

```text
            ✦ FRENESÍ CARMESÍ ✦
                   75 COMBO
              ×3 PUNTUACIÓN
               ▰▰▰▰▰▰▱▱
         «La noche comienza a temerte.»
```

Los rangos bajos utilizan marfil y plata envejecida; los intermedios, cobre y carmesí; los altos, rojo brillante, violeta sobrenatural o dorado. Los efectos crecen en intensidad con la racha, pero nunca ocupan permanentemente el centro del campo de combate.

---

# 12. Narrador y mensajes de combate

El sistema de mensajes debe dar personalidad a la partida. Una voz misteriosa, vinculada a la leyenda de la Orden, parece observar y celebrar las acciones del cazador. No es necesario revelar su identidad en la primera versión.

El jugador verá mensajes frecuentes y variados, pero se conservará la claridad visual. El interés nace del dominio del combate y de la satisfacción de alcanzar metas; no de presiones artificiales para prolongar una sesión.

## 12.1 Categorías de mensajes

| Categoría | Ejemplos de disparadores | Zona recomendada |
|---|---|---|
| Racha | Cruce de umbral, pérdida de combo | Superior de la pantalla o banda central alta |
| Combate | Primer enemigo, golpe crítico, multieliminación | Cerca de la acción o banda secundaria |
| Supervivencia | Hitos temporales, salud crítica, recuperación | Cerca del HUD o banda de mensajes |
| Amenaza | Élites, jefes, acontecimientos | Centro alto, aviso muy breve |
| Progresión | Nivel, mejora, evolución de arma | Banda superior y pantalla de selección |
| Récord | Mejor marca personal o del mapa | Banda superior, con efecto sonoro distintivo |
| Final | Muerte, título y posición | Pantalla de resultados |

## 12.2 Guion de mensajes

Las frases se almacenarán como contenido configurable por identificador, categoría, prioridad y tipo de disparador. Para cada evento pueden existir variantes aleatorias para reducir la repetición.

### Inicio de una cacería

- «La noche reclama sus almas.»
- «El Último Sol aún no se ha apagado.»
- «Levanta tu acero, cazador.»
- «Los condenados aguardan tu llegada.»

### Primera eliminación y combate ordinario

- «La primera sangre ha sido derramada.»
- «Otro condenado vuelve al silencio.»
- «Que la plata haga justicia.»
- «¡Juicio de plata!»
- «¡Purificación!»
- «Por aquellos que no pudieron luchar.»

### Multieliminaciones y rachas

- «Tu acero no conoce descanso.»
- «La horda comienza a quebrarse.»
- «Verdugo de la noche.»
- «¡Frenesí carmesí!»
- «¡Masacre sagrada!»
- «Que la sangre de los condenados ilumine tu camino.»
- «La noche se arrodilla ante ti.»
- «Ya no eres la presa.»
- «Hasta los inmortales susurran tu nombre.»
- «La muerte te teme.»
- «¡Leyenda del Último Sol!»

### Pérdida de racha

- «La oscuridad recupera el aliento.»
- «El frenesí se desvanece. Tu acero permanece.»
- «Reúne tus fuerzas, cazador.»

### Salud crítica y recuperación

- «Tu corazón aún late, cazador.»
- «Mientras respires, existe esperanza.»
- «La muerte tendrá que esperar.»
- «La llama de la Orden no se apaga.»

Los avisos de salud crítica deben identificarse claramente como advertencias. No deben repetirse constantemente ni distraer durante un ataque.

### Aparición y derrota de élites

- «La sangre antigua ha despertado.»
- «Un noble reclama tu sangre.»
- «Los condenados han encontrado a su señor.»
- «Incluso los inmortales perecen.»
- «Otro señor de la noche cae ante el Último Sol.»

### Supervivencia

- 5 minutos: «La oscuridad esperaba tu caída.»
- 10 minutos: «La noche comienza a temerte.»
- 15 minutos: «Tu voluntad desafía la maldición.»
- 20 minutos: «El valle recuerda a los valientes.»
- 30 minutos: «Ya no eres la presa.»
- 60 minutos: «La Orden escribirá tu nombre entre sus leyendas.»

Los hitos temporales son reconocimientos de desempeño; no se usan para exigir sesiones largas ni expirar premios.

### Nuevo récord

- «Tu nombre será recordado.»
- «Un nuevo cazador se alza entre las leyendas.»
- «Ninguna crónica había escrito esta hazaña.»
- «Has superado las marcas del pasado.»

El anuncio debe distinguir récord personal, récord del escenario y récord general; no declarar uno que todavía no se ha verificado.

### Muerte

- «Tu llama se ha apagado, pero no tu legado.»
- «La Orden conservará tu nombre.»
- «La noche permanece. Tu historia también.»

## 12.3 Prioridad, duración y frecuencia

Propuesta de reglas del sistema de anuncios:

| Nivel | Eventos | Duración orientativa |
|---|---|---|
| Crítico | Jefe, muerte, récord general | 2–3 segundos |
| Alto | Racha importante, evento de sangre, salud crítica | 1,5–2 segundos |
| Medio | Hito de supervivencia, nivel o evolución | 1–2 segundos |
| Bajo | Frase de combate o multieliminación | 0,8–1,2 segundos |

- Una banda principal y una secundaria como máximo durante el combate.
- Los anuncios de prioridad alta pueden sustituir mensajes de menor prioridad.
- Los mensajes menores tienen un tiempo mínimo global configurable, inicialmente 6 segundos.
- Los anuncios de un mismo tipo tienen enfriamiento y no se deben acumular en una cola interminable.
- El narrador hablado solo vocaliza hitos importantes. Las frases menores pueden quedar como texto.
- Evitar repetir exactamente la última variante cuando existan alternativas.
- Los mensajes se sincronizan con la simulación; durante una pausa no vencen los tiempos de combate.

## 12.4 Accesibilidad

El jugador podrá ajustar el volumen del narrador, reducir partículas y vibración de cámara, limitar destellos, desactivar voces o minimizar mensajes secundarios. Los mensajes esenciales de peligro se conservarán en forma legible.

Los rangos no se distinguen únicamente por color; también incorporan texto, números y símbolos.

---

# 13. Acontecimientos especiales

Los acontecimientos modifican temporalmente la partida sin interrumpir su naturaleza infinita.

| Evento | Fantasía | Regla propuesta |
|---|---|---|
| Luna de sangre | La luna intensifica la maldición. | Horda más intensa; puntos de eliminación ×2 durante 60 segundos. |
| Procesión maldita | Los monjes de la región despiertan. | Mayor proporción temporal de monjes y convertidos. |
| Banquete carmesí | La nobleza decide cazar al intruso. | Aparición de élites adicionales. |
| Juicio del cazador | La Orden pone a prueba al superviviente. | Objetivo opcional de eliminaciones en un intervalo definido. |
| Hora de los muertos | Las criaturas especiales se concentran. | Composición temporal con más especiales. |
| Intervención divina | Un vestigio de luz rompe la maldición. | Mejora temporal de daño sagrado. |

Ejemplo de anuncio:

```text
           ☾ LA LUNA DE SANGRE ☽
        Los muertos reclaman la noche.
                PUNTUACIÓN ×2
                  00:59
```

El director valida que el acontecimiento sea posible dada la dificultad y el número de enemigos activos. Inicialmente solo habrá un acontecimiento especial activo a la vez; los multiplicadores de eventos no se apilan entre sí. Se emplean avisos de inicio y final, e indicadores de tiempo restantes.

La Luna de Sangre es el primer acontecimiento recomendado para el prototipo porque permite validar generación de hordas, puntuación, temporizadores, mensajes y HUD con una única integración.

---

# 14. Experiencia y mejoras

Los puntos competitivos y la experiencia son recursos distintos. Los puntos determinan la clasificación; la experiencia permite subir de nivel y elegir mejoras durante la partida.

## 14.1 Proceso

1. El jugador derrota enemigos.
2. Los enemigos otorgan experiencia, directamente o mediante cristales recogibles (opción visual propuesta).
3. Cuando se alcanza el umbral, aumenta el nivel del cazador.
4. La simulación se pausa y presenta tres opciones aleatorias válidas.
5. El jugador selecciona una mejora.
6. La partida continúa con los nuevos atributos.

Si se acumula experiencia suficiente para varios niveles, se procesa cada selección en orden. Las mejoras no se pierden por una pausa, pero sí al morir.

## 14.2 Familias de mejoras

| Familia | Ejemplos |
|---|---|
| Daño | Plata afilada, daño crítico, daño contra nobles. |
| Cadencia | Ataques más rápidos, recarga mejorada. |
| Área y alcance | Corte más amplio, látigo más largo, agua bendita extendida. |
| Proyectiles | Virote adicional, penetración, disparo mejorado. |
| Supervivencia | Salud máxima, resistencia, curación limitada. |
| Movilidad | Velocidad de movimiento y reducción de enfriamiento de esquiva. |
| Reliquias | Efectos especiales condicionados por la cacería. |
| Evoluciones | Transformaciones de armas mediante requisitos definidos. |

Los generadores excluyen opciones que ya llegaron a su nivel máximo o que no son compatibles con el equipo. Si hay menos de tres opciones válidas, se muestran solo las disponibles o una mejora genérica definida de antemano.

## 14.3 Reliquias con ventajas y maldiciones (contenido avanzado)

Las reliquias pueden plantear decisiones interesantes: mayor daño a cambio de reducir salud máxima, o ataques más rápidos a cambio de menor recuperación de resistencia. Deben expresar claramente ambos efectos.

No se implementarán antes de validar el funcionamiento de las mejoras básicas.

---

# 15. Dirección artística

## 15.1 Estética

Pixel art oscuro y detallado, con cámara top-down elevada. Los personajes deben ser pequeños en relación con el escenario, distinguibles incluso entre hordas. La experiencia visual se inspira en el género de acción de sprites, pero utiliza diseños originales.

- Arquitectura medieval gótica.
- Iglesias, castillos, cementerios, plazas, bosques y ruinas.
- Luz cálida de antorchas y velas contra piedra fría.
- Niebla y sombras ambientales sin perder legibilidad.
- Ojos rojos y vestimentas deterioradas para los convertidos.
- Capas carmesí y plata envejecida para la nobleza.
- Impactos estilizados de sangre, polvo, chispas y magia.

## 15.2 Paleta

| Color | Hexadecimal | Uso |
|---|---|---|
| Abismo | #090B12 | Fondos, oscuridad, paneles. |
| Sangre | #941A23 | Selección, peligro y energía vampírica. |
| Marfil | #C9BBA3 | Texto, metal claro y símbolos. |
| Ceniza | #343C4A | Piedra, sombras y materiales. |
| Fuego | #B87937 | Luz cálida y partículas. |

Negro carbón, gris, marrones y verdes enfermizos completan los materiales del mundo. Los efectos de combate pueden utilizar dorado, marfil, rojo y azul sagrado.

## 15.3 Especificaciones preliminares de sprites

| Recurso | Propuesta de producción |
|---|---|
| Cazador | Sprite base de 48 × 48 px, sujeto a prueba de escala. |
| Celda de animación de armas | 96 × 96 px iniciales, con margen para poses extendidas; aumentar si es necesario. |
| Direcciones | 8 para el cazador; simplificar o reutilizar direcciones de criaturas comunes cuando funcione visualmente. |
| Caminar | 6 fotogramas iniciales. |
| Ataque | 6–8 fotogramas, según arma. |
| Muerte | 8 fotogramas iniciales. |
| VFX | Hojas independientes, transparencia y duración propia. |
| Formato de ejecución | PNG RGBA, atlas y metadatos. |
| Escalado | Vecino más cercano para preservar píxeles; HUD legible a resoluciones altas. |
| Pivote | Consistente, normalmente en el contacto con el suelo. |

Resolución interna inicial de referencia: 640 × 360. Se debe verificar con una escena de prueba que los sprites de 48 px no resulten demasiado grandes; puede ajustarse la escala de mundo o el zoom. El objetivo visual es mostrar decenas de enemigos sin saturar el espacio.

## 15.4 Flujo de creación de arte

1. Aprobar la silueta y paleta de cada recurso.
2. Elaborar los sprites nativos y las vistas direccionales.
3. Preparar poses clave y fotogramas intermedios.
4. Separar efectos de combate.
5. Validar transparencia, dimensiones, pivote y continuidad.
6. Crear atlas cuadriculados y metadatos de animación.
7. Probar su legibilidad dentro del mapa, no solo en una lámina ampliada.

Las ilustraciones generadas anteriormente son referencias conceptuales. No deben tratarse como atlas definitivos ni asumir que tienen cuadrícula, escala, pivotes o animaciones listas para el motor.

---

# 16. Interfaz, HUD y menús

## 16.1 Logotipo y menú principal

El logotipo utiliza una tipografía gótica de marfil envejecido, una espada atravesando el conjunto, espinas y una luna roja. El menú se sitúa sobre un fondo de catedral abandonada, cementerio, niebla y el cazador de espaldas.

Opciones propuestas:

1. Nueva cacería.
2. Salón de los Cazadores.
3. Bestiario.
4. Arsenal.
5. Opciones.
6. Créditos.
7. Salir.

La selección de escenario y nombre aparece al elegir Nueva cacería. “Continuar” no es obligatorio: se ha eliminado del menú inicial porque la persistencia confirmada corresponde a las puntuaciones, no a partidas suspendidas. Si se implementa guardado de sesión en el futuro, habrá que definir reglas de integridad competitiva.

El fondo, logotipo, botones, textos y animaciones se implementarán como recursos separados, no como una sola imagen interactiva.

## 16.2 HUD durante la partida

```text
[Retrato | SALUD 84/100 | RESISTENCIA]    06:42      BLACK HOLLOW
                                                       ☠ 187
                                                         25480 PTS

                      FRENESÍ CARMESÍ
                         75 COMBO
                            ×3
                        ▰▰▰▰▰▱

                 [Área de combate y hordas]

[Espada][Ballesta][Reliquia][Consumible]  NIVEL 7 ▰▰▰▰▰▱▱▱  [PAUSA]
```

Componentes:

- Retrato del cazador y barras de salud/resistencia.
- Cronómetro de supervivencia.
- Nombre del escenario.
- Puntuación actual, prominentemente visible.
- Contador de enemigos derrotados.
- Racha, multiplicador y barra de tiempo restante.
- Anuncios temporales de acontecimientos y combate.
- Ranuras de armas y objetos.
- Nivel de experiencia y barra de progreso.
- Acceso al menú de pausa.

La antigua maqueta de HUD incluía un botón de extracción. Se elimina en la versión vigente. Su espacio puede utilizarse para la puntuación, pausa o información de evento.

La interfaz utiliza marcos góticos moderados en hierro, plata envejecida y carmesí. Debe conservar la mayor parte del área para el mapa y evitar que títulos de racha tapen al cazador.

## 16.3 Pausa y opciones

- Reanudar.
- Reiniciar cacería, con confirmación de pérdida del progreso de esa sesión.
- Opciones de audio, controles, resolución, contraste y efectos.
- Abandonar partida, con confirmación.
- Regresar al menú.

Los abandonos voluntarios de una sesión se registrarán con su estado y no ocuparán la clasificación principal por defecto; es una regla propuesta para distinguir puntuaciones finales de partidas interrumpidas.

## 16.4 Bestiario y arsenal

Las pantallas permiten consultar las criaturas, sus características, las armas, sus efectos y evoluciones. Pueden mostrar ilustraciones de sprites a mayor tamaño y descripciones breves escritas desde la perspectiva de la Orden.

No son pasos obligatorios antes de jugar.

---

# 17. Muerte, resultados y clasificación

## 17.1 Pantalla de derrota

Cuando el cazador pierde toda su salud, la simulación de combate se detiene de forma controlada. Se reproduce una animación breve y se calcula el resultado final.

```text
                LA NOCHE TE HA RECLAMADO

                 VERDUGO CARMESÍ
                     37.850 PTS

   Escenario: Black Hollow           Tiempo: 18:42
   Enemigos eliminados: 812           Jefes: 1
   Nivel alcanzado: 19               Racha máxima: 104
   Posición en el mapa: 3

             [NUEVA CACERÍA]  [SALÓN]
                     [MENÚ PRINCIPAL]
```

Ejemplo ilustrativo; no son datos reales de una partida.

## 17.2 Títulos por puntuación final

| Puntuación mínima | Título |
|---:|---|
| 0 | Alma perdida |
| 1.000 | Iniciado de la Orden |
| 5.000 | Cazador nocturno |
| 10.000 | Exterminador |
| 25.000 | Verdugo carmesí |
| 50.000 | Inquisidor de plata |
| 100.000 | Azote vampírico |
| 250.000 | Heraldo del amanecer |
| 500.000 | Demonio de los condenados |
| 1.000.000 | Leyenda del Último Sol |

Se selecciona el título más alto cuyo umbral haya sido alcanzado. Los títulos de resultado y los nombres de racha son conceptos distintos, aunque pueden compartir vocabulario.

## 17.3 El Salón de los Cazadores

La clasificación se presenta como un archivo antiguo de los miembros de la Orden. Cada resultado válido incluye nombre, puntos, escenario, tiempo, título y fecha.

Vistas:

- Clasificación general.
- Clasificación de Black Hollow.
- Clasificación del Bosque de los Condenados.
- Clasificación del Castillo Carmesí.
- Historial completo de cacerías.
- Búsqueda o filtro por nombre del cazador.

Se muestra inicialmente una página de resultados, no toda la base de datos a la vez. El jugador puede avanzar a otras páginas y consultar registros previos.

Orden principal: puntuación descendente. Para empates se propone mayor tiempo de supervivencia, luego mayor cantidad de eliminaciones, luego fecha de finalización más antigua y, por último, identificador único para un orden determinista.

La clasificación local debe funcionar sin conexión a Internet. Una clasificación mundial sería una ampliación con autenticación, reglas de versión y controles de integridad específicos; no debe simularse como disponible en la primera versión.

---

# 18. Diseño sonoro

## 18.1 Música y ambiente

- Música gótica oscura, cuerdas graves, percusión contenida, órgano o coros discretos.
- Black Hollow: campanas lejanas, viento, madera y piedra.
- Bosque: ramas, animales nocturnos y criaturas distantes.
- Castillo: reverberación, metal, portones y cantos rituales.
- Capas de intensidad para momentos de amenaza elevada, élites o jefes.

Toda música y sonido deberán ser originales, licenciados o contar con derechos adecuados.

## 18.2 Sonidos de combate

- Sonido de cortar el aire para espada, hacha y látigo.
- Tensión y liberación de la ballesta; impacto del virote.
- Sonido penetrante de la lanza.
- Cristal, caída y resonancia sagrada del agua bendita.
- Gruñidos, siseos y aullidos diferenciados por criatura.
- Confirmación de impacto, golpe crítico y muerte.

El volumen, prioridad y cantidad simultánea de sonidos se controlan para evitar que una horda de cien enemigos genere una mezcla ininteligible.

## 18.3 Narrador

Voz grave, teatral, con reverberación moderada. Los anuncios importantes deben sentirse como una proclamación de la leyenda del cazador, no como una narración continua de cada movimiento.

Canales de volumen independientes: música, ambiente, combate, narrador y UI.

---

# 19. Arquitectura técnica

## 19.1 Filosofía y motor

El documento es independiente del motor. Godot es la opción inicialmente propuesta para implementar escenas, cámara, colisiones y recursos 2D. PyPex, el motor 2D en Python que desarrolla Eduardo, es otra opción si se desea utilizar el proyecto como banco de pruebas real del motor.

La elección definitiva debe considerar el rendimiento con hordas, el pipeline de sprites, la gestión de mapas, la entrada y el guardado. No se presupone que PyPex tenga ya una API específica o todas las capacidades necesarias.

## 19.2 Módulos y responsabilidades

| Módulo | Responsabilidad |
|---|---|
| GameSession | Estado de la cacería, inicio, pausa, muerte y finalización. |
| SimulationClock | Tiempo activo de juego; no avanza durante pausas. |
| InputSystem | Traduce teclado y ratón a acciones. |
| PlayerController | Movimiento, orientación y esquiva. |
| Health/Stamina | Atributos, daño recibido y supervivencia. |
| CombatSystem | Impactos, daño, retroceso, críticas y confirmación de muerte. |
| WeaponSystem | Armas, recargas, ataques, proyectiles y ventanas de impacto. |
| EnemySystem | Datos y comportamiento de criaturas. |
| MapSystem | Carga de escenario, colisiones y puntos de aparición. |
| HordeDirector | Presupuesto y composición de hordas infinitas. |
| DifficultyManager | Escalado según tiempo y mapa. |
| ExperienceSystem | Experiencia, niveles y opciones de mejora. |
| UpgradeSystem | Selección, aplicación y restricciones de mejoras. |
| ComboSystem | Ventana, número de eliminaciones, rango y multiplicador. |
| ScoreSystem | Cálculo y acumulación determinista de puntos. |
| EventDirector | Acontecimientos especiales y sus modificadores. |
| AnnouncementSystem | Frases, variantes, prioridades y enfriamientos. |
| AudioSystem | Música, ambiente, sonidos y narrador. |
| EffectsSystem | Partículas, sprites de ataque, impactos y cámara. |
| HUD / MenuSystem | Representación del estado y navegación. |
| LeaderboardRepository | Almacena y consulta resultados persistentes. |
| SettingsRepository | Guarda ajustes de accesibilidad, audio y controles. |

## 19.3 Dependencias y eventos

Los módulos de dominio no deben conocer la interfaz. El HUD lee un estado o recibe eventos; nunca calcula los puntos. El narrador presenta mensajes; no decide si una eliminación debe generar recompensa.

```mermaid
flowchart TD
    Input[Entrada] --> Player[Cazador]
    Player --> Combat[Combate y armas]
    Horde[Director de hordas] --> Enemies[Enemigos]
    Map[Mapa] --> Horde
    Difficulty[Dificultad y reloj] --> Horde
    Enemies --> Combat
    Combat --> Kill[Evento EnemyDefeated]
    Kill --> Combo[Rachas]
    Combo --> Score[Puntuación]
    Kill --> XP[Experiencia]
    Events[Acontecimientos] --> Score
    XP --> Upgrade[Mejoras]
    Upgrade --> Player
    Combo --> Ann[Anuncios]
    Score --> HUD[HUD]
    Ann --> HUD
    Ann --> Audio[Audio]
    Session[Fin de sesión] --> Repository[Repositorio de resultados]
    Score --> Session
    Repository --> Board[Salón de los cazadores]
```

Eventos de dominio recomendados:

| Evento | Datos relevantes |
|---|---|
| SessionStarted | ID de sesión, mapa, nombre, versión de reglas y semilla opcional. |
| EnemySpawned | ID único de instancia, tipo, posición. |
| EnemyDefeated | ID único, tipo, puntos base, experiencia, tiempo activo. |
| PlayerDamaged | Daño recibido, vida restante, fuente. |
| ComboChanged | Racha, multiplicador, tiempo restante, nuevo rango. |
| ComboBroken | Racha anterior y mejor racha de la sesión. |
| ScoreChanged | Puntos añadidos, motivo y total. |
| LevelUp | Nivel alcanzado y opciones válidas. |
| UpgradeSelected | ID de mejora y nuevo nivel de mejora. |
| SpecialEventStarted/Ended | Evento y modificadores. |
| RecordExceeded | Tipo de récord y marca anterior. |
| SessionEnded | Resultado final completo. |

La secuencia de eliminación debe ser determinista: confirmar muerte única → actualizar combo → calcular puntos → actualizar experiencia → emitir avisos y refrescar HUD. Evita depender del orden accidental de suscriptores.

## 19.4 Arquitectura sugerida de carpetas

Esta estructura es un diseño lógico, no la afirmación de que ya exista un proyecto o de que un motor tenga esos archivos.

```text
the_blood_hunt/
├── docs/
│   ├── GDD.md
│   ├── ART_BIBLE.md
│   ├── ARCHITECTURE.md
│   └── ROADMAP.md
├── assets/
│   ├── sprites/
│   │   ├── player/
│   │   ├── enemies/
│   │   ├── weapons/
│   │   ├── environments/
│   │   └── effects/
│   ├── ui/
│   │   ├── logo/
│   │   ├── hud/
│   │   └── menus/
│   ├── audio/
│   │   ├── music/
│   │   ├── ambience/
│   │   ├── sfx/
│   │   └── narrator/
│   └── fonts/
├── game/
│   ├── core/
│   ├── player/
│   ├── combat/
│   ├── weapons/
│   ├── enemies/
│   ├── maps/
│   ├── hordes/
│   ├── progression/
│   ├── scoring/
│   ├── events/
│   ├── announcements/
│   ├── persistence/
│   └── ui/
├── data/
│   ├── enemies/
│   ├── weapons/
│   ├── upgrades/
│   ├── scenarios/
│   ├── balance/
│   └── messages/
├── art_source/
└── tests/
```

En Godot, las escenas, scripts y Resources adaptarán estas responsabilidades a la estructura convencional del motor. En PyPex, los módulos Python y los recursos se adaptarán a su arquitectura real. El arte fuente se conserva fuera de los recursos estrictamente necesarios en ejecución.

## 19.5 Rendimiento

El número total de enemigos de todas las oleadas no debe consumir memoria de manera creciente. Se recomienda:

- Límite de enemigos simultáneamente activos configurable.
- Reutilización de instancias o estructuras de datos cuando las mediciones indiquen que es beneficiosa.
- Reutilización de proyectiles y efectos de alta frecuencia.
- Separación espacial mediante cuadrícula u otra estructura adecuada, para evitar comparar todos los pares de enemigos.
- Persecución y navegación escalonadas: no todos los enemigos recalculan caminos cada fotograma.
- Índices espaciales y consultas acotadas para ataques de área.
- Límites de partículas, mensajes, objetos recogibles y sonidos simultáneos.
- Simulación de tiempo estable y medición independiente del rendimiento de dibujo.
- Pruebas prolongadas, incluidas sesiones superiores a una hora.

El prototipo debe comenzar con 30–50 enemigos. Posteriormente se evalúan pruebas de 100, 200 o más, sin prometer un número o FPS antes de medir el motor y el hardware objetivo.

---

# 20. Persistencia de puntuaciones

## 20.1 Objetivo

Guardar todas las cacerías sin imponer un límite fijo de registros. En términos técnicos, “infinito” significa crecimiento del historial mientras exista almacenamiento disponible; ningún sistema puede ofrecer capacidad física infinita.

Se recomienda SQLite para una aplicación local con consultas clasificadas, filtros, índices y transacciones. Si el motor elegido requiere integración adicional, el repositorio abstrae la implementación para que la lógica del juego no dependa de ella.

## 20.2 Modelo de registro

| Campo | Descripción |
|---|---|
| run_id | Identificador único de la cacería. |
| player_name | Nombre del cazador. |
| scenario_id | Identificador estable de uno de los tres mapas. |
| score | Puntuación entera obtenida. |
| survival_ms | Milisegundos de juego activo. |
| kills | Enemigos eliminados. |
| bosses_defeated | Jefes derrotados. |
| level_reached | Nivel de experiencia alcanzado. |
| max_combo | Mayor racha registrada. |
| title_id | Título final. |
| finished_at | Momento de finalización en formato consistente. |
| rules_version | Versión del balance aplicado. |
| status | completed, abandoned u otro estado explícito. |
| seed | Semilla opcional para pruebas y reproducción. |

## 20.3 Esquema orientativo

```sql
CREATE TABLE IF NOT EXISTS hunting_runs (
    run_id TEXT PRIMARY KEY,
    player_name TEXT NOT NULL,
    scenario_id TEXT NOT NULL,
    score INTEGER NOT NULL CHECK (score >= 0),
    survival_ms INTEGER NOT NULL CHECK (survival_ms >= 0),
    kills INTEGER NOT NULL CHECK (kills >= 0),
    bosses_defeated INTEGER NOT NULL CHECK (bosses_defeated >= 0),
    level_reached INTEGER NOT NULL CHECK (level_reached >= 1),
    max_combo INTEGER NOT NULL CHECK (max_combo >= 0),
    title_id TEXT NOT NULL,
    finished_at TEXT NOT NULL,
    rules_version TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('completed', 'abandoned')),
    seed TEXT
);

CREATE INDEX IF NOT EXISTS idx_runs_ranking
ON hunting_runs (
    rules_version, status, score DESC, survival_ms DESC,
    kills DESC, finished_at ASC, run_id ASC
);

CREATE INDEX IF NOT EXISTS idx_runs_map_ranking
ON hunting_runs (
    rules_version, status, scenario_id, score DESC, survival_ms DESC,
    kills DESC, finished_at ASC, run_id ASC
);
```

El repositorio debe utilizar consultas parametrizadas, paginación y transacciones. Al alcanzar rangos numéricos extremos, la representación de los puntos debe tratarse de forma explícita para evitar desbordamientos o resultados incorrectos.

## 20.4 Reglas de guardado

- Generar el identificador de la sesión al comenzar.
- Cerrar el resultado una sola vez al morir.
- Guardar una transacción antes de notificar que la marca ha quedado registrada.
- Reintentar de manera idempotente si un error transitorio impide persistir el mismo resultado; no duplicar partidas.
- Si falla el guardado, mostrar un aviso y conservar el resultado pendiente mientras sea posible.
- Nunca eliminar automáticamente registros antiguos por alcanzar una cantidad arbitraria.
- No ofrecer clasificación en línea hasta definir su modelo de seguridad y validación de resultados.
- El historial local no es una prueba de integridad frente a manipulación externa; una clasificación pública necesitaría controles adicionales.

---

# 21. Plan de producción

## Fase 1 — Base jugable

- Configurar el proyecto, ventana, entrada y cámara.
- Implementar movimiento en ocho direcciones.
- Construir una zona de prueba de Black Hollow.
- Integrar un sprite provisional del cazador.
- Verificar colisiones y escala.

**Entrega:** caminar libremente por un mapa.

## Fase 2 — Combate mínimo

- Implementar salud, ataques y muerte.
- Crear espada de plata y ballesta.
- Integrar hitboxes, proyectiles, daño y efectos básicos.
- Crear un convertido con persecución y ataque.

**Entrega:** combate funcional con enemigos que pueden derrotar al cazador.

## Fase 3 — Hordas infinitas

- Implementar el reloj, director de hordas y dificultad.
- Añadir acechador y desollado.
- Validar generación continuada durante y después de las primeras oleadas.
- Medir rendimiento y comportamiento de grupos.

**Entrega:** una cacería sin límite temporal que solo termina por muerte o abandono.

## Fase 4 — Puntuación, rachas y narración

- Implementar los puntos base, la ventana de racha, multiplicadores y récord máximo.
- Integrar el HUD de puntuación.
- Crear anuncios, prioridades, enfriamientos y variantes.
- Añadir la Luna de Sangre y sus modificadores.
- Probar ejemplos de cálculo y sincronización.

**Entrega:** ciclo arcade con identidad propia, combos y puntuación verificable.

## Fase 5 — Persistencia y menú

- Construir menú principal, selección de nombre y escenario.
- Crear pantalla de resultados y Salón de los Cazadores.
- Guardar resultados en almacenamiento persistente.
- Consultar clasificación general y por escenario sin límite fijo de historial.
- Añadir opciones esenciales de audio, accesibilidad y controles.

**Entrega:** primera vertical slice completa con registros persistentes.

## Fase 6 — Experiencia y arsenal

- Añadir experiencia, selección de mejoras y reinicio de progresión.
- Completar las seis armas iniciales.
- Integrar VFX y balance.
- Incorporar élites, jefes recurrentes y nuevos acontecimientos.

**Entrega:** partidas variadas con estilos de combate diferenciados.

## Fase 7 — Los tres niveles

- Completar Black Hollow.
- Construir Bosque de los Condenados.
- Construir Castillo Carmesí.
- Incorporar el bestiario completo de 12 criaturas.
- Validar dificultad, rutas y composición de hordas de cada mapa.

**Entrega:** versión con los tres escenarios y clasificaciones independientes.

## Fase 8 — Arte, audio y pulido

- Crear los spritesheets finales a partir de las referencias aprobadas.
- Reemplazar arte provisional.
- Añadir música, efectos y narrador.
- Ajustar contraste, legibilidad, rendimiento y balance.
- Realizar pruebas de sesiones largas, datos persistentes y regresiones.

**Entrega:** primera versión publicable según pruebas de calidad.

### Prioridad estratégica

La primera demostración no necesita los doce enemigos, las seis armas y los tres escenarios al mismo tiempo. Debe validar primero una cosa: que comenzar una cacería, sobrevivir, encadenar combos, morir y registrar un resultado sea satisfactorio de principio a fin.

---

# 22. Pruebas y criterios de aceptación

## 22.1 Jugabilidad

- El cazador se mueve en ocho direcciones sin ventaja de velocidad diagonal.
- La cámara sigue al cazador, sin obligarlo a desplazarse en una dirección.
- Los ataques, impactos y esquivas presentan respuesta clara.
- Las criaturas persiguen y atacan sin aparecer encima del jugador.
- Las hordas continúan tras eliminar un jefe.
- Se pueden recorrer los tres mapas sin bloqueos inevitables por diseño.
- Una partida que permanece activa no termina automáticamente al alcanzar una duración o puntuación.

## 22.2 Puntuación y rachas

- Un enemigo de 10 puntos sin racha ni evento suma 10.
- La eliminación que alcanza una racha de 50 utiliza ×3 y suma 30 para un convertido.
- Con Luna de Sangre activa, el mismo convertido suma 60.
- Las eliminaciones únicas no se duplican por múltiples contactos.
- La expiración de la ventana reinicia el multiplicador, pero no resta puntos.
- Un anuncio de rango se activa una sola vez por umbral y racha.
- El reloj de supervivencia y racha no avanza durante pausa.
- Los mensajes no ocultan ataques peligrosos ni al personaje de manera constante.

## 22.3 Persistencia

- Los resultados sobreviven al cierre y reinicio del juego.
- Dos partidas distintas con el mismo nombre conservan ambos registros.
- No se impone un máximo de partidas por jugador.
- La clasificación ordena por puntos y aplica desempates establecidos.
- Cada mapa posee una clasificación independiente y aparece en la clasificación general.
- El historial puede consultarse por páginas.
- Los errores de guardado no generan una falsa confirmación ni duplicados.

## 22.4 Arte y rendimiento

- Los sprites son distinguibles a tamaño real, no solo al ampliarlos.
- Las animaciones tienen pivotes consistentes y transparencias verificadas.
- Los efectos visuales no confunden alcance real con decoración.
- Los HUD y menús conservan su legibilidad en resoluciones probadas.
- Se mide FPS, tiempo por fotograma, número de enemigos, entidades y memoria.
- Una sesión prolongada no aumenta indefinidamente la memoria por entidades ya eliminadas.
- Al ajustar los límites técnicos, la jugabilidad continúa sin imponer un final a las hordas.

---

# 23. Referencias visuales y registro de decisiones

## 23.1 Material gráfico conceptual creado

Referencias de arte originales producidas durante el diseño del videojuego y guardadas en la colección del proyecto:

- [Cacería nocturna contra la horda vampírica.png](https://chatgpt.com/library?file_id=libfile_bff08f05b92c8191bec404f939bb1b3d&account_id=eb663646-86e9-4bc0-8a0f-3bf1e19c63f3): referencia de gameplay, escala de cámara top-down, hordas, arquitectura y HUD gótico. Su componente de extracción pertenece al concepto anterior y debe retirarse.
- [Cacería gótica bajo la luna roja.png](https://chatgpt.com/library?file_id=libfile_b038dd7bb91081919588e209fda1b9ba&account_id=eb663646-86e9-4bc0-8a0f-3bf1e19c63f3): diseño de menú principal, logotipo, cazador y ambientación.
- [Cazador gótico: hoja de sprites cenital.png](https://chatgpt.com/library?file_id=libfile_4079f4403cf08191b9676c86216422c0&account_id=eb663646-86e9-4bc0-8a0f-3bf1e19c63f3): referencia preferida de perspectiva del cazador, seis armas y efectos individuales.
- [Cazador gótico: hoja de sprites.png](https://chatgpt.com/library?file_id=libfile_c2bdb2c1c0308191a036b2163b59e20c&account_id=eb663646-86e9-4bc0-8a0f-3bf1e19c63f3): referencia complementaria de poses y efectos de combate.
- [Horda vampírica medieval en pixel art.png](https://chatgpt.com/library?file_id=libfile_9ea6761d4600819190408961682e4577&account_id=eb663646-86e9-4bc0-8a0f-3bf1e19c63f3): los doce enemigos del bestiario, agrupados por jerarquía.

Estas láminas establecen la identidad artística; no contienen necesariamente todos los fotogramas, dimensiones nativas ni metadatos requeridos para integrarse en un motor.

## 23.2 Decisiones consolidadas

| Estado | Decisión |
|---|---|
| Confirmada por el usuario | Temática de cazadores humanos contra convertidos y vampiros. |
| Confirmada por el usuario | Combate directo, hordas numerosas y acción intensa. |
| Confirmada por el usuario | Perspectiva top-down, cámara libre y horror medieval europeo. |
| Confirmada por el usuario | Hordas infinitas, mapas libres y objetivo por puntuación. |
| Confirmada por el usuario | Tres niveles y capacidad de guardar puntuaciones sin límite fijo. |
| Confirmada por el usuario | Rachas, combos y frecuentes mensajes vampíricos de reconocimiento. |
| Propuesta de diseño previa | Nombre THE BLOOD HUNT, nombres de la Orden, mapas y bestiario; seis armas medievales. |
| Propuesta consolidada | Tres escenarios seleccionables, con tabla propia y clasificación general. |
| Propuesta de balance | Valores de enemigos, categorías de racha, títulos, ventana, tiempos y eventos. |
| Propuesta técnica | Diseño modular, persistencia local en SQLite y ausencia de ventajas permanentes en clasificación. |
| Pendiente | Selección definitiva de motor: Godot o PyPex. |
| Pendiente | Pruebas de jugabilidad, escala real de sprites, criterios de balance y hardware de referencia. |
| Pendiente | Diseño de spritesheets finales, licencias de audio y efectos, y recursos para publicación. |

## 23.3 Regla de oro del proyecto

La identidad del juego no depende de tener más contenido que otros títulos del género, sino de que el cazador se sienta formidable cuando domina una horda y vulnerable cuando pierde el control del combate.

Una buena cacería debe provocar tres sensaciones: la tensión de seguir vivo, la satisfacción de mantener una racha y el orgullo de superar una marca.

> «Cuando tu sangre deje de latir, tu nombre permanecerá en el Salón de los Cazadores.»

**Fin del documento maestro — THE BLOOD HUNT, versión 1.0.**
