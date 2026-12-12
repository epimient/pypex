# PyPex

**Build worlds with Python.** PyPex es un motor 2D en planificación, pensado para crear juegos completos en Python sobre Pygame. Su desarrollo comienza por un núcleo que funciona sin editor visual.

## Estado

El repositorio contiene el **prototipo 0.0** del motor: paquete instalable con ciclo de ejecución, escenas, entidades, entrada por acciones, dibujo de formas, sprites, fuentes, texto y acceso avanzado explícito a Pygame, más un ejemplo integrado. El juego de referencia 0.1, audio y el editor todavía no existen. La evidencia de plataformas está en [compatibilidad](docs/compatibilidad.md); Windows sigue pendiente.

## Empieza aquí

1. [Documento maestro](PLAN_MAESTRO_PYPEX.md): visión, decisiones y hoja de ruta.
2. [Arquitectura](docs/arquitectura.md): límites y dependencias de los sistemas.
3. [Contrato de la API 0.1](docs/contratos-api-0.1.md): comportamiento que ofrece el núcleo.
4. [Plan de trabajo 0.0 y 0.1](docs/plan-0.0-0.1.md): tareas, dependencias y criterios de aceptación.
5. [Decisiones de arquitectura](docs/decisiones/README.md): acuerdos y asuntos pendientes.
6. [Compatibilidad verificada](docs/compatibilidad.md): sistemas, versiones y pruebas reales.
7. [Bitácora de trabajo](docs/bitacora.md): qué hizo cada agente, con evidencia y pendientes.
8. [Licencia](docs/licencia.md): alcance de GPL-3.0-only y del permiso para juegos, en revisión.
9. [Guía de contribución](CONTRIBUTING.md) y [guía para agentes](AGENTS.md).

El [borrador inicial](pypex.md) conserva la idea original. Ante una diferencia, rige la decisión aceptada más reciente en `docs/decisiones/` y luego el documento maestro. Los contratos provisionales se validarán con el prototipo 0.0 antes de considerarse estables.

## Principios

Python First · Code First · AI Friendly · Education Friendly · Open Source.

La licencia objetivo del motor es **GPL-3.0-only** con un permiso adicional para que los autores elijan la licencia de sus juegos. Los textos están en [`LICENSE`](LICENSE) y [`LICENSE.exception`](LICENSE.exception), con el alcance detallado en [`docs/licencia.md`](docs/licencia.md). **Todavía no están revisados ni declarados vigentes**: no se publica el paquete ni se afirma que los juegos pueden usar cualquier licencia hasta cerrar P00-07.
