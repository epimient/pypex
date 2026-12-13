# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""px.audio: carga, reproducción, bucle, volumen y modo silencioso."""

import struct
import wave
from pathlib import Path

import pygame
import pytest

import pypex as px
from pypex import audio


def save_wav(path: Path, seconds: float = 0.5, rate: int = 22050) -> None:
    """Escribe un WAV mono de silencio para las pruebas."""
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(rate)
        output.writeframes(struct.pack("<h", 0) * int(seconds * rate))


def during_run(frames, tmp_path, check):
    """Ejecuta ``check()`` dentro de load(), con la carpeta del juego en tmp_path."""
    frames([])
    px.run(game={"load": check}, root=tmp_path)


def test_source_plays_stops_and_reports_duration(frames, tmp_path):
    save_wav(tmp_path / "beep.wav", seconds=0.5)
    seen = {}

    def check():
        source = audio.new_source("beep.wav")
        seen["available"] = audio.is_available()
        seen["duration"] = source.get_duration()
        source.play()
        seen["playing"] = source.is_playing()
        source.pause()
        seen["paused"] = source.is_playing()
        source.play()  # reanuda
        seen["resumed"] = source.is_playing()
        source.stop()
        seen["stopped"] = source.is_playing()
        seen["path"] = source.path

    during_run(frames, tmp_path, check)
    assert seen == {
        "available": True,
        "duration": pytest.approx(0.5, abs=0.01),
        "playing": True,
        "paused": False,
        "resumed": True,
        "stopped": False,
        "path": (tmp_path / "beep.wav").resolve(),
    }


def test_volume_combines_source_and_master(frames, tmp_path):
    save_wav(tmp_path / "beep.wav")
    seen = {}

    def check():
        source = audio.new_source("beep.wav")
        source.set_volume(0.5)
        audio.set_volume(0.5)
        seen["real"] = source._sound.get_volume()
        seen["source"], seen["master"] = source.get_volume(), audio.get_volume()

    during_run(frames, tmp_path, check)
    assert seen["source"] == 0.5 and seen["master"] == 0.5
    assert seen["real"] == pytest.approx(0.25, abs=0.01)


def test_looping_and_stop_all(frames, tmp_path):
    save_wav(tmp_path / "music.wav")
    seen = {}

    def check():
        music = audio.new_source("music.wav")
        music.set_looping(True)
        music.play()
        seen["looping"] = music.is_looping()
        audio.stop()
        seen["after_stop"] = music.is_playing()

    during_run(frames, tmp_path, check)
    assert seen == {"looping": True, "after_stop": False}


def test_bad_volume_and_missing_file(frames, tmp_path):
    save_wav(tmp_path / "beep.wav")
    errors = []

    def check():
        source = audio.new_source("beep.wav")
        for call in (lambda: source.set_volume(2), lambda: audio.set_volume(-1),
                     lambda: source.set_volume("alto"), lambda: audio.new_source("nada.wav")):
            try:
                call()
            except Exception as error:  # noqa: BLE001 - se comprueba el tipo abajo
                errors.append((type(error).__name__, str(error)))

    during_run(frames, tmp_path, check)
    assert [kind for kind, _ in errors] == ["ValueError", "ValueError", "TypeError", "FileNotFoundError"]
    assert "nada.wav" in errors[-1][1] and str(tmp_path) in errors[-1][1]


def test_silent_mode_without_audio_device(frames, tmp_path, monkeypatch):
    """Sin mezclador el juego no falla: los sonidos simplemente no suenan."""
    save_wav(tmp_path / "beep.wav")
    monkeypatch.setattr(pygame.mixer, "get_init", lambda: None)
    seen = {}

    def check():
        source = audio.new_source("beep.wav")
        source.set_looping(True)
        source.play()
        source.set_volume(0.3)
        seen.update(available=audio.is_available(), playing=source.is_playing(),
                    duration=source.get_duration())

    during_run(frames, tmp_path, check)
    assert seen == {"available": False, "playing": False, "duration": 0.0}


def test_audio_only_works_while_the_game_runs(tmp_path):
    with pytest.raises(RuntimeError, match="load"):
        audio.new_source(tmp_path / "x.wav")
    assert audio.is_available() is False


def test_sounds_stop_when_the_game_ends(frames, tmp_path):
    save_wav(tmp_path / "beep.wav", seconds=2)
    kept = []
    during_run(frames, tmp_path, lambda: (kept.append(audio.new_source("beep.wav")), kept[0].play()))
    assert kept[0].is_playing() is False


def test_sources_kept_after_the_game_ends_are_silent(frames, tmp_path):
    """Un juego puede seguir llamando a play() en sus funciones tras run."""
    save_wav(tmp_path / "beep.wav")
    kept = []
    during_run(frames, tmp_path, lambda: kept.append(audio.new_source("beep.wav")))
    kept[0].play()
    kept[0].stop()
    kept[0].set_volume(0.5)
    assert kept[0].is_playing() is False and kept[0].get_duration() == 0.0
