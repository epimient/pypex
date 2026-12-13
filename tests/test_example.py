# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""El ejemplo mínimo debe ejecutarse de principio a fin con su recurso."""

import importlib.util
from pathlib import Path

import pypex as px

from .conftest import key

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "minimal" / "main.py"


def test_minimal_example_moves_and_quits_with_escape(frames):
    spec = importlib.util.spec_from_file_location("minimal_example", EXAMPLE)
    example = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(example)  # el guardia __main__ evita que se ejecute

    frames([[key("right")], [], [key("escape")], [], []], dt=0.1)
    px.run(game=example)

    assert example.x > 120
