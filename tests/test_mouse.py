# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""px.mouse, mousepressed/mousereleased y las formas circle y line."""

import pygame
import pytest

import pypex as px
from pypex import graphics, mouse


def press(x, y, button=1, down=True):
    kind = pygame.MOUSEBUTTONDOWN if down else pygame.MOUSEBUTTONUP
    return pygame.event.Event(kind, pos=(x, y), button=button)


def motion(x, y):
    return pygame.event.Event(pygame.MOUSEMOTION, pos=(x, y), rel=(0, 0), buttons=(0, 0, 0))


def test_callbacks_receive_position_and_love_button_numbers(frames):
    seen = []
    frames([[press(10, 20, 1)], [press(10, 20, 1, down=False), press(30, 40, 3)], [press(5, 6, 2)]])
    px.run(game={
        "mousepressed": lambda x, y, b: seen.append(("press", x, y, b)),
        "mousereleased": lambda x, y, b: seen.append(("release", x, y, b)),
    })
    # Pygame: 3 es el derecho y 2 el central; en PyPex, como en LÖVE, al revés.
    assert seen == [("press", 10, 20, 1), ("release", 10, 20, 1), ("press", 30, 40, 2), ("press", 5, 6, 3)]


def test_position_and_is_down_follow_the_events(frames):
    seen = []

    def update(dt):
        seen.append((mouse.get_position(), mouse.is_down(1), mouse.is_down(2, 3)))

    frames([[motion(50, 60)], [press(70, 80, 1)], [press(70, 80, 3)], [press(70, 80, 1, down=False)]])
    px.run(game={"update": update})
    assert seen[:4] == [
        ((50, 60), False, False),
        ((70, 80), True, False),
        ((70, 80), True, True),
        ((70, 80), False, True),
    ]
    assert (mouse.get_x(), mouse.get_y()) == (0, 0)  # se reinicia al cerrar


def test_wheel_is_not_a_button_and_stray_releases_are_ignored(frames):
    seen = []
    frames([[press(1, 1, 4), press(1, 1, 5), press(1, 1, 1, down=False)]])
    px.run(game={"mousepressed": lambda *a: seen.append(a), "mousereleased": lambda *a: seen.append(a)})
    assert seen == []


def test_focus_loss_releases_mouse_buttons_and_keys(frames):
    seen = []
    focus = pygame.event.Event(pygame.WINDOWFOCUSLOST)
    keydown = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)
    frames([[press(9, 9, 1), keydown], [focus]])
    px.run(game={
        "mousereleased": lambda x, y, b: seen.append(("mouse", x, y, b)),
        "keyreleased": lambda key: seen.append(("key", key)),
    })
    assert ("mouse", 9, 9, 1) in seen and ("key", "a") in seen
    assert not mouse.is_down(1)


def test_keyboard_and_mouse_notices_keep_their_order(frames):
    seen = []
    keydown = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
    frames([[press(1, 2, 1), keydown, press(1, 2, 1, down=False)]])
    px.run(game={
        "mousepressed": lambda *a: seen.append("press"),
        "mousereleased": lambda *a: seen.append("release"),
        "keypressed": lambda key: seen.append(key),
    })
    assert seen == ["press", "space", "release"]


def test_bad_buttons():
    with pytest.raises(TypeError, match="al menos un botón"):
        mouse.is_down()
    with pytest.raises(TypeError, match="números"):
        mouse.is_down("left")
    with pytest.raises(ValueError, match="desconocido"):
        mouse.is_down(9)


# --- Formas -----------------------------------------------------------------


def pixel(surface, x, y):
    return tuple(surface.get_at((x, y)))[:3]


def test_circle_fill_and_line_modes(canvas):
    graphics.set_color(1, 0, 0)
    graphics.circle("fill", 30, 30, 10)
    assert pixel(canvas, 30, 30) == (255, 0, 0)
    assert pixel(canvas, 30, 21) == (255, 0, 0) and pixel(canvas, 30, 18) == (0, 0, 0)
    graphics.set_color(0, 1, 0)
    graphics.circle("line", 80, 30, 10)
    assert pixel(canvas, 80, 30) == (0, 0, 0)          # hueco
    assert pixel(canvas, 89, 30) == (0, 255, 0)        # borde (Pygame lo pinta hacia dentro)


def test_line_draws_between_points(canvas):
    graphics.set_color(1, 1, 1)
    graphics.line(10, 50, 40, 50)
    assert all(pixel(canvas, x, 50) == (255, 255, 255) for x in (10, 25, 40))
    assert pixel(canvas, 41, 50) == (0, 0, 0)


