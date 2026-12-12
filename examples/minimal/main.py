"""Ejemplo mínimo de PyPex.

El jugador es un sprite que se mueve con las flechas o A/D, la escena muestra
una puntuación de ejemplo y el juego se cierra con Escape o cerrando la
ventana. Sirve para comprobar el ciclo completo con recursos propios.

Uso::

    python examples/minimal/main.py
    python examples/minimal/main.py --frames 5   # cierra solo (pruebas)
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from pypex import Entity, Font, Game, Scene, Sprite

ROOT = Path(__file__).resolve().parent
SPEED = 220.0
SPRITE_PATH = "assets/player.png"
SCORE_TEXT = "Puntos: 0"


class Player(Entity):
    def __init__(self) -> None:
        super().__init__()
        self._sprite: Sprite | None = None

    def start(self) -> None:
        assert self.game is not None
        self._sprite = self.game.graphics.new_sprite(SPRITE_PATH)
        self.position.x = 120
        self.position.y = 140

    def update(self, dt: float) -> None:
        game = self.game
        sprite = self._sprite
        assert game is not None and sprite is not None
        if game.input.is_pressed("left"):
            self.position.x -= SPEED * dt
        if game.input.is_pressed("right"):
            self.position.x += SPEED * dt
        self.position.x = min(max(self.position.x, 0), game.width - sprite.width)
        if game.input.just_pressed("quit"):
            game.quit()

    def draw(self) -> None:
        assert self.game is not None and self._sprite is not None
        self.game.graphics.draw(self._sprite, self.position.x, self.position.y)


class DemoScene(Scene):
    def __init__(self, frames: int | None = None) -> None:
        super().__init__()
        self._frames = frames
        self._elapsed_frames = 0
        self._font: Font | None = None

    def start(self) -> None:
        assert self.game is not None
        self._font = self.game.graphics.new_font(size=20)
        self.add(Player())

    def update(self, dt: float) -> None:
        self._elapsed_frames += 1
        if self._frames is not None and self._elapsed_frames >= self._frames:
            assert self.game is not None
            self.game.quit()

    def draw(self) -> None:
        assert self.game is not None and self._font is not None
        graphics = self.game.graphics
        graphics.set_color(1.0, 1.0, 1.0)
        graphics.set_font(self._font)
        graphics.print(SCORE_TEXT, 16, 12)
        graphics.set_color(0.35, 0.35, 0.45)
        graphics.rectangle(
            "line", 40, 40, self.game.width - 80, self.game.height - 80
        )


def build_game(frames: int | None = None) -> Game:
    game = Game("PyPex — ejemplo mínimo", 640, 480, root=ROOT)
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
