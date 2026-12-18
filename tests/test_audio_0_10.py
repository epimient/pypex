# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""px.audio desde 0.10 (D-069): música en streaming, paneo y tono."""

import pygame
import pytest

import pypex as px
from pypex import audio

from .test_audio import during_run, save_wav


def test_pitch_changes_the_length_like_a_tape(frames, tmp_path):
    save_wav(tmp_path / "beep.wav", seconds=0.4)
    seen = {}

    def check():
        source = audio.new_source("beep.wav")
        normal = source.get_duration()
        source.set_pitch(2)
        seen["high"] = source.get_duration() / normal
        source.set_pitch(0.5)
        seen["low"] = source.get_duration() / normal
        source.play()
        seen["playing"] = source.is_playing()
        source.stop()
        source.set_pitch(1)
        seen["back"] = source.get_duration() == normal and source.get_pitch() == 1
        for i in range(12):  # solo se guardan los últimos 8 tonos
            source.set_pitch(1.1 + i / 100)
        seen["cached"] = len(source._pitched)

    during_run(frames, tmp_path, check)
    assert seen["high"] == pytest.approx(0.5, abs=0.01)
    assert seen["low"] == pytest.approx(2.0, abs=0.01)
    assert seen["playing"] and seen["back"] and seen["cached"] == audio.PITCH_CACHE


class Channel:
    def __init__(self):
        self.volumes = []

    def set_volume(self, left, right=None):
        self.volumes.append((left, right))


def test_pan_sends_the_sound_to_one_side(frames, tmp_path):
    save_wav(tmp_path / "beep.wav")
    seen = {}

    def check():
        source = audio.new_source("beep.wav")
        source.play()
        source._channel = channel = Channel()  # para ver qué recibe el canal
        source.set_pan(-1)
        source.set_pan(0.5)
        source.set_pan(0)
        seen["volumes"] = channel.volumes
        seen["pan"] = source.get_pan()

    during_run(frames, tmp_path, check)
    assert seen["volumes"] == [(1.0, 0.0), (0.5, 1.0), (1.0, 1.0)]
    assert seen["pan"] == 0


def test_a_stream_plays_with_mixer_music_and_only_one_at_a_time(frames, tmp_path):
    save_wav(tmp_path / "one.wav", seconds=1.0)
    save_wav(tmp_path / "two.wav", seconds=1.0)
    seen = {}

    def check():
        one = audio.new_source("one.wav", "stream")
        two = audio.new_source("two.wav", kind="stream")
        seen["kind"] = one.kind
        one.set_looping(True)
        one.play()
        seen["one"] = one.is_playing()
        one.pause()
        seen["paused"] = one.is_playing()
        one.play()
        two.play()  # la segunda música para la primera
        seen["after"] = (one.is_playing(), two.is_playing())
        seen["duration"] = two.get_duration()
        two.set_volume(0.5)
        seen["volume"] = pygame.mixer.music.get_volume()
        audio.stop()
        seen["stopped"] = two.is_playing()

    during_run(frames, tmp_path, check)
    assert seen["kind"] == "stream" and seen["one"] and not seen["paused"]
    assert seen["after"] == (False, True)
    assert seen["duration"] == pytest.approx(1.0, abs=0.05)
    assert seen["volume"] == pytest.approx(0.5, abs=0.01)
    assert not seen["stopped"]


def test_bad_kinds_pans_and_pitches(frames, tmp_path):
    save_wav(tmp_path / "beep.wav")
    errors = []

    def check():
        source = audio.new_source("beep.wav")
        music = audio.new_source("beep.wav", "stream")
        for call, error in ((lambda: audio.new_source("beep.wav", "music"), ValueError),
                            (lambda: audio.new_source("beep.wav", 1), TypeError),
                            (lambda: source.set_pan(2), ValueError),
                            (lambda: source.set_pan("left"), TypeError),
                            (lambda: source.set_pitch(0.1), ValueError),
                            (lambda: source.set_pitch(None), TypeError),
                            (lambda: music.set_pan(0.5), ValueError),
                            (lambda: music.set_pitch(2), ValueError)):
            with pytest.raises(error):
                call()
            errors.append(error)

    during_run(frames, tmp_path, check)
    assert len(errors) == 8


def test_streams_pans_and_pitches_are_silent_without_audio(frames, tmp_path, monkeypatch):
    save_wav(tmp_path / "beep.wav")
    monkeypatch.setattr(pygame.mixer, "get_init", lambda: None)
    seen = {}

    def check():
        music = audio.new_source("beep.wav", "stream")
        music.play()
        effect = audio.new_source("beep.wav")
        effect.set_pitch(2)
        effect.set_pan(-1)
        effect.play()
        seen["state"] = (music.is_playing(), music.get_duration(), effect.is_playing(), effect.get_pitch())

    during_run(frames, tmp_path, check)
    assert seen["state"] == (False, 0.0, False, 2.0)


def test_the_new_arguments_are_in_the_public_api():
    assert px.audio.new_source.__defaults__ == ("static",)
    assert audio.KINDS == ("static", "stream")
