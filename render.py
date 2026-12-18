"""One local build for the family movie, player, practice and compact review."""

import argparse
import importlib
import json
from pathlib import Path
from time import perf_counter

from PIL import Image

from audit import packet
from clips import assemble, drawing_version
from player import bundle, timeline, write_player

FPS = 24


def sheet(scenes, path):
    grid = Image.new("RGB", (1152, 216 * len(scenes)), "white")
    for row, scene in enumerate(scenes):
        for col, fraction in enumerate((0, 0.5, 0.99)):
            frame = scene.frame(scene.seconds * fraction)
            grid.paste(
                frame.resize((384, 216), Image.Resampling.LANCZOS),
                (384 * col, row * 216),
            )
    grid.save(path)


def movie(scenes, path, audio=None):
    """Compatibility entry for standalone, uncached exports."""
    assemble(scenes, path, audio, FPS, None, {})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", help="Module name inside lessons/")
    parser.add_argument(
        "--sheet", action="store_true", help="Only preview the storyboard"
    )
    narration = parser.add_mutually_exclusive_group()
    narration.add_argument(
        "--recordings", type=Path, help="Directory of 001.wav, 002.wav, etc."
    )
    narration.add_argument(
        "--voice", type=Path, help="Override local Kokoro model directory"
    )
    narration.add_argument("--silent", action="store_true", help="Omit narration")
    args = parser.parse_args()
    if not args.lesson.isidentifier():
        parser.error("Provide a lesson module name")
    start = perf_counter()
    story_path = Path("lessons") / (args.lesson + ".json")
    if story_path.is_file():
        from story import check, load

        module = load(story_path)
        check(module)
    else:
        module = importlib.import_module("lessons." + args.lesson)
    scenes = module.SCENES
    out = Path("out")
    out.mkdir(exist_ok=True)
    stats = {
        "scenes": len(scenes),
        "questions": sum(bool(s.pause) for s in scenes),
        "speech_generated": 0,
        "speech_reused": 0,
    }
    from film import prepare

    prepare(module, stats)
    prepared = perf_counter()
    audio = None
    name = args.lesson
    if args.recordings:
        from voice import recorded

        name += "-recorded"
        audio = out / (name + ".wav")
        scenes = recorded(scenes, args.recordings, audio, FPS)
    elif not args.silent and (not args.sheet or args.voice):
        from voice import speak

        folder = args.voice or out / "models"
        if (
            not (folder / "model.onnx").is_file()
            or not (folder / "voices.bin").is_file()
        ):
            parser.error(
                "Run python models.py to install local speech, or use --silent."
            )
        name += "-voiced"
        audio = out / (name + ".wav")
        scenes = speak(
            scenes, folder, audio, FPS, getattr(module, "PRONUNCIATIONS", None), stats
        )
    if args.sheet:
        sheet(scenes, out / (name + ".jpg"))
        return
    video = out / (name + ".mp4")
    voiced = perf_counter()
    assemble(scenes, video, audio, FPS, drawing_version(module, FPS), stats)
    rendered = perf_counter()
    practice = getattr(module, "PRACTICE", None)
    age = getattr(module, "AGE", None)
    from coaching import DEMOS

    write_player(
        scenes,
        video,
        FPS,
        practice,
        age,
        getattr(module, "COACHING", DEMOS.get(args.lesson)),
    )
    bundle(video)
    review = packet(scenes, video, FPS, voiced=audio is not None)
    from direction import notes
    from preflight import scan

    checks = notes(scenes, age) + scan(scenes)
    if checks:
        with (review / "checks.txt").open("a") as f:
            f.write("\n" + "\n".join(checks))
    stats.update(
        lesson=args.lesson,
        voiced=audio is not None,
        practice=bool(practice),
        runtime_seconds=round(timeline(scenes, FPS)[-1]["end"], 2),
        prepare_seconds=round(prepared - start, 2),
        voice_seconds=round(voiced - prepared, 2),
        render_seconds=round(rendered - voiced, 2),
        build_seconds=round(perf_counter() - start, 2),
        agent_calls=None,
        revision_rounds=None,
        codex_tokens=None,
        cost=None,
        age_profile=getattr(module, "AGE", None),
        input_tokens=None,
        cached_input_tokens=None,
        output_tokens=None,
        service_cost=None,
        reviewed=None,
    )
    report = review / "build.json"
    # Optional metering is supplied by the creating session. Do not infer cost.
    usage = out / (args.lesson + "-usage.json")
    if usage.exists():
        observed = json.loads(usage.read_text())
        for field in (
            "agent_calls",
            "revision_rounds",
            "codex_tokens",
            "cost",
            "input_tokens",
            "cached_input_tokens",
            "output_tokens",
            "service_cost",
        ):
            if field in observed:
                stats[field] = observed[field]
    from release import fingerprint

    stats["export_sha256"] = fingerprint(video)
    report.write_text(json.dumps(stats, indent=2) + "\n")
    print(
        f"Created {video} and player ZIP. Reused {stats['shots_reused']}/{len(scenes)} shots. See {report}."
    )


if __name__ == "__main__":
    main()
