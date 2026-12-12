"""Entrada por acciones: estados de un frame y errores claros."""

import pygame
import pytest

from pypex import Game, Scene


def test_is_pressed_just_pressed_and_just_released_live_one_frame():
    game = Game("prueba", 160, 120)
    game.input.bind("right", "right")
    records: list[tuple[bool, bool, bool]] = []

    class Reader(Scene):
        def start(self):
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))

        def update(self, dt):
            game = self.game
            records.append(
                (
                    game.input.is_pressed("right"),
                    game.input.just_pressed("right"),
                    game.input.just_released("right"),
                )
            )
            if len(records) == 1:
                pygame.event.post(pygame.event.Event(pygame.KEYUP, key=pygame.K_RIGHT))
            else:
                game.quit()

    game.load_scene(Reader())
    game.run()

    assert records == [(True, True, False), (False, False, True)]


def test_several_keys_can_share_an_action():
    game = Game("prueba", 160, 120)
    game.input.bind("right", "right")
    game.input.bind("right", "d")
    pressed: list[bool] = []

    class Reader(Scene):
        def start(self):
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d))

        def update(self, dt):
            pressed.append(self.game.input.is_pressed("right"))
            self.game.quit()

    game.load_scene(Reader())
    game.run()

    assert pressed == [True]


def test_integer_key_codes_are_accepted():
    game = Game("prueba", 160, 120)
    game.input.bind("jump", pygame.K_SPACE)
    assert game.input.is_pressed("jump") is False


def test_unknown_action_names_the_registered_ones():
    game = Game("prueba", 160, 120)
    game.input.bind("left", "left")

    with pytest.raises(KeyError, match="left"):
        game.input.is_pressed("leftt")


def test_unknown_key_is_rejected():
    game = Game("prueba", 160, 120)
    with pytest.raises(ValueError, match="Tecla desconocida"):
        game.input.bind("jump", "not-a-real-key")


def test_actions_need_a_non_empty_name():
    game = Game("prueba", 160, 120)
    with pytest.raises(ValueError):
        game.input.bind("", "space")
