"""Local dialogue with measured pauses and optional original sound accents."""

import hashlib
import math
import re
import tempfile
import wave
from dataclasses import replace
from pathlib import Path

from dialogue import plain


# mood: (pace factor, blend weight, partner). Partners were chosen by measuring
# pitch movement on a test line: af_sarah and am_puck vary most, af_nicole and
# am_michael are softest. Blends stay below half so each voice keeps its identity.
MOOD_STYLE = {
    "excited": (1.07, 0.5, "lively"),
    "surprised": (1.03, 0.45, "lively"),
    "curious": (0.97, 0.3, "lively"),
    "warm": (0.93, 0.25, "soft"),
    "calm": (0.9, 0.2, "soft"),
    "serious": (0.9, 0.0, None),
}
# Kokoro's default pace drags for a lively explanation; about 1.1x keeps it
# natural. The teacher stays a touch slower than the learner.
BASE_SPEED = {"af_heart": 1.02, "am_fenrir": 1.1}
PARTNERS = {
    "af_heart": {"lively": "af_sarah", "soft": "af_nicole"},
    "am_fenrir": {"lively": "am_puck", "soft": "am_michael"},
}


def delivery(text, speaker):
    """Split an optional {mood} tag from a phrase. Unmarked lines get gentle defaults:
    an exclamation sounds excited and a learner's question sounds curious."""
    from dialogue import MOODS, TAG

    match = re.match(r"\s*\{(\w+)\}\s*", text)
    if match and match[1] not in MOODS:
        raise ValueError(f"Unknown mood {{{match[1]}}}. Use one of: " + ", ".join(MOODS))
    words = TAG.sub("", text).strip()
    mood = match[1] if match else None
    if mood is None and words.endswith("!"):
        mood = "excited"
    if mood is None and words.endswith("?") and speaker == "am_fenrir":
        mood = "curious"
    return mood, words


def gap(text):
    """Breathe like a speaker: longer after questions and sentences than commas."""
    end = text.rstrip()[-1:]
    return {"?": 0.36, "!": 0.30, ".": 0.26, ":": 0.22, ";": 0.2}.get(end, 0.14)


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
            from lipsync import track

            voice = np.zeros(frames * rate // fps, dtype=np.float32)
            voice[lead : lead + len(samples)] = samples
            mouths = (fps, track(voice, rate, fps))
            result.append(replace(scene, seconds=frames / fps, phrases=phrases, mouths=mouths))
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
        mood, text = delivery(text, scene.speaker)
        pace, weight, kind = MOOD_STYLE.get(mood, (1, 0, None))
        partner = PARTNERS.get(scene.speaker, {}).get(kind) if weight else None
        speed = (scene.speed or BASE_SPEED.get(scene.speaker, 1.1)) * pace
        words = spoken_form(text, pronunciations)
        signature = repr((key, scene.speaker, partner, weight, round(speed, 4), words))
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
        voice = scene.speaker
        if partner:
            voice = (1 - weight) * model.get_voice_style(scene.speaker) + weight * model.get_voice_style(partner)
        samples, rate = model.create(
            phonemes(model.tokenizer, words),
            is_phonemes=True,
            voice=voice,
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
        previous = None
        for part in scene.narration.split(" | "):
            if not part.strip():
                raise ValueError("Empty phrase in " + scene.title)
            if previous is not None:
                silence = round(gap(plain(previous)) * 24000)
                chunks.append(np.zeros(silence, dtype=np.float32))
                cursor += silence
            samples = line(scene, part)
            total += 1
            phrases.append((cursor / 24000, (cursor + len(samples)) / 24000, plain(part)))
            previous = part
            chunks.append(samples)
            cursor += len(samples)
        return np.concatenate(chunks), tuple(phrases)

    result = mix(scenes, dest, fps, synth)
    if stats is not None:
        stats.update(speech_generated=misses, speech_reused=total - misses)
    print(f"Speech: {misses} generated, {total - misses} reused")
    return result
