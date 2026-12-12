"""Ejemplo mínimo de PyPex.

Un cuadrado se mueve con las flechas o A/D y el juego se cierra con Escape o
cerrando la ventana. Sirve para comprobar el ciclo completo sin recursos
externos.

Uso::

    python examples/minimal/main.py
    python examples/minimal/main.py --frames 5   # cierra solo (pruebas)
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from pypex import Entity, Game, Scene

SPEED = 220.0
SIZE = 48


class Player(Entity):
    def start(self) -> None:
        self.position.x = 120
        self.position.y = 140

    def update(self, dt: float) -> None:
        game = self.game
        assert game is not None
        if game.input.is_pressed("left"):
            self.position.x -= SPEED * dt
        if game.input.is_pressed("right"):
            self.position.x += SPEED * dt
        self.position.x = min(max(self.position.x, 0), game.width - SIZE)
        if game.input.just_pressed("quit"):
            game.quit()

    def draw(self) -> None:
        assert self.game is not None and self.game.graphics is not None
        self.game.graphics.set_color(0.25, 0.8, 1.0)
        self.game.graphics.rectangle(
            "fill", self.position.x, self.position.y, SIZE, SIZE
        )


class DemoScene(Scene):
    def __init__(self, frames: int | None = None) -> None:
        super().__init__()
        self._frames = frames
        self._elapsed_frames = 0

    def start(self) -> None:
        self.add(Player())

    def update(self, dt: float) -> None:
        self._elapsed_frames += 1
        if self._frames is not None and self._elapsed_frames >= self._frames:
            assert self.game is not None
            self.game.quit()

    def draw(self) -> None:
        assert self.game is not None and self.game.graphics is not None
        self.game.graphics.set_color(0.35, 0.35, 0.45)
        self.game.graphics.rectangle(
            "line", 40, 40, self.game.width - 80, self.game.height - 80
        )


def build_game(frames: int | None = None) -> Game:
    game = Game("PyPex — ejemplo mínimo", 640, 480)
    game.input.bind("left", "left")
    game.input.bind("left", "a")
    game.input.bind("right", "right")
    game.input.bind("right", "d")
    game.input.bind("quit", "escape")
    game.load_scene(DemoScene(frames=frames))
    return game


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Ejemplo mínimo de PyPex.")
    parser.add_argument(
        "--frames",
        type=int,
        default=None,
        help="cierra automáticamente tras N frames; útil para pruebas sin ventana",
    )
    args = parser.parse_args(argv)
    build_game(frames=args.frames).run()


if __name__ == "__main__":
    main()
