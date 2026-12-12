"""Cambio de la única escena activa."""

import pytest

from pypex import Entity, Game, Scene


def test_change_scene_last_request_wins_and_draws_without_update():
    log: list[str] = []

    class Discarded(Scene):
        def start(self):
            log.append("b.start")

        def update(self, dt):
            log.append("b.update")

    class Chosen(Scene):
        def start(self):
            log.append("c.start")

        def update(self, dt):
            log.append("c.update")
            self.game.quit()

        def draw(self):
            log.append("c.draw")

        def stop(self):
            log.append("c.stop")

    class Switcher(Scene):
        def __init__(self):
            super().__init__()
            self.discarded = Discarded()
            self.chosen = Chosen()

        def update(self, dt):
            self.game.change_scene(self.discarded)
            self.game.change_scene(self.chosen)

        def draw(self):
            log.append("a.draw")

        def stop(self):
            log.append("a.stop")

    game = Game("prueba", 160, 120)
    game.load_scene(Switcher())
    game.run()

    assert log == [
        "a.stop",
        "c.start",
        "c.draw",
        "c.update",
        "c.draw",
        "c.stop",
    ]
    assert "b.start" not in log
    assert "a.draw" not in log


def test_request_for_current_scene_cancels_pending_transition():
    log: list[str] = []

    class Other(Scene):
        def start(self):
            log.append("other.start")

    class Current(Scene):
        def update(self, dt):
            self.game.change_scene(other)
            self.game.change_scene(self)
            self.game.quit()

        def stop(self):
            log.append("current.stop")

    other = Other()
    game = Game("prueba", 160, 120)
    game.load_scene(Current())
    game.run()

    assert log == ["current.stop"]


def test_switch_detaches_entities_of_previous_scene():
    entity = Entity()

    class First(Scene):
        def start(self):
            self.add(entity)

        def update(self, dt):
            self.game.change_scene(second)

    class Second(Scene):
        def update(self, dt):
            self.game.quit()

    second = Second()
    game = Game("prueba", 160, 120)
    game.load_scene(First())
    game.run()

    assert entity.scene is None


def test_change_scene_before_run_is_rejected():
    game = Game("prueba", 160, 120)
    with pytest.raises(RuntimeError, match="load_scene"):
        game.change_scene(Scene())


def test_only_one_initial_scene_is_allowed():
    game = Game("prueba", 160, 120)
    game.load_scene(Scene())
    with pytest.raises(RuntimeError, match="escena inicial"):
        game.load_scene(Scene())


def test_reusing_a_scene_restarts_and_rebinds_its_entities():
    class Counter(Entity):
        def __init__(self):
            super().__init__()
            self.starts = 0
            self.updates = 0
            self.always_attached = True

        def start(self):
            self.starts += 1

        def update(self, dt):
            self.updates += 1
            self.always_attached &= self.scene is not None and self.game is not None

    entity = Counter()
    middle = None

    class Start(Scene):
        def __init__(self):
            super().__init__()
            self.visits = 0

        def start(self):
            self.visits += 1
            if self.visits == 1:
                self.add(entity)

        def update(self, dt):
            if self.visits == 1:
                self.game.change_scene(middle)
            else:
                self.game.quit()

    class Middle(Scene):
        def update(self, dt):
            self.game.change_scene(start)

    start = Start()
    middle = Middle()
    game = Game("prueba", 160, 120)
    game.load_scene(start)
    game.run()

    assert start.visits == 2
    assert entity.starts == 2
    assert entity.updates == 2
    assert entity.always_attached is True
    assert entity.scene is None
