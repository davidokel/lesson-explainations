"""Render trusted lesson modules to a review sheet or phone-ready MP4."""

import argparse
import importlib
import math
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

from audit import packet
from player import bundle, write_player

FPS = 24


def sheet(scenes, path):
    grid = Image.new("RGB", (1152, 216 * len(scenes)), "white")
    for row, scene in enumerate(scenes):
        for col, fraction in enumerate([0, 0.5, 0.99]):
            image = scene.frame(scene.seconds * fraction)
            grid.paste(
                image.resize((384, 216), Image.Resampling.LANCZOS),
                (384 * col, row * 216),
            )
    grid.save(path)


def movie(scenes, path, audio=None):
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        dest = Path(tmp) / "output.mp4"
        args = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1280x720",
            "-r",
            str(FPS),
            "-i",
            "-",
        ]
        if audio:
            args += ["-i", str(audio), "-c:a", "aac", "-b:a", "96k", "-ar", "48000"]
        args += [
            "-c:v",
            "libx264",
            "-crf",
            "19",
            "-preset",
            "veryfast",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(dest),
        ]
        with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
            for scene in scenes:
                for frame in range(math.ceil(scene.seconds * FPS)):
                    proc.stdin.write(scene.frame(frame / FPS).tobytes())
        if proc.returncode:
            raise RuntimeError("Encoding failed")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-xerror", "-i", str(dest), "-f", "null", "-"],
            check=True,
        )
        dest.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", help="Module name inside lessons/")
    parser.add_argument(
        "--sheet", action="store_true", help="Draw the review sheet only"
    )
    narration = parser.add_mutually_exclusive_group()
    narration.add_argument(
        "--recordings", type=Path, help="Directory of 001.wav, 002.wav, etc."
    )
    narration.add_argument("--voice", type=Path, help="Local Kokoro model directory")
    args = parser.parse_args()
    if not args.lesson.isidentifier():
        parser.error("Give a lesson name, e.g. fractions")
    module = importlib.import_module("lessons." + args.lesson)
    scenes = module.SCENES
    out = Path("out")
    out.mkdir(exist_ok=True)
    audio = None
    name = args.lesson
    if args.recordings:
        from voice import recorded

        name += "-recorded"
        audio = out / (name + ".wav")
        scenes = recorded(scenes, args.recordings, audio, FPS)
    elif args.voice:
        from voice import speak

        name += "-voiced"
        audio = out / (name + ".wav")
        scenes = speak(
            scenes, args.voice, audio, FPS, getattr(module, "PRONUNCIATIONS", None)
        )
    sheet(scenes, out / (name + ".jpg"))
    if not args.sheet:
        movie(scenes, out / (name + ".mp4"), audio)
        write_player(scenes, out / (name + ".mp4"), FPS)
        bundle(out / (name + ".mp4"))
        packet(scenes, out / (name + ".mp4"), FPS, voiced=audio is not None)
    print(
        "Created",
        out / name,
        "(.jpg)" if args.sheet else "(.jpg, .mp4, .html and .zip)",
    )


if __name__ == "__main__":
    main()
