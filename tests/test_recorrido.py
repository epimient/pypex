# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Recorrido de referencia de 0.4 (P04-10): la primera media hora con PyPex.

Los siete pasos de la sección 3 de docs/diseno-herramientas.md, en una carpeta
temporal y sin pantalla. La versión con ventana real es manual.
"""

import sys

from pypex import cli, core



def setup_function():
    core._options = core._Options()


def teardown_function():
    core._options = core._Options()


def test_the_first_half_hour(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)

    # 1. ¿Está todo instalado?
    assert cli.main(["doctor"]) == 0
    assert "[error]" not in capsys.readouterr().out

    # 2. Crea la carpeta con un juego mínimo que funciona.
    assert cli.main(["new", "mi_juego"]) == 0
    assert "pypex run mi_juego" in capsys.readouterr().out
    main = tmp_path / "mi_juego" / "main.py"
    original = main.read_text(encoding="utf-8")

    # 3. Lo ejecuta.
    assert cli.main(["run", "mi_juego", "--headless", "--frames", "30"]) == 0
    assert capsys.readouterr().err == ""

    # 4. Edita main.py y se equivoca: cada error da un mensaje claro con su línea.
    mistakes = [
        (("def update(dt):", "def updte(dt):"), 0,
         "mi_juego/main.py, línea 22: la función updte se parece a update"),
        (("def update(dt):", "def update():"), 1,
         "update debe recibir dt (escribe def update(dt):); tu juego la define como "
         "update() en mi_juego/main.py, línea 22"),
        (("assets/player.png", "assets/playr.png"), 1,
         "¿Quisiste decir 'assets/player.png'?"),
        (('px.run("Mi juego", WIDTH, HEIGHT)', ""), 1,
         "terminó sin llamar a px.run()"),
    ]
    for (old, new), code, message in mistakes:
        main.write_text(original.replace(old, new), encoding="utf-8")
        assert cli.main(["run", "mi_juego", "--headless", "--frames", "5"]) == code
        assert message in capsys.readouterr().err
    if sys.version_info >= (3, 11):
        main.write_text(original.replace("assets/player.png", "assets/playr.png"))
        cli.main(["run", "mi_juego", "--headless", "--frames", "5"])
        assert "En tu juego: mi_juego/main.py, línea 17, en load()" in capsys.readouterr().err
    main.write_text(original, encoding="utf-8")

    # 5. --watch: cubierto por test_cli.test_watch_restarts_once_per_save_and_survives_errors.

    # 6. ¿Por qué va lento?
    assert cli.main(["run", "mi_juego", "--headless", "--frames", "30", "--stats"]) == 0
    assert cli.main(["run", "mi_juego", "--headless", "--frames", "30", "--profile"]) == 0
    assert "mi_juego/main.py:" in capsys.readouterr().out

    # 7. Antes de enseñarlo: revisa el proyecto entero.
    assert cli.main(["doctor", "mi_juego"]) == 0
    project = capsys.readouterr().out.split("\nProyecto ", 1)[1]
    assert "[aviso]" not in project and "[error]" not in project
    main.write_text(original.replace("assets/player.png", "assets/playr.png"))
    assert cli.main(["doctor", "mi_juego"]) == 1
    assert "¿Quisiste decir 'assets/player.png'?" in capsys.readouterr().out
