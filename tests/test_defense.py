"""Fortín (en construcción): botones, colocar y vender torres sin cerrar el camino."""

from pathlib import Path

import pygame
import pytest

import pypex as px
from games.defense import main as fortin
from pypex import tilemap

MAPS = Path(__file__).resolve().parents[1] / "games" / "defense" / "maps"


def click(x, y, button=1):
    return [
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(x, y), button=button),
        pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(x, y), button=button),
    ]


def center(col, row):
    return col * 32 + 16, row * 32 + 16


def run_with(frames, events):
    frames(events)
    px.run(game=fortin)
    return fortin


@pytest.mark.parametrize("path", sorted(MAPS.glob("*.txt")), ids=lambda p: p.name)
def test_maps_follow_the_design(path):
    """Sección 4: 20×13, al menos una S, un C y camino de cada S al castillo."""
    level = tilemap.from_text(path.read_text())
    assert (level.width, level.height) == (20, 13)
    assert set(str(level)) <= set(".#~SC\n")
    castle = level.find("C")
    assert len(castle) == 1 and level.find("S")
    for exit_ in level.find("S"):
        assert level.find_path(exit_, castle[0], solid=fortin.BLOCKED) is not None


def test_title_button_starts_and_quit_button_quits(frames):
    game = run_with(frames, [click(320, 272)])
    assert game.state == "build"
    run_with(frames, [click(320, 328)])  # «Salir»: run termina por px.quit()


def test_button_acts_only_when_released_inside(frames):
    away = [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(320, 272), button=1),
            pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(10, 10), button=1)]
    game = run_with(frames, [away])
    assert game.state == "title"


def test_place_sell_and_gold(frames):
    game = run_with(frames, [click(320, 272), click(*center(8, 5)), click(*center(8, 5), button=3)])
    assert game.towers == {} and game.gold == 60 - 20 + 10
    assert game.message.startswith("Ballesta vendida")


def test_cannot_close_the_path_or_build_on_rock(frames):
    game = run_with(frames, [click(320, 272), click(*center(18, 5)), click(*center(0, 0))])
    assert game.towers == {}
    assert game.level.get(18, 5) == "."
    assert game.message == "Solo se construye sobre la hierba."
    assert game.why_not(18, 5) == "Bloquearía el camino."


def test_no_gold_and_tower_buttons(frames):
    events = [click(320, 272), click(*center(3, 3)), click(*center(4, 3)), click(*center(5, 3)), click(*center(6, 3))]
    game = run_with(frames, events)
    assert len(game.towers) == 3 and game.gold == 0
    assert game.why_not(7, 3) == "No hay oro suficiente."
    bombarda = game.panel_buttons[1]
    assert not bombarda["enabled"]()


def test_keys_choose_towers_and_escape_pauses(frames):
    escape = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)]
    two = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_2)]
    game = run_with(frames, [click(320, 272), two, escape])
    assert game.chosen == "bombarda" and game.state == "pause"
