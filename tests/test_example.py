"""El ejemplo integrado debe ejecutarse de principio a fin."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "minimal" / "main.py"


def test_minimal_example_runs_headless_with_its_asset():
    environment = dict(os.environ)
    environment["SDL_VIDEODRIVER"] = "dummy"
    environment["SDL_AUDIODRIVER"] = "dummy"

    result = subprocess.run(
        [sys.executable, str(EXAMPLE), "--frames", "2"],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode == 0, result.stderr
