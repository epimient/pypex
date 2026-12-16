# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Grosor de línea, recorte y modos de mezcla de ``px.graphics``, desde 0.7 (D-057)."""

import pygame
import pytest

import pypex as px
from pypex import graphics


def rgb(surface, x, y):
    return tuple(surface.get_at((x, y)))[:3]


def test_line_width_applies_to_lines_and_outlines(canvas):
    assert graphics.get_line_width() == 1
    graphics.line(10, 40, 110, 40)
    assert rgb(canvas, 50, 42) == (0, 0, 0)
    graphics.set_line_width(5)
    assert graphics.get_line_width() == 5
    graphics.line(10, 20, 110, 20)
    assert rgb(canvas, 50, 18) == rgb(canvas, 50, 22) == (255, 255, 255)
    graphics.rectangle("line", 10, 50, 40, 20)
    assert rgb(canvas, 14, 60) == (255, 255, 255) and rgb(canvas, 30, 60) == (0, 0, 0)
    graphics.set_color(1, 0, 0, 0.5)  # semitransparente: se dibuja en una capa que debe caber
    graphics.line(60, 60, 110, 60)
    assert rgb(canvas, 80, 58)[0] > 0
    for bad, error in ((0, ValueError), ("2", TypeError)):
        with pytest.raises(error):
            graphics.set_line_width(bad)


def test_scissor_limits_drawing_until_removed(canvas):
    graphics.set_scissor(10, 10, 20, 20)
    graphics.rectangle("fill", 0, 0, 120, 80)
    assert rgb(canvas, 15, 15) == (255, 255, 255)
    assert rgb(canvas, 5, 5) == rgb(canvas, 40, 40) == (0, 0, 0)
    graphics.set_scissor()
    graphics.rectangle("fill", 0, 0, 120, 80)
    assert rgb(canvas, 40, 40) == (255, 255, 255)
    with pytest.raises(TypeError, match="ningún argumento"):
        graphics.set_scissor(1, 2)
    with pytest.raises(ValueError):
        graphics.set_scissor(0, 0, -1, 5)


def test_blend_modes(canvas, tmp_path):
    canvas.fill((100, 100, 100))
    graphics.set_color(0.2, 0.2, 0.2)
    graphics.set_blend_mode("add")
    assert graphics.get_blend_mode() == "add"
    graphics.rectangle("fill", 0, 0, 10, 10)
    assert rgb(canvas, 5, 5) == (151, 151, 151)
    graphics.set_color(1, 1, 1, 0.5)  # la transparencia reduce lo que suma
    graphics.rectangle("fill", 20, 0, 10, 10)
    assert rgb(canvas, 25, 5) == (228, 228, 228)

    graphics.set_blend_mode("multiply")
    graphics.set_color(0.5, 1, 0)
    graphics.rectangle("fill", 40, 0, 10, 10)
    assert rgb(canvas, 45, 5) == (50, 100, 0)

    graphics.set_blend_mode("replace")
    graphics.set_color(0, 0, 1, 0.5)
    graphics.rectangle("fill", 60, 0, 10, 10)
    assert rgb(canvas, 65, 5) == (0, 0, 255)

    # Imágenes con transparencia: lo transparente no cambia nada al sumar ni al multiplicar.
    image = pygame.Surface((4, 4), pygame.SRCALPHA)
    image.fill((255, 0, 0, 255), (0, 0, 2, 4))
    pygame.image.save(image, str(tmp_path / "medio.png"))
    sprite = graphics.new_sprite(tmp_path / "medio.png")
    for mode, x in (("add", 80), ("multiply", 90)):
        graphics.set_blend_mode(mode)
        graphics.draw(sprite, x, 20)
        assert rgb(canvas, x + 3, 21) == (100, 100, 100)
    assert rgb(canvas, 81, 21) == (255, 100, 100)
    assert rgb(canvas, 91, 21) == (100, 0, 0)
    with pytest.raises(ValueError, match="alpha"):
        graphics.set_blend_mode("screen")


def test_blend_and_scissor_reset_every_frame(frames):
    seen = []

    def draw():
        seen.append((px.graphics.get_blend_mode(), px.graphics.get_line_width()))
        px.graphics.set_blend_mode("add")
        px.graphics.set_scissor(0, 0, 1, 1)
        px.graphics.set_line_width(3)

    frames([[], []])
    px.run(game={"draw": draw})
    assert seen[0] == ("alpha", 1)
    assert seen[1] == ("alpha", 3)  # el grosor se conserva; mezcla y recorte no


def test_particles_follow_the_blend_mode(canvas):
    canvas.fill((100, 100, 100))
    system = graphics.new_particle_system(colors=[(0.2, 0.2, 0.2)], life=10, speed=0, size=4)
    system.emit(1, 0, 0)
    graphics.set_blend_mode("add")
    graphics.draw(system, 50, 40)
    # Con "alpha" una partícula gris oscura oscurecería el fondo; con "add" lo aclara.
    assert max(rgb(canvas, x, y)[0] for x in range(44, 57) for y in range(34, 47)) > 100


def test_window_icon_and_desktop_size(frames, tmp_path, monkeypatch):
    icon = pygame.Surface((32, 32))
    icon.fill((255, 0, 0))
    pygame.image.save(icon, str(tmp_path / "icono.png"))
    (tmp_path / "roto.png").write_bytes(b"no es una imagen")
    set_icons = []
    monkeypatch.setattr(pygame.display, "set_icon", lambda surface: set_icons.append(surface.get_size()))
    results = {}

    def load():
        px.window.set_icon("icono.png")
        results["tamaño"] = px.window.get_desktop_size()
        for bad in ("no-existe.png", "roto.png"):
            try:
                px.window.set_icon(bad)
            except (FileNotFoundError, ValueError) as error:
                results[bad] = type(error).__name__

    frames([[]])
    px.run("Icono", 40, 30, game={"load": load}, root=tmp_path)
    assert set_icons == [(32, 32)]
    width, height = results["tamaño"]
    assert isinstance(width, int) and width > 0 and isinstance(height, int) and height > 0
    assert results["no-existe.png"] == "FileNotFoundError"
    assert results["roto.png"] == "ValueError"
    with pytest.raises(RuntimeError, match="juego en marcha"):
        px.window.get_desktop_size()
