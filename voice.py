"""Local dialogue with measured pauses and optional original sound accents."""

import hashlib
import math
import re
import tempfile
import wave
from dataclasses import replace
from pathlib import Path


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
            result_audio = synth(scene)
            if isinstance(result_audio, tuple):
                samples, phrases = result_audio
            else:
                samples = result_audio
                phrases = ((0.25, 0.25 + len(samples) / rate, scene.narration),)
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
            result.append(replace(scene, seconds=frames / fps, phrases=phrases))
            audio = np.zeros(frames * rate // fps)
            rms = np.sqrt(np.mean(samples.astype(float) ** 2))
            audio[lead : lead + len(samples)] = samples * (0.127 / max(0.025, rms))
            accents(audio[: len(audio) - round(scene.pause * rate)], rate, scene.cue)
            wav.writeframes((np.tanh(audio) * 30600).astype("<i2").tobytes())
    return result


def fingerprint(paths):
    digest = hashlib.sha256()
    for path in paths:
        with path.open("rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(chunk)
    return digest.hexdigest()


def spoken_form(text, pronunciations):
    """Expand only complete words and symbols. Preserve original display text."""
    if not pronunciations:
        return text
    if any(not name or not word.strip() for name, word in pronunciations.items()):
        raise ValueError("Empty pronunciation")
    pattern = "|".join(
        re.escape(key) for key in sorted(pronunciations, key=len, reverse=True)
    )
    return re.sub(
        r"(?<!\w)(?:" + pattern + r")(?!\w)", lambda m: pronunciations[m[0]], text
    )


def recorded(scenes, folder, dest, fps):
    """Bring your own voice. Offline conversion supports recordings at any rate."""
    import subprocess

    import numpy as np

    paths = iter(folder / f"{i:03}.wav" for i in range(1, len(scenes) + 1))

    def synth(scene):
        path = next(paths)
        if not path.is_file():
            raise FileNotFoundError(path)
        data = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-nostdin",
                "-i",
                str(path),
                "-f",
                "f32le",
                "-ar",
                "24000",
                "-ac",
                "1",
                "-",
            ]
        )
        return np.frombuffer(data, dtype="<f4")

    return mix(scenes, dest, fps, synth)


def speak(scenes, folder, dest, fps, pronunciations=None, stats=None):
    from importlib.metadata import version

    import numpy as np
    from kokoro_onnx import Kokoro

    files = (folder / "model.onnx", folder / "voices.bin")
    key = fingerprint(files + (Path(__file__),)) + version("kokoro-onnx")
    cache = dest.parent / ".speech"
    cache.mkdir(exist_ok=True)
    model = None
    misses = 0

    def line(scene, text):
        nonlocal model, misses
        if not scene.narration.strip():
            raise ValueError("Add narration for " + scene.title)
        speed = scene.speed or (1 if scene.speaker == "am_fenrir" else 0.92)
        words = spoken_form(text, pronunciations)
        signature = repr((key, scene.speaker, speed, words))
        path = cache / (hashlib.sha256(signature.encode()).hexdigest() + ".npy")
        if path.exists():
            try:
                samples = np.load(path, allow_pickle=False)
                if samples.ndim == 1 and samples.size and np.isfinite(samples).all():
                    return samples
            except (OSError, ValueError, EOFError):
                pass
        if model is None:
            model = Kokoro(*map(str, files))
        samples, rate = model.create(
            phonemes(model.tokenizer, words),
            is_phonemes=True,
            voice=scene.speaker,
            speed=speed,
            lang="en-us",
        )
        if rate != 24000:
            raise ValueError("Unexpected sample rate")
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            tmpfile = Path(tmp) / path.name
            np.save(tmpfile, samples, allow_pickle=False)
            tmpfile.replace(path)
        misses += 1
        return samples

    total = 0

    def synth(scene):
        nonlocal total
        chunks = []
        phrases = []
        cursor = 6000
        for part in scene.narration.split(" | "):
            if not part.strip():
                raise ValueError("Empty phrase in " + scene.title)
            if chunks:
                chunks.append(np.zeros(2880, dtype=np.float32))
                cursor += 2880
            samples = line(scene, part)
            total += 1
            phrases.append((cursor / 24000, (cursor + len(samples)) / 24000, part))
            chunks.append(samples)
            cursor += len(samples)
        return np.concatenate(chunks), tuple(phrases)

    result = mix(scenes, dest, fps, synth)
    if stats is not None:
        stats.update(speech_generated=misses, speech_reused=total - misses)
    print(f"Speech: {misses} generated, {total - misses} reused")
    return result
