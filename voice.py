"""Optional local speech. Keep every thinking pause clear of narration."""

import math
import wave
from dataclasses import replace

import numpy as np
from kokoro_onnx import Kokoro


def speak(scenes, folder, dest, fps):
    model = Kokoro(str(folder / "model.onnx"), str(folder / "voices.bin"))
    result = []
    with wave.open(str(dest), "wb") as wav:
        wav.setparams((1, 2, 24000, 0, "NONE", ""))
        for scene in scenes:
            if not scene.narration:
                raise ValueError("Add narration for " + scene.title)
            samples, rate = model.create(
                scene.narration, voice="af_heart", speed=0.92, lang="en-us"
            )
            if rate != 24000 or not samples.size:
                raise ValueError("Unexpected audio")
            lead = rate // 4
            duration = max(
                scene.seconds, (lead + len(samples)) / rate + 1.6 + scene.pause
            )
            frames = math.ceil(duration * fps)
            result.append(replace(scene, seconds=frames / fps))
            pcm = np.clip(samples * 30000, -32767, 32767).astype("<i2")
            wav.writeframes(
                bytes(lead * 2)
                + pcm.tobytes()
                + bytes((frames * rate // fps - lead - len(samples)) * 2)
            )
    return result
