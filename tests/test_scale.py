# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""px.window.set_scale (desde 0.8, D-062): ventana ampliada y nítida."""

import math

import pygame
import pytest

import pypex as px
from pypex import graphics


@pytest.fixture
def scaled(tmp_path):
    """Un juego de 120×80 dibujado en una ventana al doble (240×160)."""
    pygame.init()
    surface = pygame.Surface((240, 160))
    graphics._open(surface, tmp_path)
    graphics._set_scale(2, surface)
    yield surface
    graphics._close()


def painted(surface, color=(255, 255, 255)):
    """Rectángulo que ocupan los píxeles de ese color, en píxeles de la ventana."""
    points = [(x, y) for x in range(surface.get_width()) for y in range(surface.get_height())
              if surface.get_at((x, y))[:3] == color]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return (min(xs), min(ys), max(xs), max(ys)) if points else None


def test_the_game_keeps_its_size_and_shapes_are_drawn_at_window_pixels(scaled):
    assert (graphics.get_width(), graphics.get_height()) == (120, 80)
    graphics.rectangle("fill", 10, 10, 5, 5)
    assert painted(scaled) == (20, 20, 29, 29)


def test_translate_lines_and_circles_scale_too(scaled):
    graphics.translate(5, 0)
    graphics.set_line_width(2)
    graphics.line(0, 40, 10, 40)
    x1, y1, x2, y2 = painted(scaled)
    assert (x1, x2) == (10, 30) and y2 - y1 + 1 >= 4  # grosor 2 del juego: 4 de la ventana
    scaled.fill((0, 0, 0))
    graphics.origin()
    graphics.circle("fill", 60, 40, 10)
    assert painted(scaled) == (100, 60, 139, 99)  # radio 10 del juego: diámetro 40


def test_images_are_enlarged_without_blurring(scaled, tmp_path):
    image = pygame.Surface((2, 2))
    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)]
    for color, spot in zip(colors, [(0, 0), (1, 0), (0, 1), (1, 1)]):
        image.set_at(spot, color)
    pygame.image.save(image, str(tmp_path / "cuatro.png"))
    sprite = graphics.new_sprite("cuatro.png")
    graphics.draw(sprite, 1, 1)
    block = {scaled.get_at((x, y))[:3] for x in range(2, 6) for y in range(2, 6)}
    assert block == set(colors)  # solo los colores originales: nada borroso
    assert scaled.get_at((2, 2))[:3] == scaled.get_at((3, 3))[:3] == colors[0]
    # Girada alrededor de su centro, queda centrada en el mismo punto del juego.
    scaled.fill((0, 0, 0))
    graphics.draw(sprite, 30, 30, angle=math.pi / 2, origin_x=1, origin_y=1)
    lit = [(x, y) for x in range(50, 70) for y in range(50, 70) if scaled.get_at((x, y))[:3] != (0, 0, 0)]
    assert min(p[0] for p in lit) == 58 and max(p[0] for p in lit) == 61


def test_text_is_drawn_with_the_font_at_window_size(scaled):
    font = graphics.new_font(size=20)
    graphics.set_font(font)
    width, _ = font.measure("Hola")
    graphics.print("Hola", 0, 0)
    x1, _, x2, _ = painted(scaled)
    # Ocupa el doble en la ventana (measure incluye un pequeño margen a los lados).
    assert 2 * width - 10 <= x2 - x1 + 1 <= 2 * width
    assert font._at(2).get_height() > 1.8 * font._at(1).get_height()  # fuente grande, no ampliada


def test_scissor_and_particles_follow_the_scale(scaled):
    graphics.set_scissor(0, 0, 10, 10)
    graphics.rectangle("fill", 0, 0, 120, 80)
    assert painted(scaled) == (0, 0, 19, 19)
    graphics.set_scissor()
    scaled.fill((0, 0, 0))
    sparks = graphics.new_particle_system(colors=[(1, 1, 1)], life=5, speed=0, size=4)
    sparks.emit(1, 50, 50)
    graphics.draw(sparks)
    assert painted(scaled) == (96, 96, 103, 103)


def test_set_scale_in_a_running_game(frames):
    seen = {}
    motion = pygame.event.Event(pygame.MOUSEMOTION, pos=(101, 51), rel=(0, 0), buttons=(0, 0, 0))
    click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(101, 51), button=1)

    def load():
        px.window.set_scale(2)
        seen["ventana"] = graphics.get_surface().get_size()
        seen["juego"] = (graphics.get_width(), graphics.get_height())
        seen["escala"] = px.window.get_scale()
        px.window.set_size(200, 100)
        seen["tamaño"] = graphics.get_surface().get_size()
        px.window.set_size(600, 400)  # al doble no cabría en 1024×768: vuelve a 1
        seen["grande"] = (graphics.get_surface().get_size(), px.window.get_scale())
        px.window.set_size(320, 240)
        px.window.set_scale(2)  # la escala bajó y no sube sola: se pide otra vez

    def mousepressed(x, y, button):
        seen["clic"] = (x, y)
        seen["posición"] = px.mouse.get_position()

    frames([[motion, click], []])
    px.run("Escala", 320, 240, game={"load": load, "mousepressed": mousepressed})
    assert seen == {"ventana": (640, 480), "juego": (320, 240), "escala": 2,
                    "tamaño": (400, 200), "grande": ((600, 400), 1),
                    "clic": (50, 25), "posición": (50, 25)}


def test_a_scale_that_does_not_fit_uses_the_largest_that_does(frames):
    # Sin pantalla, SDL dice que el escritorio mide 1024×768.
    seen = []

    def load():
        desktop = px.window.get_desktop_size()
        px.window.set_scale(3)  # 960×720 no cabe con su margen; 640×480 sí
        seen.append((desktop, px.window.get_scale()))
        with pytest.raises(ValueError, match="al menos 1"):
            px.window.set_scale(0)
        with pytest.raises(TypeError, match="entero"):
            px.window.set_scale(1.5)
        with pytest.raises(TypeError, match="entero"):
            px.window.set_scale(True)

    frames([[]])
    px.run("Escala", 320, 240, game={"load": load})
    desktop, scale = seen[0]
    expected = max(k for k in (1, 2, 3) if 320 * k <= desktop[0] and 240 * k <= desktop[1] * 0.9)
    assert scale == expected
    frames([[]])
    px.run("Otra", 320, 240, game={"load": lambda: seen.append(px.window.get_scale())})
    assert seen[1] == 1  # cada partida empieza sin escala
