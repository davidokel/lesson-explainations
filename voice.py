"""Local dialogue with measured pauses and optional original sound accents."""

import math
import re
import wave
from dataclasses import replace


def phonemes(tokenizer, text):
    """[[A]] is the name of a letter. Unmarked articles keep normal prosody."""
    parts = re.split(r"\[\[([A-Z])\]\]", text)
    return " ".join(
        "ˈeɪ" if i % 2 and part == "A" else tokenizer.phonemize(part.strip(), "en-us")
        for i, part in enumerate(parts)
        if part.strip()
    )


def accents(audio, rate, cue):
    """Light marimba motifs. Never play over a learner's thinking time."""
    import numpy as np

    melodies = {
        "theme": [330, 415, 494, 740, 659, 494],
        "resolve": [523, 659, 784, 1047],
        "pop": [610, 915],
    }
    if not cue:
        return
    for j, hz in enumerate(melodies[cue]):
        start = int(rate * 0.14 * j)
        span = audio[start : start + int(rate * 0.42)]
        u = np.arange(len(span)) / rate
        theta = 2 * np.pi * u * hz
        span += (
            0.047
            * np.minimum(1, u * 160)
            * np.exp(-11 * u)
            * (np.sin(theta) + 0.24 * np.sin(2.01 * theta))
        )


def mix(scenes, dest, fps, synth):
    import numpy as np

    result = []
    rate = 24000
    with wave.open(str(dest), "wb") as wav:
        wav.setparams((1, 2, rate, 0, "NONE", ""))
        for scene in scenes:
            samples = synth(scene)
            if not samples.size:
                raise ValueError("Empty audio")
            lead = rate // 4
            spoken = (lead + len(samples)) / rate
            duration = (
                spoken + 0.25 + scene.pause
                if scene.pause
                else max(scene.seconds, spoken + 0.75)
            )
            frames = math.ceil(duration * fps)
            result.append(replace(scene, seconds=frames / fps))
            audio = np.zeros(frames * rate // fps)
            rms = np.sqrt(np.mean(samples.astype(float) ** 2))
            audio[lead : lead + len(samples)] = samples * (0.127 / max(0.025, rms))
            accents(audio[: len(audio) - round(scene.pause * rate)], rate, scene.cue)
            wav.writeframes((np.tanh(audio) * 30600).astype("<i2").tobytes())
    return result


def speak(scenes, folder, dest, fps):
    from kokoro_onnx import Kokoro

    model = Kokoro(str(folder / "model.onnx"), str(folder / "voices.bin"))

    def synth(scene):
        if not scene.narration:
            raise ValueError("Add narration for " + scene.title)
        samples, rate = model.create(
            phonemes(model.tokenizer, scene.narration),
            is_phonemes=True,
            voice=scene.speaker,
            speed=1 if scene.speaker == "am_fenrir" else 0.92,
            lang="en-us",
        )
        if rate != 24000:
            raise ValueError("Unexpected sample rate")
        return samples

    return mix(scenes, dest, fps, synth)
