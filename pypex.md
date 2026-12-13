> **Nota (12 de diciembre de 2026):** este es el borrador inicial y se conserva como historia. La API de clases que describe (`Game`, `Scene`, `Entity`, `Input`) fue sustituida por funciones al estilo de LÖVE en la decisión D-022; la referencia vigente es [`docs/contratos-api-0.1.md`](docs/contratos-api-0.1.md).

# PyPex — Motor de videojuegos 2D

> **Construye mundos con Python.**

Un motor de videojuegos orientado a la creación de experiencias 2D, con una arquitectura modular, extensible y accesible. PyPex se construye sobre **Pygame** y utiliza **Python** como lenguaje principal, tanto para el desarrollo del motor como para la programación de los videojuegos.

No será simplemente una colección de funciones de Pygame, sino una **capa de abstracción** que permita desarrollar videojuegos sin tener que implementar repetidamente los sistemas fundamentales. La filosofía es ofrecer la simplicidad de Python con una organización similar a la de Godot.

---

## 1. Componentes previstos

- Motor de representación gráfica 2D.
- Sistema de escenas y entidades.
- Gestión de sprites y animaciones.
- Motor de físicas y colisiones.
- Gestión de mapas mediante mosaicos.
- Sistema de audio.
- Gestión de eventos y entradas.
- Editor visual de videojuegos.
- Sistema de guiones.
- Exportación de videojuegos.
- Sistema de extensiones y complementos.

---

## 2. Identidad del proyecto

| Atributo | Valor |
| --- | --- |
| **Nombre** | PyPex |
| **Categoría** | Motor de videojuegos 2D |
| **Lenguaje** | Python |
| **Base tecnológica** | Pygame / Pygame-CE |
| **Enfoque** | Modular, extensible y orientado a objetos |
| **Eslogan** | *Construye mundos con Python* |

### Decisiones de alcance

Antes de definir la arquitectura se plantearon dos caminos:

1. Un motor completo desde cero, similar conceptualmente a Godot, con su propio editor visual.
2. Un **marco de programación de videojuegos 2D** sobre el cual desarrollar posteriormente el editor.

**Decisión:** construir primero el **núcleo del motor** y posteriormente el editor visual. No necesitamos invocar al monstruo de Unreal Engine desde el primer cambio registrado.

Como consecuencia, **Motor PyPex** y **Pypex Studio** se desarrollan como dos componentes independientes: así tendremos un motor funcional que no dependa de su editor, en lugar de construir una interfaz espectacular cuyo único logro sea abrir una ventana.

---

## 3. Arquitectura conceptual

```mermaid
graph TD
    subgraph Juego["Videojuego"]
        G1["Escenas, personajes y lógica del juego"]
    end

    subgraph Studio["PyPex Editor"]
        E1["Editor visual de videojuegos · Fase futura"]
    end

    subgraph Engine["Motor PyPex"]
        direction LR
        M1["Escenas"]
        M2["Entidades"]
        M3["Renderizado"]
        M4["Físicas"]
        M5["Animaciones"]
        M6["Audio"]
        M7["Tilemaps"]
        M8["Eventos"]
        M9["Guiones"]
    end

    subgraph Pygame["Pygame / Pygame-CE"]
        P1["Ventanas, superficies, entradas, audio y gráficos"]
    end

    subgraph SDL["SDL"]
        S1["Abstracción multimedia del sistema operativo"]
    end

    subgraph OS["Sistemas operativos"]
        O1["Linux"]
        O2["Windows"]
        O3["macOS"]
    end

    Juego --> Engine
    Studio --> Engine
    Engine --> Pygame
    Pygame --> SDL
    SDL --> OS

    G1 -.-> P1
    E1 -.-> P1
    M1 -.-> M2
    M2 -.-> M3
    M3 -.-> M4
    M4 -.-> M5
    M5 -.-> M6
    M6 -.-> M7
    M7 -.-> M8
    M8 -.-> M9
```

Pygame se encarga de las operaciones multimedia de bajo nivel, mientras que PyPex proporciona la arquitectura y los sistemas reutilizables para construir videojuegos completos.

```mermaid
flowchart TB
    A["Tu videojuego"] --> B["Motor PyPex / Studio"]
    B --> C["Pygame-CE"]
    C --> D["SDL"]
    D --> E["Hardware y sistema operativo"]
```

---

## 4. Base tecnológica recomendada

En lugar de utilizar Pygame tradicional se propone **Pygame Community Edition (pygame-ce)**, que ofrece mejoras de rendimiento, funcionalidades adicionales y un desarrollo más activo, manteniendo gran parte de la compatibilidad con Pygame tradicional.

| Tecnología | Propósito |
| --- | --- |
| **Python** | Lenguaje principal del motor |
| **Pygame-CE** | Renderizado y operaciones multimedia |
| **PyMunk** | Físicas 2D avanzadas, opcionales |
| **PySide6** | Futuro editor visual |
| **JSON** | Serialización de escenas y proyectos |
| **Tiled** | Compatibilidad con mapas 2D |
| **Pytest** | Pruebas automatizadas |
| **PyInstaller** | Empaquetado de videojuegos de escritorio |
| **GitHub** | Repositorio y distribución |

