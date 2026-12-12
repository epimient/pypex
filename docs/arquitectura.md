# Arquitectura inicial de PyPex

**Estado:** propuesta operativa para 0.0. Los contratos se validarán con un prototipo y el juego de referencia.

## Capas y responsabilidades

| Capa | Responsable | No debe asumir |
| --- | --- | --- |
| Juego | Reglas, puntuación, enemigos, pantallas y recursos propios. | Control del bucle de Pygame. |
| API pública de PyPex | Ciclo de vida, escenas, entidades, entrada por acciones, gráficos y recursos. | Reglas particulares del juego. |
| Adaptador Pygame | Ventana, eventos, superficies, reloj y cierre multimedia. | Reglas de escenas o del juego. |
| Studio futuro | Edición visual y lectura de proyectos. | Ser necesario para ejecutar un juego. |

```mermaid
flowchart LR
  Juego[Juego Python] --> API[API pública]
  Studio[Studio futuro] --> API
  API --> Core[Game y ciclo]
  API --> Scene[Scene y Entity]
  API --> Input[Input por acciones]
  API --> Graphics[Sprite y recursos]
  Core --> Adapter[Adaptador Pygame]
  Input --> PG
  Graphics --> PG
  Adapter --> PG[Pygame]
```

La flecha indica una dependencia permitida. Las reglas del juego no entran en `pypex`. El adaptador no importa `Scene` ni `Entity`. `Scene` y `Entity` no abren ventanas ni consultan la cola de eventos directamente. El paquete público puede reunir clases de varios módulos; los módulos internos no deben importarse entre sí a través de ese paquete para evitar ciclos. En el prototipo 0.0, `Input` usa constantes y eventos de Pygame, y `Graphics` usa superficies y primitivas de dibujo de Pygame. El adaptador `_pygame.Media` controla la inicialización y el cierre generales, la lectura de la cola de eventos, el reloj, la ventana y la presentación del fotograma. `Graphics.new_font()` puede inicializar el módulo de fuentes al usarse fuera de `Game` (D-017).

## Flujo de un fotograma

1. `Game` procesa los eventos de Pygame y actualiza el estado de `Input`.
2. Se calcula `dt` en segundos.
3. Se llama a `update(dt)` de la escena activa y de sus entidades en el orden definido por el contrato.
4. Se aplican cambios pendientes de entidades y de escena en un punto fijo del fotograma.
5. Se limpia el lienzo, se llama a `draw` de la escena activa y de sus entidades y se presenta el fotograma.
6. Al salir o fallar, se detiene y desvincula la escena activa y se liberan los recursos multimedia. Si `stop()` falla tras otro error, ese fallo queda encadenado como causa del error original.

El orden concreto y el tratamiento de una transición solicitada durante `update` se detallan en `contratos-api-0.1.md` y están cubiertos por pruebas del prototipo 0.0. La última solicitud de escena prevalece; solicitar de nuevo la escena activa cancela una transición pendiente. Se evita modificar una colección de entidades mientras se itera sobre ella.

## Escenas y entidades

Hay una escena activa. `Game` es dueño de la transición y `Scene` es dueña de sus entidades. Cada entidad pertenece como máximo a una escena. No hay árbol de nodos ni pila de escenas en 0.1. Un menú, una partida y una pantalla final son escenas independientes. El estado compartido entre escenas debe pasarse de forma explícita desde el juego, sin variables globales del motor.

## Acceso avanzado a Pygame

El prototipo ofrece `game.surface` (solo durante `run`) y `game.pygame` (módulo real) como acceso explícito para casos que la API de PyPex aún no cubre (D-018). Quien use esa vía no debe consumir la cola de eventos, llamar al `flip` o `update` de pantalla, reemplazar la ventana ni terminar Pygame por su cuenta mientras corre `Game`. Estas operaciones son propiedad del motor. El adaptador debe permanecer suficientemente pequeño para permitir pruebas de lógica sin ventana real.

## Dependencias y alcance

El prototipo usa `pygame-ce>=2.5.8,<2.6` (D-010); la evidencia de plataformas está en `compatibilidad.md`. Física avanzada, mapas de mosaicos, señales, componentes genéricos, serialización, CLI, editor y exportación quedan fuera del núcleo 0.1. La colisión rectangular sencilla y el texto de puntuación sí entran en 0.1 porque el juego de referencia los necesita. Toda nueva dependencia debe justificar qué capacidad aporta y en qué versión se necesita.

## Decisiones pendientes de prototipo

- Comprobación de la distribución y el rango declarado de Python en Windows y otras versiones de Python.
- Representación final de tamaño y colisión; la posición usa `Vec2` (D-012).
- Política de recursos ante cambios de escena y fallo de carga.
- Política de compatibilidad de la vía avanzada `game.surface` y `game.pygame` antes de 0.1.
- Reevaluación de los 60 FPS objetivo y el límite de `dt` de 0.1 s al construir el juego de 0.1 (D-013).

Cada resolución se registra en `decisiones/README.md` y, si cambia un contrato, en `contratos-api-0.1.md`.
