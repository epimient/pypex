# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cambios de la revisión final de la API (P10-04, D-049 a D-053)."""

import math
from pathlib import Path

import pygame
import pytest

import pypex as px
from pypex import graphics, timer, window


def save_png(path: Path, size=(4, 2), color=(255, 0, 0, 255)) -> Path:
    image = pygame.Surface(size, pygame.SRCALPHA)
    image.fill(color)
    pygame.image.save(image, str(path))
    return path


def inked(surface) -> set[tuple[int, int]]:
    """Píxeles que no son negros."""
    width, height = surface.get_size()
    return {
        (x, y) for x in range(width) for y in range(height)
        if tuple(surface.get_at((x, y)))[:3] != (0, 0, 0)
    }


def bounds(points):
    xs = [x for x, _ in points]
    ys = [y for _, y in points]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


# --- C1: clear() sin argumentos usa el color de fondo --------------------------


def test_clear_without_arguments_uses_the_background_color(canvas):
    graphics.set_background_color(0, 0, 1)
    graphics.clear()
    assert tuple(canvas.get_at((5, 5)))[:3] == (0, 0, 255)
    graphics.clear(1, 0, 0)
    assert tuple(canvas.get_at((5, 5)))[:3] == (255, 0, 0)
    with pytest.raises(TypeError, match="tres canales"):
        graphics.clear(1, 0)


# --- C2: atributos de solo lectura ----------------------------------------------


def test_sprite_font_and_quad_attributes_are_read_only(canvas, tmp_path):
    sprite = graphics.new_sprite(save_png(tmp_path / "a.png"))
    assert (sprite.width, sprite.height, sprite.path) == (4, 2, tmp_path / "a.png")
    with pytest.raises(AttributeError, match="solo lectura.*scale_x"):
        sprite.width = 8
    font = graphics.new_font(size=20)
    assert font.size == 20 and font.path is None
    with pytest.raises(AttributeError, match="Font.size es de solo lectura.*new_font"):
        font.size = 30
    quad = graphics.new_quad(1, 0, 2, 2)
    assert (quad.x, quad.y, quad.width, quad.height) == (1, 0, 2, 2)
    with pytest.raises(AttributeError, match="Quad.x es de solo lectura"):
        quad.x = 0


# --- F2: girar y escalar en draw ------------------------------------------------


def test_draw_scales_from_the_top_left_corner(canvas, tmp_path):
    sprite = graphics.new_sprite(save_png(tmp_path / "a.png"))
    graphics.draw(sprite, 10, 10, scale_x=3)  # scale_y toma el mismo valor
    assert bounds(inked(canvas)) == (10, 10, 22, 16)
    graphics.clear(0, 0, 0)
    graphics.draw(sprite, 10, 10, scale_x=2, scale_y=1)
    assert bounds(inked(canvas)) == (10, 10, 18, 12)


def test_draw_places_the_origin_at_x_y_and_turns_around_it(canvas, tmp_path):
    sprite = graphics.new_sprite(save_png(tmp_path / "a.png", size=(8, 2)))
    # Sin giro: el centro de la imagen en (40, 40).
    graphics.draw(sprite, 40, 40, origin_x=4, origin_y=1)
    assert bounds(inked(canvas)) == (36, 39, 44, 41)
    # Un cuarto de vuelta alrededor de su centro: queda vertical, en el mismo sitio.
    graphics.clear(0, 0, 0)
    graphics.draw(sprite, 40, 40, angle=math.pi / 2, origin_x=4, origin_y=1)
    left, top, right, bottom = bounds(inked(canvas))
    assert right - left == 2 and bottom - top == 8
    assert (left + right) / 2 == pytest.approx(40, abs=1)
    assert (top + bottom) / 2 == pytest.approx(40, abs=1)


def test_draw_turns_clockwise_around_the_top_left_corner(canvas, tmp_path):
    sprite = graphics.new_sprite(save_png(tmp_path / "a.png", size=(10, 2)))
    # Con y hacia abajo, un cuarto de vuelta positivo apunta la imagen hacia abajo.
    graphics.draw(sprite, 50, 20, angle=math.pi / 2)
    left, top, right, bottom = bounds(inked(canvas))
    assert top >= 19 and bottom == pytest.approx(30, abs=1)
    assert right <= 51


def test_negative_scale_mirrors_around_the_origin(canvas, tmp_path):
    sprite = graphics.new_sprite(save_png(tmp_path / "a.png"))
    graphics.draw(sprite, 30, 10, scale_x=-1, scale_y=1)  # como LÖVE: se extiende a la izquierda de x
    assert bounds(inked(canvas)) == (26, 10, 30, 12)
    graphics.clear(0, 0, 0)
    graphics.draw(sprite, 30, 10, scale_x=-1)  # scale_y copia a scale_x: también hacia arriba
    assert bounds(inked(canvas)) == (26, 8, 30, 10)


def test_transform_arguments_are_checked(canvas, tmp_path):
    sprite = graphics.new_sprite(save_png(tmp_path / "a.png"))
    with pytest.raises(TypeError, match="angle debe ser un número"):
        graphics.draw(sprite, 0, 0, angle="90")
    with pytest.raises(ValueError, match="scale_x debe ser un número finito"):
        graphics.draw(sprite, 0, 0, scale_x=math.inf)
    graphics.draw(sprite, 0, 0, scale_x=0)  # escala cero: no dibuja nada
    assert not inked(canvas)
    sparks = graphics.new_particle_system()
    with pytest.raises(TypeError, match="solo sirven\npara sprites|solo sirven para sprites"):
        graphics.draw(sparks, 0, 0, angle=1)


