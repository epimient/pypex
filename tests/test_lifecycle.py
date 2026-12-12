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
    entity = Entity()

    class Broken(Scene):
        def start(self):
            self.add(entity)

        def update(self, dt):
            raise ValueError("boom del juego")

    game = Game("prueba", 160, 120)
    scene = Broken()
    game.load_scene(scene)

    with pytest.raises(ValueError, match="boom del juego"):
        game.run()

    assert pygame.get_init() is False
    assert scene.game is None
    assert entity.scene is None
    assert entity.game is None
    assert game._active_scene is None


def test_stop_error_detaches_scene_and_entity():
    entity = Entity()

    class BrokenStop(Scene):
        def start(self):
            self.add(entity)

        def update(self, dt):
            self.game.quit()

        def stop(self):
            raise ValueError("fallo al cerrar")

    game = Game("prueba", 160, 120)
    scene = BrokenStop()
    game.load_scene(scene)

    with pytest.raises(ValueError, match="fallo al cerrar"):
        game.run()

    assert pygame.get_init() is False
    assert scene.game is None
    assert entity.scene is None
    assert entity.game is None
    assert game._active_scene is None


def test_update_error_is_preserved_if_stop_also_fails():
    class BothFail(Scene):
        def update(self, dt):
            raise ValueError("error original")

        def stop(self):
            raise RuntimeError("error secundario")

    game = Game("prueba", 160, 120)
    scene = BothFail()
    game.load_scene(scene)

    with pytest.raises(ValueError, match="error original") as error:
        game.run()

    assert isinstance(error.value.__cause__, RuntimeError)
    assert str(error.value.__cause__) == "error secundario"
    assert scene.game is None
    assert game._active_scene is None
    assert pygame.get_init() is False


def test_start_error_cancels_pending_entity_addition():
    entity = Entity()

    class BrokenStart(Scene):
        def start(self):
            self.add(entity)
            raise ValueError("fallo al iniciar")

    scene = BrokenStart()
    game = Game("prueba", 160, 120)
    game.load_scene(scene)

    with pytest.raises(ValueError, match="fallo al iniciar"):
        game.run()

    assert scene.game is None
    assert entity.scene is None
    assert entity._owner is None
    assert scene.entities == ()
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
