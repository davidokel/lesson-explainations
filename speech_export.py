"""Optional external voice import. No request or charge without explicit opt-in."""

import argparse
import hashlib
import importlib
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.request import Request, urlopen

from dialogue import LEARNER, plain
from voice import spoken_form


def payload(scene, lexicon, accent):
    learner = scene.speaker == LEARNER
    role = (
        "Curious pupil speaking naturally"
        if learner
        else "Warm teacher explaining one step at a time"
    )
    text = re.sub(r"\[\[([A-Z])\]\]", r"letter \1", plain(scene.narration).replace(" | ", " "))
    return {
        "model": "gpt-4o-mini-tts",
        "voice": "ash" if learner else "coral",
        "input": spoken_form(text, lexicon),
        "instructions": f"{role}. Use clear {accent} English. Pause briefly at questions.",
        "response_format": "wav",
        "speed": scene.speed or 1.0,
    }


def export(module, folder, accent, authorised):
    items = [
        payload(s, getattr(module, "PRONUNCIATIONS", None), accent)
        for s in module.SCENES
    ]
    print(f"{len(items)} turns, {sum(len(d['input']) for d in items)} characters")
    if not authorised:
        print("Preview only. No requests sent.")
        return
    token = os.environ["OPENAI_API_KEY"]
    folder.mkdir(parents=True, exist_ok=True)
    for index, data in enumerate(items, 1):
        body = json.dumps(data).encode()
        key = hashlib.sha256(body).hexdigest()
        target = folder / f"{index:03}.wav"
        marker = target.with_suffix(".sha256")
        if target.exists() and marker.exists() and marker.read_text() == key:
            continue
        request = Request(
            "https://api.openai.com/v1/audio/speech",
            data=body,
            headers={
                "Authorization": "Bearer " + token,
                "Content-Type": "application/json",
            },
        )
        with urlopen(request, timeout=120) as response:
            audio = response.read()
        if audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
            raise ValueError(f"Unexpected audio for turn {index}")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-xerror", "-i", "pipe:0", "-f", "null", "-"],
            input=audio,
            check=True,
        )
        target.write_bytes(audio)
        marker.write_text(key)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("lesson")
    cli.add_argument("--accent", choices=["Irish", "British", "US"], default="Irish")
    cli.add_argument(
        "--send-and-bill",
        action="store_true",
        help="Send spoken text and voice instructions to OpenAI using a paid API key",
    )
    args = cli.parse_args()
    if not args.lesson.isidentifier():
        cli.error("Use a module name")
    export(
        importlib.import_module("lessons." + args.lesson),
        Path("out") / (args.lesson + "-speech"),
        args.accent,
        args.send_and_bill,
    )
