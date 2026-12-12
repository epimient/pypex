"""Entrada del juego: ``python -m games.invaders.main``."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from pypex import Game

from . import config
from .scenes import Session, StartScene

ROOT = Path(__file__).resolve().parent


def build_game(frames: int | None = None) -> Game:
    """Crea el juego y vincula sus acciones sin abrir la ventana."""
    if frames is not None and frames <= 0:
        raise ValueError("El límite de fotogramas debe ser positivo.")
    game = Game("Invasores de PyPex", config.WIDTH, config.HEIGHT, root=ROOT)
    for key in ("left", "a"):
        game.input.bind("left", key)
    for key in ("right", "d"):
        game.input.bind("right", key)
    game.input.bind("shoot", "space")
    game.input.bind("start", "space")
    game.input.bind("start", "enter")
    game.input.bind("quit", "escape")
    game.load_scene(StartScene(Session(frame_limit=frames)))
    return game


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Invasores de PyPex.")
    parser.add_argument(
        "--frames",
        type=int,
        default=None,
        help="cierra automáticamente tras N fotogramas; útil para pruebas",
    )
    args = parser.parse_args(argv)
    if args.frames is not None and args.frames <= 0:
        parser.error("--frames debe ser un entero positivo")
    build_game(frames=args.frames).run()


if __name__ == "__main__":
    main()
