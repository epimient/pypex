"""Ciclo de vida de Game: orden de callbacks, cierre y errores."""

import pygame
import pytest

from pypex import Entity, Game, Scene
from pypex.core import MAX_DT, clamp_dt


def test_run_requires_initial_scene():
    game = Game("prueba", 160, 120)
    with pytest.raises(RuntimeError, match="escena inicial"):
        game.run()


def test_dimensions_must_be_positive_integers():
    with pytest.raises(ValueError):
        Game("prueba", 0, 120)
    with pytest.raises(ValueError):
        Game("prueba", 160, -1)
    with pytest.raises(TypeError):
        Game("prueba", 160.0, 120)


def test_callback_order_for_one_frame():
    log: list[str] = []

    class Marker(Entity):
        def start(self):
            log.append("entity.start")

        def update(self, dt):
            log.append("entity.update")

        def draw(self):
            log.append("entity.draw")

    class OneFrame(Scene):
        def start(self):
            log.append("scene.start")
            self.add(Marker())

        def update(self, dt):
            log.append("scene.update")
            self.game.quit()

        def draw(self):
            log.append("scene.draw")

        def stop(self):
            log.append("scene.stop")

    game = Game("prueba", 160, 120)
    game.load_scene(OneFrame())
    game.run()

    assert log == [
        "scene.start",
        "entity.start",
        "scene.update",
        "entity.update",
        "scene.draw",
        "entity.draw",
        "scene.stop",
    ]


def test_closing_the_window_stops_before_update():
    log: list[str] = []

    class Closer(Scene):
        def start(self):
            log.append("start")
            pygame.event.post(pygame.event.Event(pygame.QUIT))

        def update(self, dt):
            log.append("update")

        def stop(self):
            log.append("stop")

    game = Game("prueba", 160, 120)
    game.load_scene(Closer())
    game.run()

    assert log == ["start", "stop"]


def test_exception_in_callback_releases_pygame_and_propagates():
    class Broken(Scene):
        def update(self, dt):
            raise ValueError("boom del juego")

    game = Game("prueba", 160, 120)
    game.load_scene(Broken())

    with pytest.raises(ValueError, match="boom del juego"):
        game.run()

    assert pygame.get_init() is False


def test_a_game_runs_only_once():
    class Quit(Scene):
        def update(self, dt):
            self.game.quit()

    game = Game("prueba", 160, 120)
    game.load_scene(Quit())
    game.run()

    with pytest.raises(RuntimeError, match="una vez"):
        game.run()


def test_clamp_dt_limits_long_pauses():
    assert clamp_dt(0.016) == pytest.approx(0.016)
    assert clamp_dt(-0.5) == 0.0
    assert clamp_dt(5.0) == MAX_DT