```mermaid
graph LR
    subgraph Core["Núcleo"]
        PY["Python"]
        PG["Pygame-CE"]
    end

    subgraph Sistemas["Sistemas del motor"]
        PM["PyMunk — físicas opcionales"]
        JS["JSON — serialización"]
        TL["Tiled — mapas"]
    end

    subgraph Tooling["Herramientas"]
        PS["PySide6 — editor"]
        PT["Pytest — pruebas"]
        PI["PyInstaller — empaquetado"]
    end

    PY --> PG
    PG --> PM
    PG --> TL
    JS --> TL
    PY --> PS
    PY --> PT
    PY --> PI
```

---

## 5. ¿Cómo debería funcionar PyPex?

El objetivo es que desarrollar un videojuego resulte tan sencillo como escribir algo parecido a esto:

```python
from pypex import Game, Scene, Entity, Sprite, Input


class Player(Entity):
    def start(self):
        self.sprite = Sprite("assets/player.png")
        self.speed = 200

    def update(self, dt):
        if Input.is_pressed("right"):
            self.position.x += self.speed * dt
        if Input.is_pressed("left"):
            self.position.x -= self.speed * dt


class MainScene(Scene):
    def start(self):
        self.add(Player(x=100, y=100))


game = Game(
    title="Mi primer juego",
    width=1280,
    height=720,
)

game.load_scene(MainScene())
game.run()
```

Esta es la **API propuesta**, todavía no implementada. El desarrollador no tendría que preocuparse por inicializar Pygame, gestionar el bucle principal, calcular el delta time o actualizar manualmente la pantalla: PyPex se encargaría de todo eso.

### 5.1 Ciclo de ejecución

```mermaid
sequenceDiagram
    autonumber
    participant Dev as Desarrollador
    participant Game as Game
    participant Scene as Scene
    participant Entity as Entity
    participant Pygame as Pygame-CE

    Dev->>Game: Game(title, width, height)
    Dev->>Game: load_scene(MainScene())
    Dev->>Game: run()
    Game->>Pygame: inicializar ventana y subsistemas
    Game->>Scene: start()
    Scene->>Entity: start() de cada entidad

    loop Game loop
        Game->>Pygame: leer eventos de entrada
        Game->>Scene: update(dt)
        Scene->>Entity: update(dt)
        Game->>Scene: draw()
        Game->>Pygame: presentar fotograma
    end

    Game->>Scene: stop()
    Game->>Pygame: liberar recursos
```

### 5.2 Modelo de escenas y entidades

```mermaid
classDiagram
    class Game {
        +title
        +width
        +height
        +load_scene(scene)
        +run()
    }

    class Scene {
        +list entities
        +start()
        +update(dt)
        +draw()
        +add(entity)
        +remove(entity)
    }

    class Entity {
        +position
        +sprite
        +start()
        +update(dt)
        +draw()
    }

    class Sprite {
        +image
        +rect
        +draw()
    }

    class Input {
        +is_pressed(action)
    }

    Game "1" o-- "1..*" Scene
    Scene "1" *-- "0..*" Entity
    Entity "1" o-- "0..1" Sprite
    Entity ..> Input : consulta
```

---

## 6. Módulos del motor

| Módulo | Responsabilidad |
| --- | --- |
| `pypex.core` | Núcleo y ciclo de ejecución |
| `pypex.graphics` | Renderizado, sprites y partículas |
| `pypex.scene` | Escenas y transiciones |
| `pypex.entity` | Entidades y componentes |
| `pypex.physics` | Físicas y colisiones |
| `pypex.animation` | Animaciones y spritesheets |
| `pypex.input` | Teclado, ratón y mandos |
| `pypex.audio` | Música y efectos sonoros |
| `pypex.tilemap` | Mapas y niveles |
| `pypex.camera` | Cámaras y seguimiento |
| `pypex.ui` | Interfaces, botones y HUD |
| `pypex.assets` | Administración de recursos |
| `pypex.ai` | Máquinas de estados y navegación |
| `pypex.debug` | Depuración y rendimiento |
| `pypex.editor` | Editor visual |
| `pypex.cli` | Herramientas desde terminal |