# --- F1: px.window --------------------------------------------------------------


def test_window_fullscreen_title_and_size(frames):
    seen = {}

    def load():
        px.window.set_fullscreen(True)
        seen["fullscreen"] = (px.window.get_fullscreen(), px.graphics.get_width())
        px.window.set_title("Otro título")
        seen["title"] = px.window.get_title()
        px.window.set_size(200, 100)
        seen["size"] = (px.graphics.get_width(), px.graphics.get_height())
        px.window.set_fullscreen(False)
        seen["window"] = px.window.get_fullscreen()

    def draw():
        px.graphics.rectangle("fill", 190, 90, 5, 5)  # dibuja en la superficie nueva

    frames([[]])
    px.run("Juego", 320, 240, game={"load": load, "draw": draw})
    assert seen == {
        "fullscreen": (True, 320),  # la resolución del juego no cambia
        "title": "Otro título",
        "size": (200, 100),
        "window": False,
    }


def test_window_errors():
    with pytest.raises(RuntimeError, match="juego en marcha"):
        px.window.set_fullscreen(True)
    with pytest.raises(RuntimeError, match="juego en marcha"):
        window.get_title()


def test_window_argument_errors(frames):
    errors = []

    def load():
        for call in (lambda: px.window.set_fullscreen("sí"), lambda: px.window.set_title(""),
                     lambda: px.window.set_size(0, 10)):
            try:
                call()
            except (TypeError, ValueError) as error:
                errors.append(type(error).__name__)

    frames([])
    px.run(game={"load": load})
    assert errors == ["TypeError", "ValueError", "ValueError"]


# --- F3: px.timer ---------------------------------------------------------------


def test_timer_counts_game_time_delta_and_fps(frames):
    seen = []

    def load():
        seen.append(("load", px.timer.get_time(), px.timer.get_delta(), px.timer.get_fps()))

    def update(dt):
        seen.append(("update", px.timer.get_time(), px.timer.get_delta(), px.timer.get_fps()))

    frames([[]] * 4, dt=0.1)  # 0.1 es el dt máximo (MAX_DT)
    px.run(game={"load": load, "update": update})
    assert seen[0] == ("load", 0.0, 0.0, 0)
    assert seen[1] == ("update", 0.1, 0.1, 10)
    assert seen[-1][1] == pytest.approx(0.5)  # 4 fotogramas y el del cierre
    with pytest.raises(RuntimeError, match="juego en marcha"):
        timer.get_time()


# --- F4: textinput y wheelmoved ---------------------------------------------------


def test_textinput_and_wheelmoved_reach_the_game_and_the_scene(frames):
    calls = []
    scene = {
        "textinput": lambda text: calls.append(("escena", "textinput", text)),
        "wheelmoved": lambda x, y: calls.append(("escena", "wheelmoved", x, y)),
    }

    def load():
        px.scene.switch(scene)

    frames([[pygame.event.Event(pygame.TEXTINPUT, text="ñ"),
             pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=1, flipped=False)]])
    px.run(game={
        "load": load,
        "textinput": lambda text: calls.append(("juego", "textinput", text)),
        "wheelmoved": lambda x, y: calls.append(("juego", "wheelmoved", x, y)),
    })
    assert calls == [
        ("juego", "textinput", "ñ"), ("escena", "textinput", "ñ"),
        ("juego", "wheelmoved", 0, 1), ("escena", "wheelmoved", 0, 1),
    ]


def test_wheel_is_not_reported_as_a_mouse_button(frames):
    pressed = []
    frames([[pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=4, pos=(1, 1))]])
    px.run(game={"mousepressed": lambda x, y, button: pressed.append(button)})
    assert pressed == []


# --- F5: quit ---------------------------------------------------------------------


def test_quit_is_called_when_closing_and_true_cancels_it(frames):
    asked = []
    updates = []

    def quit():
        asked.append(len(updates))
        return len(asked) == 1  # la primera vez dice que no

    # Fotograma 1: se pide cerrar la ventana; quit lo impide y el juego sigue.
    # Al agotarse, la prueba llama a px.quit(): ese fotograma termina y entonces
    # quit deja cerrar.
    frames([[pygame.event.Event(pygame.QUIT)], []])
    px.run(game={"quit": quit, "update": updates.append})
    assert asked == [0, 3]
    assert len(updates) == 3


def test_scene_quit_can_also_cancel(frames):
    answers = iter([True, False])

    def load():
        px.scene.switch({"quit": lambda: next(answers)})

    frames([[], []])
    px.run(game={"load": load})  # termina: la segunda respuesta deja cerrar


def test_quit_is_not_called_when_load_fails(frames):
    asked = []

    def load():
        raise ValueError("fallo")

    frames([])
    with pytest.raises(ValueError):
        px.run(game={"load": load, "quit": lambda: asked.append(1)})
    assert asked == []


def test_new_functions_are_in_the_public_api():
    assert {"timer", "window"} <= set(px.__all__)
    # 0.7 añade funciones (D-058); las de 0.6 siguen.
    assert {"get_fullscreen", "get_title", "set_fullscreen", "set_size", "set_title"} <= set(px.window.__all__)
    assert px.timer.__all__ == ["get_delta", "get_fps", "get_time"]
