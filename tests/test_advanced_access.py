"""Acceso avanzado a Pygame: superficie de la ventana y módulo real."""

import pygame
import pytest

from pypex import Game, Scene


def test_pygame_module_is_always_available(tmp_path):
    game = Game("prueba", 160, 120, root=tmp_path)
    assert game.pygame is pygame


def test_surface_is_unavailable_before_run(tmp_path):
    game = Game("prueba", 160, 120, root=tmp_path)
    with pytest.raises(RuntimeError, match="surface"):
        game.surface


def test_advanced_drawing_reaches_the_window_surface(tmp_path):
    seen: dict[str, object] = {}
    quit_after_one_frame = {"pending": True}

    class Demo(Scene):
        def start(self):
            game = self.game
            assert game is not None
            seen["surface_in_start"] = game.surface is pygame.display.get_surface()

        def update(self, dt):
            if quit_after_one_frame["pending"]:
                quit_after_one_frame["pending"] = False
                assert self.game is not None
                self.game.quit()

        def draw(self):
            game = self.game
            assert game is not None
            pygame.draw.circle(game.surface, (255, 0, 0), (20, 20), 4)
            seen["pixel"] = tuple(game.surface.get_at((20, 20)))[:3]

    game = Game("prueba", 160, 120, root=tmp_path)
    game.load_scene(Demo())
    game.run()

    assert seen["surface_in_start"] is True
    assert seen["pixel"] == (255, 0, 0)


def test_surface_is_unavailable_after_run(tmp_path):
    class Demo(Scene):
        def update(self, dt):
            assert self.game is not None
            self.game.quit()

    game = Game("prueba", 160, 120, root=tmp_path)
    game.load_scene(Demo())
    game.run()

    with pytest.raises(RuntimeError, match="surface"):
        game.surface