```mermaid
graph TD
    CORE["pypex.core<br/>Núcleo y ciclo de ejecución"]

    CORE --> SCENE["pypex.scene<br/>Escenas y transiciones"]
    CORE --> ENTITY["pypex.entity<br/>Entidades y componentes"]
    CORE --> INPUT["pypex.input<br/>Teclado, ratón y mandos"]
    CORE --> ASSETS["pypex.assets<br/>Administración de recursos"]
    CORE --> DEBUG["pypex.debug<br/>Depuración y rendimiento"]

    SCENE --> GRAPHICS["pypex.graphics<br/>Sprites y partículas"]
    ENTITY --> PHYSICS["pypex.physics<br/>Físicas y colisiones"]
    ENTITY --> ANIMATION["pypex.animation<br/>Animaciones y spritesheets"]
    ENTITY --> AI["pypex.ai<br/>Estados y navegación"]
    GRAPHICS --> CAMERA["pypex.camera<br/>Cámaras y seguimiento"]
    GRAPHICS --> UI["pypex.ui<br/>Interfaces y HUD"]
    GRAPHICS --> TILEMAP["pypex.tilemap<br/>Mapas y niveles"]

    AUDIO["pypex.audio<br/>Música y efectos"]
    CORE --> AUDIO

    EDITOR["pypex.editor<br/>Editor visual"]
    CLI["pypex.cli<br/>Herramientas de terminal"]

    EDITOR -.-> SCENE
    EDITOR -.-> ASSETS
    EDITOR -.-> UI
    CLI -.-> CORE
    CLI -.-> ASSETS
```

> Las flechas indican dependencia conceptual: los módulos superiores pueden usar los inferiores sin acoplarse a ellos.

---

## 7. Hoja de ruta

| Versión | Nombre | Contenido |
| --- | --- | --- |
| **0.1** | Núcleo | Ventanas, bucle de juego, entidades, escenas, entradas y sprites |
| **0.2** | Mecánicas de juego | Colisiones, animaciones, cámaras, audio y mapas de mosaicos |
| **0.3** | Sistemas avanzados | Componentes reutilizables, físicas, partículas, interfaces y navegación |
| **0.4** | Herramientas de desarrollo | CLI, depurador, analizador de rendimiento, recarga de recursos y plantillas de proyectos |
| **0.5** | Studio | Editor visual, jerarquía de escenas, inspector de propiedades y explorador de recursos |
| **1.0** | Motor de videojuegos | Motor integrado, documentación, exportación y videojuegos de demostración |

```mermaid
graph LR
    V01["0.1 · Núcleo<br/>Ventana, bucle, escenas, entidades, entrada, sprites"]
    V02["0.2 · Mecánicas de juego<br/>Colisiones, animación, cámara, audio, mapas de mosaicos"]
    V03["0.3 · Sistemas avanzados<br/>Componentes, físicas, partículas, UI, navegación"]
    V04["0.4 · Herramientas de desarrollo<br/>CLI, depurador, análisis de rendimiento, recarga"]
    V05["0.5 · Studio<br/>Editor visual e inspector"]
    V10["1.0 · Motor de videojuegos<br/>Documentación, exportación, demostraciones"]

    V01 --> V02 --> V03 --> V04 --> V05 --> V10
```

```mermaid
gantt
    title Hoja de ruta de PyPex
    dateFormat  YYYY-MM-DD
    axisFormat  %m/%y
    section Motor
    Núcleo 0.1               :a1, 2027-01-01, 120d
    Mecánicas de juego 0.2           :a2, after a1, 150d
    Sistemas avanzados 0.3   :a3, after a2, 180d
    Herramientas de desarrollo 0.4    :a4, after a3, 150d
    section Editor visual
    Studio 0.5             :b1, after a4, 240d
    section Publicación
    1.0 Motor de videojuegos        :c1, after b1, 120d
```

> Las fechas del diagrama son ilustrativas; la duración real dependerá del alcance de cada fase.

---

## 8. ¿Cómo nos diferenciamos?

Cinco principios fundamentales:

| Principio | Descripción |
| --- | --- |
| **Python como base** | Python como lenguaje nativo del motor. |
| **Desarrollo desde código** | Posibilidad de desarrollar videojuegos completos sin utilizar el editor. |
| **Preparado para agentes de IA** | Arquitectura y documentación pensadas también para agentes de programación como Codex y Claude Code. |
| **Adecuado para enseñar** | Suficientemente sencillo para enseñar programación, POO y desarrollo de videojuegos. |
| **Código abierto** | Código abierto, extensible y modificable. |

```mermaid
mindmap
  root((PyPex))
    Python como base
      Lenguaje nativo
      Ecosistema PyPI
    Desarrollo desde código
      Juegos sin editor
      API declarativa
    Preparado para agentes de IA
      Documentación clara
      Agentes de código
    Adecuado para enseñar
      POO
      Desarrollo de juegos
    Código abierto
      Extensible
      Plugins
```

Incluso podríamos utilizar tu videojuego **de supervivencia zombi con vista cenital** como proyecto de referencia para validar las capacidades del motor.

---

## 9. Estado actual

Por ahora, **Pygame-CE**, **PySide6**, los módulos y la hoja de ruta son **propuestas arquitectónicas**, no decisiones definitivas.

La recomendación es construir **Motor PyPex** y **PyPex Studio** como dos componentes independientes. Así tendremos un motor funcional que no dependa de su editor, en lugar de construir una interfaz espectacular cuyo único logro sea abrir una ventana — el síndrome de las demos de software, básicamente.
