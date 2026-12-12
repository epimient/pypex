"""Núcleo de PyPex: configuración, ciclo de ejecución y cierre garantizado.

Orden de un frame (contrato 0.1):

1. eventos de Pygame y actualización de ``Input``;
2. cálculo de ``dt``;
3. ``Scene.update`` y ``Entity.update``;
4. aplicación de altas, bajas y cambio de escena pendientes;
5. limpieza del lienzo, ``Scene.draw`` y ``Entity.draw``;
6. presentación del frame.

``Game`` es dueño de la ventana y del bucle; jamás se presenta el frame desde
el juego.
"""

from __future__ import annotations

import sys
from pathlib import Path

from ._pygame import Media, pygame
from .graphics import Graphics
from .input import Input
from .scene import Scene

__all__ = ["Game", "FPS", "MAX_DT", "clamp_dt"]

FPS = 60
MAX_DT = 0.1


def _default_root() -> Path:
    """Raíz del proyecto: directorio del script de entrada o directorio actual.

    Es el equivalente a la carpeta del juego en LÖVE. Si no hay un script real
    (REPL, pruebas), se usa el directorio de trabajo.
    """
    main = sys.modules.get("__main__")
    main_file = getattr(main, "__file__", None)
    if main_file:
        return Path(main_file).resolve().parent
    if sys.argv and sys.argv[0]:
        candidate = Path(sys.argv[0])
        if candidate.is_file():
            return candidate.resolve().parent
    return Path.cwd()


def clamp_dt(raw: float) -> float:
    """Limita ``dt`` a ``[0, MAX_DT]`` para amortiguar pausas largas."""
    return min(max(raw, 0.0), MAX_DT)


def _positive_size(name: str, value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} debe ser un entero, no {type(value).__name__}.")
    if value <= 0:
        raise ValueError(f"{name} debe ser positivo; se recibió {value}.")
    return value


class Game:
    """Ventana, bucle principal y servicios de una ejecución de PyPex."""

    def __init__(
        self,
        title: str,
        width: int,
        height: int,
        *,
        root: str | Path | None = None,
    ) -> None:
        if not isinstance(title, str) or not title:
            raise ValueError("title debe ser texto no vacío.")
        self.title = title
        self.width = _positive_size("width", width)
        self.height = _positive_size("height", height)
        self.root = (
            Path(root).expanduser().resolve() if root is not None else _default_root()
        )
        self.input = Input()
        # Módulo real para la vía de escape documentada (D-018).
        self.pygame = pygame
        self._graphics: Graphics | None = None
        self._initial_scene: Scene | None = None
        self._active_scene: Scene | None = None
        self._pending_scene: Scene | None = None
        self._running = False
        self._has_run = False
        self._quit_requested = False
        self._media: Media | None = None

    @property
    def graphics(self) -> Graphics:
        """Servicio de dibujo; solo existe durante ``run``.

        Carga sprites y fuentes en ``Scene.start`` o ``Entity.start``, no en
        constructores ni en ``draw``.
        """
        if self._graphics is None:
            raise RuntimeError(
                "game.graphics solo está disponible durante Game.run(); "
                "carga recursos en Scene.start o Entity.start."
            )
        return self._graphics

    @property
    def surface(self) -> pygame.Surface:
        """Superficie de la ventana; disponible solo durante ``run`` (D-018).

        Es la vía de escape para dibujar con ``game.pygame``. El juego no debe
        presentarla, sustituirla, cerrar Pygame ni consumir sus eventos.
        """
        if not self._running or self._media is None:
            raise RuntimeError(
                "game.surface solo está disponible durante Game.run(); "
                "dibuja desde Scene.draw o Entity.draw."
            )
        return self._media.surface

    def load_scene(self, scene: Scene) -> None:
        """Establece la escena inicial; no la inicia hasta ``run``."""
        if not isinstance(scene, Scene):
            raise TypeError(
                f"load_scene espera una Scene, recibió {type(scene).__name__}."
            )
        if self._has_run or self._running:
            raise RuntimeError("La escena inicial debe fijarse antes de run().")
        if self._initial_scene is not None:
            raise RuntimeError("Ya existe una escena inicial para este Game.")
        self._initial_scene = scene

    def change_scene(self, scene: Scene) -> None:
        """Solicita sustituir la escena activa al final del ``update`` actual."""
        if not self._running:
            raise RuntimeError(
                "change_scene solo puede usarse durante run(); para la primera "
                "escena usa load_scene."
            )
        if not isinstance(scene, Scene):
            raise TypeError(
                f"change_scene espera una Scene, recibió {type(scene).__name__}."
            )
        if scene is self._active_scene:
            # La última solicitud prevalece, incluso si cancela un cambio previo.
            self._pending_scene = None
            return
        self._pending_scene = scene

    def quit(self) -> None:
        """Solicita cerrar de forma ordenada al terminar el frame actual."""
        self._quit_requested = True

    def run(self) -> None:
        """Inicializa, ejecuta el bucle hasta el cierre y libera recursos."""
        if self._running:
            raise RuntimeError("Game.run() ya está en ejecución.")
        if self._has_run:
            raise RuntimeError("Una instancia de Game solo puede ejecutarse una vez.")
        if self._initial_scene is None:
            raise RuntimeError(
                "Game.run() requiere una escena inicial; usa load_scene(scene)."
            )

        media = Media(self.title, self.width, self.height, FPS)
        self._media = media
        self._running = True
        self._quit_requested = False
        try:
            surface = media.open()
            self._graphics = Graphics(surface, root=self.root)
            self._enter_scene(self._initial_scene)
            self._loop(media)
        except BaseException as original_error:
            # Conservar el error original y mostrar el fallo secundario como causa.
            try:
                self._exit_scene()
            except BaseException as close_error:
                raise original_error from close_error
            raise
        else:
            self._exit_scene()
        finally:
            self._graphics = None
            self._pending_scene = None
            self._running = False
            self._has_run = True
            media.close()
            self._media = None

    def _loop(self, media: Media) -> None:
        while not self._quit_requested:
            events = media.poll_events()
            if media.window_closed(events):
                self._quit_requested = True
                break
            self.input._begin_frame(events)
            dt = clamp_dt(media.tick())

            scene = self._active_scene
            assert scene is not None
            scene.update(dt)
            for entity in scene._entities_to_update():
                entity.update(dt)
            scene._flush_pending()
            self._apply_scene_transition()

            graphics = self.graphics
            assert graphics is not None
            graphics.clear()

            scene = self._active_scene
            assert scene is not None
            scene.draw()
            for entity in scene.entities:
                entity.draw()
            media.present()

    def _apply_scene_transition(self) -> None:
        target = self._pending_scene
        if target is None:
            return
        self._pending_scene = None
        self._exit_scene()
        self._enter_scene(target)

    def _enter_scene(self, scene: Scene) -> None:
        scene._activate(self)
        self._active_scene = scene
        scene.start()
        scene._attach_existing()
        scene._flush_pending()

    def _exit_scene(self) -> None:
        scene = self._active_scene
        if scene is None:
            return
        self._active_scene = None
        try:
            scene.stop()
        finally:
            scene._deactivate()
