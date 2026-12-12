"""Altas y bajas de entidades durante un frame."""

import pytest

from pypex import Entity, Game, Scene


def test_add_during_update_starts_at_end_and_draws_same_frame():
    log: list[str] = []

    class Late(Entity):
        def start(self):
            log.append("entity.start")

        def update(self, dt):
            log.append("entity.update")

        def draw(self):
            log.append("entity.draw")

    class Adder(Scene):
        def __init__(self):
            super().__init__()
            self.frames = 0

        def update(self, dt):
            self.frames += 1
            log.append(f"scene.update{self.frames}")
            if self.frames == 1:
                self.add(Late())
            else:
                self.game.quit()

        def draw(self):
            log.append(f"scene.draw{self.frames}")

    game = Game("prueba", 160, 120)
    game.load_scene(Adder())
    game.run()

    assert log == [
        "scene.update1",
        "entity.start",
        "scene.draw1",
        "entity.draw",
        "scene.update2",
        "entity.update",
        "scene.draw2",
        "entity.draw",
    ]


def test_remove_during_update_skips_draw_and_unlinks():
    log: list[str] = []
    removed: list[Entity] = []

    class Target(Entity):
        def start(self):
            log.append("entity.start")

        def update(self, dt):
            log.append("entity.update")

        def draw(self):
            log.append("entity.draw")

    class Remover(Scene):
        def start(self):
            self.target = Target()
            self.add(self.target)

        def update(self, dt):
            log.append("scene.update")
            if not removed:
                self.remove(self.target)
                removed.append(self.target)
            else:
                self.game.quit()

    game = Game("prueba", 160, 120)
    game.load_scene(Remover())
    game.run()

    entity = removed[0]
    assert log == ["entity.start", "scene.update", "scene.update"]
    assert entity.scene is None
    assert entity.game is None


def test_remove_cancels_a_pending_add():
    log: list[str] = []

    class Pending(Entity):
        def start(self):
            log.append("entity.start")

    class Cancelled(Scene):
        def start(self):
            entity = Pending()
            self.add(entity)
            self.remove(entity)

        def update(self, dt):
            self.game.quit()

    game = Game("prueba", 160, 120)
    game.load_scene(Cancelled())
    game.run()

    assert log == []


def test_duplicate_add_is_rejected():
    scene = Scene()
    entity = Entity()

    scene.add(entity)
    with pytest.raises(ValueError, match="ya pertenece"):
        scene.add(entity)


def test_entity_cannot_belong_to_two_scenes():
    first = Scene()
    second = Scene()
    entity = Entity()

    first.add(entity)
    with pytest.raises(ValueError, match="ya pertenece"):
        second.add(entity)


def test_remove_from_foreign_scene_is_rejected():
    scene = Scene()
    stranger = Entity()

    with pytest.raises(ValueError, match="no pertenece"):
        scene.remove(stranger)


def test_add_rejects_non_entities():
    scene = Scene()
    with pytest.raises(TypeError, match="Entity"):
        scene.add("no soy una entidad")


def test_entities_view_is_a_tuple_and_keeps_order():
    seen: list[tuple[Entity, ...]] = []

    class Ordered(Scene):
        def start(self):
            self.first = Entity(x=1, y=1)
            self.second = Entity(x=2, y=2)
            self.add(self.first)
            self.add(self.second)

        def update(self, dt):
            seen.append(self.entities)
            self.game.quit()

    game = Game("prueba", 160, 120)
    scene = Ordered()
    game.load_scene(scene)
    game.run()

    assert isinstance(seen[0], tuple)
    assert seen[0] == (scene.first, scene.second)
