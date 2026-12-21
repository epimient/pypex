# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Las skills y el AGENTS.md de la plantilla solo nombran cosas que existen en el motor."""

import re
from pathlib import Path

import pytest

import pypex
from pypex import _mcp, cli

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "pypex" / "SKILL.md"


@pytest.mark.parametrize("path", [SKILL, ROOT / "src/pypex/plantilla/AGENTS.md", ROOT / "docs/ia.md"], ids=lambda p: p.name)
def test_every_name_exists(path):
    names = set(re.findall(r"\bpx((?:\.\w+)+)", path.read_text(encoding="utf-8")))
    assert names
    for name in names:
        value = pypex
        for part in name[1:].split("."):
            value = getattr(value, part)
    # ia.md promete que «partículas» encuentra el sistema de partículas.
    assert "px.graphics.new_particle_system(" in _mcp._search_api("partículas")


def test_the_example_of_the_skill_runs(tmp_path):
    code = re.search(r"```python\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.S)[1]
    (tmp_path / "main.py").write_text(code, encoding="utf-8")
    assert cli.main(["run", str(tmp_path), "--headless", "--frames", "3"]) == 0


def test_skills_have_the_header_agents_need():
    for path in (ROOT / "skills").glob("*/SKILL.md"):
        header = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", path.read_text(encoding="utf-8"))
        assert header and header[1] == path.parent.name and len(header[2]) <= 1024
