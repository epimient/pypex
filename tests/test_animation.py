# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Animaciones: recortes (new_quad) y dibujo volteado (flip_x)."""

from pathlib import Path

import pygame
import pytest

import pypex as px
from pypex import graphics

from .conftest import key, playing

ASSETS = Path(__file__).resolve().parents[1] / "games" / "platformer" / "assets"


def pixel(surface, x, y):
    return tuple(surface.get_at((x, y)))[:3]


@pytest.fixture
def sheet(canvas, tmp_path):
    """Hoja de 2 fotogramas de 4×2: el 0 es rojo y el 1 es azul con su
    columna izquierda verde, para comprobar el volteo."""
    image = pygame.Surface((8, 2))
    image.fill((255, 0, 0), (0, 0, 4, 2))
    image.fill((0, 0, 255), (4, 0, 4, 2))
    image.fill((0, 255, 0), (4, 0, 1, 2))
    pygame.image.save(image, str(tmp_path / "sheet.png"))
    return graphics.new_sprite("sheet.png")


def test_quad_draws_only_its_frame(canvas, sheet):
    second = graphics.new_quad(4, 0, 4, 2)
    graphics.draw(sheet, 10, 10, quad=second)
    assert pixel(canvas, 10, 10) == (0, 255, 0)   # columna izquierda del fotograma 1
    assert pixel(canvas, 11, 10) == (0, 0, 255)
    assert pixel(canvas, 14, 10) == (0, 0, 0)     # no se dibuja el resto de la hoja


def test_flip_x_mirrors_in_place(canvas, sheet):
    graphics.draw(sheet, 10, 10, quad=graphics.new_quad(4, 0, 4, 2), flip_x=True)
    assert pixel(canvas, 13, 10) == (0, 255, 0)   # la columna verde pasa a la derecha
    assert pixel(canvas, 10, 10) == (0, 0, 255)
    assert pixel(canvas, 9, 10) == (0, 0, 0)      # misma esquina: no se desplaza


def test_flip_without_quad_flips_the_whole_image(canvas, sheet):
    graphics.draw(sheet, 0, 0, flip_x=True)
    assert pixel(canvas, 0, 0) == (0, 0, 255) and pixel(canvas, 7, 0) == (255, 0, 0)


def test_quads_follow_the_camera(canvas, sheet):
    graphics.translate(20, 0)
    graphics.draw(sheet, 0, 0, quad=graphics.new_quad(0, 0, 4, 2))
    assert pixel(canvas, 20, 0) == (255, 0, 0)


def test_prepared_frames_are_reused(canvas, sheet):
    quad = graphics.new_quad(4, 0, 4, 2)
    for _ in range(3):
        graphics.draw(sheet, 0, 0, quad=quad, flip_x=True)
        graphics.draw(sheet, 0, 0, quad=graphics.new_quad(4, 0, 4, 2), flip_x=True)
    assert len(sheet._cache) == 1


def test_bad_quads_are_rejected(canvas, sheet):
    with pytest.raises(ValueError, match="positivos"):
        graphics.new_quad(0, 0, 0, 2)
    with pytest.raises(ValueError, match="dentro"):
        graphics.new_quad(-1, 0, 2, 2)
    with pytest.raises(TypeError, match="entero"):
        graphics.new_quad(0.5, 0, 2, 2)
    with pytest.raises(ValueError, match="se sale"):
        graphics.draw(sheet, 0, 0, quad=graphics.new_quad(6, 0, 4, 2))
    with pytest.raises(TypeError, match="new_quad"):
        graphics.draw(sheet, 0, 0, quad=(0, 0, 4, 2))


# --- Brinco -----------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "size"),
    [("hero", (144, 32)), ("enemy", (64, 32)), ("coin", (64, 16)), ("flag", (64, 64)),
     ("grass", (32, 32)), ("dirt", (32, 32)), ("stone", (32, 32)), ("spikes", (32, 32))],
)
def test_brinco_images_match_the_design(name, size):
    """Sección 8 del diseño: tamaños de hojas y mosaicos."""
    assert pygame.image.load(str(ASSETS / f"{name}.png")).get_size() == size


def test_brinco_hero_runs_turns_and_stands(frames):
    from games.platformer import main as brinco

    seen = []

    def update(dt):
        brinco.update(dt)
        seen.append((brinco.frames["hero"].index(brinco.hero_quad()), brinco.player["facing"]))

    events = [[key("left")], [], [], [key("left", down=False)], []]
    frames(events, dt=0.05)
    px.run(game=playing(brinco, update=update))
    running = [frame for frame, _ in seen[:3]]
    assert all(1 <= frame <= 4 for frame in running) and len(set(running)) > 1
    assert seen[0][1] == -1                   # mira a la izquierda
    assert seen[-1] == (0, -1)                # quieto, sigue mirando a la izquierda
