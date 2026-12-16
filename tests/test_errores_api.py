# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Regla de errores antes de congelar 1.0 (D-063): tipo malo → TypeError; valor fuera de rango → ValueError."""

import pytest

import pypex as px

# (llamada con un tipo malo, llamada con un valor del tipo bueno fuera de rango)
CASES = {
    "run": (lambda: px.run("t", 1.5, 100), lambda: px.run("t", 0, 100)),
    "window.set_size": (lambda: px.window.set_size("a", 10), lambda: px.window.set_size(0, 10)),
    "window.set_title": (lambda: px.window.set_title(3), lambda: px.window.set_title("")),
    "rectangle": (lambda: px.graphics.rectangle(3, 0, 0, 5, 5), lambda: px.graphics.rectangle("zz", 0, 0, 5, 5)),
    "printf align": (lambda: px.graphics.printf("a", 0, 0, 50, 3), lambda: px.graphics.printf("a", 0, 0, 50, "x")),
    "printf width": (lambda: px.graphics.printf("a", 0, 0, "50"), lambda: px.graphics.printf("a", 0, 0, 0)),
    "set_blend_mode": (lambda: px.graphics.set_blend_mode(3), lambda: px.graphics.set_blend_mode("x")),
    "tile_size": (lambda: px.tilemap.from_text("#", tile_size=1.5), lambda: px.tilemap.from_text("#", tile_size=0)),
    "gamepad botón": (lambda: px.gamepad.is_down(3), lambda: px.gamepad.is_down("zz")),
    "gamepad eje": (lambda: px.gamepad.get_axis(3), lambda: px.gamepad.get_axis("zz")),
    "gamepad número": (lambda: px.gamepad.is_down("a", 1.0), lambda: px.gamepad.is_down("a", 0)),
    "partículas limit": (lambda: px.graphics.new_particle_system(limit=2.5),
                         lambda: px.graphics.new_particle_system(limit=0)),
}


@pytest.mark.parametrize("name", CASES)
def test_wrong_type_is_type_error_and_out_of_range_is_value_error(name):
    bad_type, bad_value = CASES[name]
    seen = {}

    def load():
        for kind, call in (("tipo", bad_type), ("valor", bad_value)):
            try:
                call()
            except Exception as error:  # noqa: BLE001 - se compara la clase
                seen[kind] = type(error)
        px.quit()

    if name == "run":
        for kind, call in (("tipo", bad_type), ("valor", bad_value)):
            with pytest.raises(Exception) as info:
                call()
            seen[kind] = info.type
    else:
        px.run("errores", 80, 60, game={"load": load})
    assert seen == {"tipo": TypeError, "valor": ValueError}


def test_set_looping_only_takes_true_or_false(tmp_path):
    def load():
        source = px.audio.new_source(sound)
        with pytest.raises(TypeError):
            source.set_looping("x")
        source.set_looping(True)
        assert source.is_looping()
        px.quit()

    import wave
    sound = tmp_path / "s.wav"
    with wave.open(str(sound), "wb") as out:
        out.setnchannels(1), out.setsampwidth(2), out.setframerate(22050), out.writeframes(b"\0\0" * 100)
    px.run("bucle", 80, 60, game={"load": load}, root=tmp_path)
