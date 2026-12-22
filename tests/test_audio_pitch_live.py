# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Tono que cambia mientras suena un bucle (desde 0.13, D-077)."""

import time

import pytest

from pypex import audio

from .test_audio import during_run, save_wav


def looping(path, pitch):
    source = audio.new_source(path)
    source.set_looping(True)
    source.set_pitch(pitch)
    return source


def test_a_loop_with_pitch_plays_in_chunks_that_follow_the_pitch(frames, tmp_path):
    save_wav(tmp_path / "motor.wav", seconds=0.5)
    seen = {}

    def check():
        source = looping("motor.wav", 1.5)
        source.play()
        frequency, _, _ = audio.pygame.mixer.get_init()
        count = int(frequency * audio.CHUNK_SECONDS)
        seen["live"] = (source._live, source in audio._live, source.is_playing(), len(source._chunks))
        seen["queued"] = source._channel.get_queue() is source._chunks[1]
        seen["first"] = source._pos == pytest.approx(2 * count * 1.5 % (len(source._samples) // 2), abs=2)
        source.set_pitch(3)  # mientras suena: el próximo trozo ya va al triple
        before = source._pos
        source._next_chunk()
        frames_total = len(source._samples) // 2
        seen["faster"] = (source._pos - before) % frames_total == pytest.approx(count * 3 % frames_total, abs=2)
        source.set_volume(0.5)
        seen["volume"] = [round(chunk.get_volume(), 2) for chunk in source._chunks]
        seen["duration"] = source.get_duration()
        source.stop()
        seen["stopped"] = (source._live, source in audio._live, source.is_playing(), source._chunks)

    during_run(frames, tmp_path, check)
    assert seen["live"] == (True, True, True, 2) and seen["queued"] and seen["first"] and seen["faster"]
    assert seen["volume"] == [0.5, 0.5]
    assert seen["duration"] == pytest.approx(0.5 / 3, abs=0.01)
    assert seen["stopped"] == (False, False, False, [])


def test_it_keeps_sounding_without_gaps_while_the_pitch_changes(frames, tmp_path, monkeypatch):
    save_wav(tmp_path / "motor.wav", seconds=0.3)
    seen = {"silent": 0, "restarts": 0, "chunks": 0, "longest": 0.0}
    made = audio.Source._next_chunk

    def counted(self):
        seen["chunks"] += 1
        return made(self)

    monkeypatch.setattr(audio.Source, "_next_chunk", counted)

    def check():
        source = looping("motor.wav", 0.8)
        source.play()

        class Counting:  # cuenta las veces que _feed tiene que volver a arrancar el canal: un corte de verdad
            def __init__(self, channel):
                self.channel = channel

            def play(self, *args):
                seen["restarts"] += 1
                return self.channel.play(*args)

            def __getattr__(self, name):
                return getattr(self.channel, name)

        source._channel = Counting(source._channel)
        start = last = time.perf_counter()
        while time.perf_counter() - start < 0.5:  # medio segundo de verdad, como un juego a 60 FPS
            now = time.perf_counter()
            seen["longest"], last = max(seen["longest"], now - last), now
            source.set_pitch(0.8 + (now - start))
            audio._feed()
            for _ in range(2000):  # el hilo de sonido cambia de trozo en cualquier momento
                seen["silent"] += not source.is_playing()
            time.sleep(1 / 60)
        source.stop()

    during_run(frames, tmp_path, check)
    assert seen["chunks"] >= 6  # 0,5 s a trozos de 0,07 s
    assert seen["silent"] == 0, seen  # al cambiar de trozo el canal parece libre un instante
    # Solo un fotograma más largo que un trozo puede dejarlo sin sonido; que se
    # recupera lo comprueba la prueba siguiente.
    assert seen["restarts"] == 0 or seen["longest"] > audio.CHUNK_SECONDS, seen


def test_a_very_long_frame_is_recovered(frames, tmp_path):
    save_wav(tmp_path / "motor.wav", seconds=0.3)
    seen = {}

    def check():
        source = looping("motor.wav", 1.2)
        source.play()
        time.sleep(3 * audio.CHUNK_SECONDS)  # se acaban los dos trozos
        seen["silent"] = source._channel.get_busy()
        audio._feed()
        seen["back"] = source.is_playing()
        source.stop()

    during_run(frames, tmp_path, check)
    assert seen == {"silent": False, "back": True}


def test_other_sounds_play_as_before(frames, tmp_path):
    save_wav(tmp_path / "golpe.wav", seconds=0.3)
    seen = {}

    def check():
        shot = audio.new_source("golpe.wav")
        shot.set_pitch(2)
        shot.play()  # suelto: una copia con otro tono, sin trozos
        loop = looping("golpe.wav", 1)
        loop.play()  # bucle a tono normal: tampoco
        seen["before"] = (shot._live, loop._live, shot.is_playing(), loop.is_playing())
        loop.set_pitch(1.3)  # el primer tono distinto de 1 lo pasa a trozos
        seen["after"] = (loop._live, loop.is_playing())
        loop.set_looping(False)
        loop.play()  # ya no es un bucle: copia con su tono, como antes
        seen["single"] = (loop._live, loop.is_playing(), loop._sound is not loop._original)

    during_run(frames, tmp_path, check)
    assert seen == {"before": (False, False, True, True), "after": (True, True), "single": (False, True, True)}
    assert not audio._live  # al cerrar el juego no queda ninguno
