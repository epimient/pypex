"""Recursos, sprites, fuentes y texto."""

import shutil
from pathlib import Path

import pygame
import pytest

from pypex import Font, Game, Graphics, Scene, Sprite


@pytest.fixture
def canvas():
    return pygame.Surface((120, 80))


@pytest.fixture
def graphics(canvas, tmp_path):
    return Graphics(canvas, root=tmp_path)


def save_png(path: Path, size=(4, 4), color=(255, 0, 0, 255)) -> None:
    image = pygame.Surface(size, pygame.SRCALPHA)
    image.fill(color)
    pygame.image.save(image, str(path))


def ink_width(surface: pygame.Surface) -> int:
    width, height = surface.get_size()
    max_x = -1
    for x in range(width):
        for y in range(height):
            if tuple(surface.get_at((x, y)))[:3] != (0, 0, 0):
                max_x = max(max_x, x)
    return max_x + 1


def test_new_sprite_loads_size_and_path(graphics, tmp_path):
    save_png(tmp_path / "player.png", size=(3, 5))
    sprite = graphics.new_sprite("player.png")

    assert isinstance(sprite, Sprite)
    assert (sprite.width, sprite.height) == (3, 5)
    assert sprite.path == (tmp_path / "player.png").resolve()


def test_draw_uses_top_left_in_logical_pixels(graphics, canvas, tmp_path):
    save_png(tmp_path / "block.png", size=(4, 4), color=(0, 0, 255, 255))
    sprite = graphics.new_sprite("block.png")
    graphics.clear((0.0, 0.0, 0.0))
    graphics.draw(sprite, 10.6, 5.4)

    assert tuple(canvas.get_at((11, 5)))[:3] == (0, 0, 255)
    assert tuple(canvas.get_at((10, 5)))[:3] == (0, 0, 0)


def test_sprite_transparency_is_respected(graphics, canvas, tmp_path):
    image = pygame.Surface((2, 1), pygame.SRCALPHA)
    image.set_at((0, 0), (255, 0, 0, 255))
    image.set_at((1, 0), (0, 0, 0, 0))
    pygame.image.save(image, str(tmp_path / "alpha.png"))

    graphics.clear((1.0, 1.0, 1.0))
    graphics.draw(graphics.new_sprite("alpha.png"), 0, 0)

    assert tuple(canvas.get_at((0, 0)))[:3] == (255, 0, 0)
    assert tuple(canvas.get_at((1, 0)))[:3] == (255, 255, 255)


def test_missing_sprite_reports_requested_path_and_root(graphics, tmp_path):
    with pytest.raises(FileNotFoundError) as error:
        graphics.new_sprite("assets/player.png")

    message = str(error.value)
    assert "assets/player.png" in message
    assert str(tmp_path) in message


def test_absolute_sprite_path_ignores_root(canvas, tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    absolute = tmp_path / "outside.png"
    save_png(absolute)

    graphics = Graphics(canvas, root=root)
    sprite = graphics.new_sprite(str(absolute))

    assert sprite.path == absolute
    assert (sprite.width, sprite.height) == (4, 4)


def test_draw_rejects_plain_surfaces(graphics):
    with pytest.raises(TypeError, match="new_sprite"):
        graphics.draw(pygame.Surface((2, 2)), 0, 0)


def test_default_font_prints_text(graphics, canvas):
    pygame.font.init()
    font = graphics.new_font(size=20)

    assert isinstance(font, Font)
    assert font.path is None
    assert font.measure("Hola")[0] > 0

    graphics.clear((0.0, 0.0, 0.0))
    graphics.set_color(1.0, 1.0, 1.0)
    graphics.print("Hola", 2, 2)

    assert ink_width(canvas) > 2


def test_custom_font_loads_from_root(graphics, tmp_path):
    pygame.font.init()
    bundled = Path(pygame.__file__).parent / pygame.font.get_default_font()
    shutil.copy(bundled, tmp_path / "hud.ttf")

    font = graphics.new_font("hud.ttf", size=18)

    assert font.path == (tmp_path / "hud.ttf").resolve()
    assert font.measure("Puntos")[0] > 0


def test_set_font_changes_rendered_size(canvas, tmp_path):
    pygame.font.init()
    graphics = Graphics(canvas, root=tmp_path)
    graphics.clear((0.0, 0.0, 0.0))
    graphics.set_color(1.0, 1.0, 1.0)
    graphics.set_font(graphics.new_font(size=10))
    graphics.print("MMMM", 0, 0)
    small = ink_width(canvas)

    graphics.clear((0.0, 0.0, 0.0))
    graphics.set_font(graphics.new_font(size=30))
    graphics.print("MMMM", 0, 0)
    large = ink_width(canvas)

    assert large > small


def test_set_font_rejects_other_objects(graphics):
    with pytest.raises(TypeError, match="new_font"):
        graphics.set_font("no soy una fuente")


def test_missing_font_reports_requested_path_and_root(graphics, tmp_path):
    with pytest.raises(FileNotFoundError) as error:
        graphics.new_font("fuentes/hud.ttf", size=16)

    message = str(error.value)
    assert "fuentes/hud.ttf" in message
    assert str(tmp_path) in message


def test_font_size_must_be_positive(graphics):
    with pytest.raises(TypeError):
        graphics.new_font(size=16.0)
    with pytest.raises(ValueError):
        graphics.new_font(size=0)


def test_graphics_is_only_available_during_run(tmp_path):
    game = Game("prueba", 160, 120, root=tmp_path)

    with pytest.raises(RuntimeError, match="Scene.start"):
        game.graphics


def test_game_uses_explicit_root(tmp_path):
    game = Game("prueba", 160, 120, root=tmp_path)
    assert game.root == tmp_path.resolve()


def test_scene_can_load_assets_during_run(tmp_path):
    save_png(tmp_path / "player.png")
    loaded: list[Sprite] = []

    class Loader(Scene):
        def start(self):
            loaded.append(self.game.graphics.new_sprite("player.png"))
            self.game.quit()

    game = Game("prueba", 160, 120, root=tmp_path)
    game.load_scene(Loader())
    game.run()

    assert loaded[0].path == (tmp_path / "player.png").resolve()
