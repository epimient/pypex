# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Física con pymunk (fase 1, desde 0.8): el ejemplo funciona y se exporta.

Solo corre con el extra ``pypex-engine[physics]`` instalado.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

pymunk = pytest.importorskip("pymunk")


def test_physics_example_runs_without_a_screen():
    example = Path(__file__).resolve().parents[1] / "examples" / "fisica"
    result = subprocess.run(
        [sys.executable, "-m", "pypex", "run", "--headless", "--frames", "240", str(example)],
        capture_output=True, text=True, timeout=60,
        env={**os.environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"},
    )
    assert result.returncode == 0, result.stderr


def test_a_ball_falls_and_rests_on_the_floor_in_pixels():
    """Lo que dice la guía: píxeles, y hacia abajo es y positiva."""
    space = pymunk.Space()
    space.gravity = (0, 900)
    space.add(pymunk.Segment(space.static_body, (0, 400), (640, 400), 4))
    ball = pymunk.Body()
    ball.position = (320, 100)
    shape = pymunk.Circle(ball, 20)
    shape.density = 1
    space.add(ball, shape)
    for _ in range(240):
        space.step(1 / 120)
    assert ball.position.y == pytest.approx(400 - 4 - 20, abs=1.5)