def test_shapes_respect_alpha_and_camera(canvas):
    graphics.clear(1, 1, 1)
    graphics.translate(5, 0)
    graphics.set_color(0, 0, 0, 0.5)
    graphics.circle("fill", 20, 20, 6)
    graphics.line(0, 60, 10, 60)
    r = pixel(canvas, 25, 20)[0]
    assert 120 <= r <= 135                              # mezclado y desplazado
    assert pixel(canvas, 20 - 6 + 5 - 2, 20)[0] == 255   # fuera del círculo
    assert 120 <= pixel(canvas, 5, 60)[0] <= 135 and pixel(canvas, 4, 60)[0] == 255


def test_bad_circles(canvas):
    with pytest.raises(ValueError, match="positivo"):
        graphics.circle("fill", 0, 0, 0)
    with pytest.raises(TypeError, match="radius"):
        graphics.circle("fill", 0, 0, "5")
    with pytest.raises(ValueError, match="fill"):
        graphics.circle("solid", 0, 0, 5)


def test_set_visible_hides_the_pointer_until_the_next_game(frames, monkeypatch):
    shown = []
    monkeypatch.setattr(pygame.mouse, "set_visible", lambda visible: shown.append(visible))
    seen = []

    def load():
        px.mouse.set_visible(False)
        seen.append(px.mouse.is_visible())
        with pytest.raises(TypeError, match="True o False"):
            px.mouse.set_visible(0)

    frames([[]])
    px.run(game={"load": load})
    frames([[]])
    px.run(game={"load": lambda: seen.append(px.mouse.is_visible())})
    assert seen == [False, True]  # cada partida empieza con el puntero a la vista
    assert shown == [True, False, True]


def test_system_cursor_name_and_reset(frames, monkeypatch):
    shown = []
    monkeypatch.setattr(pygame.mouse, "set_cursor", lambda cursor: shown.append(cursor))

    def load():
        px.mouse.set_cursor("hand")
        with pytest.raises(ValueError, match="Cursor desconocido"):
            px.mouse.set_cursor("unknown")
        with pytest.raises(TypeError, match="texto"):
            px.mouse.set_cursor(1)

    frames([[]])
    px.run(game={"load": load})
    frames([[]])
    px.run()
    assert [cursor.data[0] for cursor in shown] == [pygame.SYSTEM_CURSOR_ARROW,
                                                     pygame.SYSTEM_CURSOR_HAND,
                                                     pygame.SYSTEM_CURSOR_ARROW]


def test_set_position_moves_the_pointer_in_game_pixels(frames, monkeypatch):
    """Desde 0.15 (D-085): con set_scale(2), (10, 20) del juego es (20, 40) de la ventana."""
    moved = []
    monkeypatch.setattr(pygame.mouse, "set_pos", lambda *args: moved.append(args))
    seen = []

    def load():
        px.window.set_scale(2)
        px.mouse.set_position(10, 20.6)
        seen.append(px.mouse.get_position())
        for bad, error in (("a", TypeError), (float("nan"), ValueError), (True, TypeError)):
            with pytest.raises(error):
                px.mouse.set_position(bad, 0)

    frames([[]])
    px.run("ratón", 160, 120, game={"load": load})
    assert moved == [(20, 41)] and seen == [(10, 20)]
    with pytest.raises(RuntimeError, match="en marcha"):
        px.mouse.set_position(0, 0)


def test_an_image_cursor_has_its_tip_and_follows_the_scale(frames, monkeypatch, tmp_path):
    """Desde 0.15 (D-085): set_cursor(sprite, x, y), ampliado como el juego."""
    pygame.image.save(pygame.Surface((8, 6)), str(tmp_path / "mira.png"))
    shown = []
    monkeypatch.setattr(pygame.mouse, "set_cursor", lambda cursor: shown.append(cursor))

    def load():
        mira = px.graphics.new_sprite(str(tmp_path / "mira.png"))
        px.mouse.set_cursor(mira, 3, 2)
        px.window.set_scale(2)  # se rehace al doble
        with pytest.raises(ValueError, match="fuera de la imagen"):
            px.mouse.set_cursor(mira, 8, 0)
        with pytest.raises(TypeError, match="enteros"):
            px.mouse.set_cursor(mira, 1.5, 0)
        with pytest.raises(TypeError, match="solo sirven"):
            px.mouse.set_cursor("hand", 1, 1)
        px.mouse.set_cursor("hand")  # y vuelve a uno del sistema
        px.window.set_scale(1)  # sin cursor de imagen, la escala no lo toca

    frames([[]])
    px.run("ratón", 160, 120, game={"load": load})
    images = [c for c in shown if c.type == "color"]
    assert [(c.data[0], c.data[1].get_size()) for c in images] == [((3, 2), (8, 6)), ((6, 4), (16, 12))]
    assert shown[-1].type == "system"
