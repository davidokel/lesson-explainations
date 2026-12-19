"""Build narration and the frame clock for the web and film from one script."""

import json
import subprocess
from pathlib import Path
from motion import Scene
from voice import speak
from companion import captions


def compile_audio(source, destdir):
    slug = source.stem
    turns, indices = [], []
    for i, block in enumerate(source.read_text().strip().split("\n\n")):
        title, *lines = block.splitlines()
        for line in lines:
            indices.append(i)
            turns.append(
                Scene(
                    title,
                    0,
                    None,
                    narration=line.lstrip("?"),
                    speaker="am_fenrir" if line.startswith("?") else "af_heart",
                    cue="theme" if len(turns) == 0 else "",
                )
            )
    wav = Path("out") / (slug + ".wav")
    speech = speak(turns, Path("out/models"), wav, 24)
    dest = destdir / slug
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(wav),
            "-c:a",
            "aac",
            "-b:a",
            "96k",
            str(dest.with_suffix(".m4a")),
        ],
        check=True,
    )
    clock, timeline = 0, []
    for i, turn in zip(indices, speech):
        if i == len(timeline):
            timeline.append(dict(title=turn.title, start=clock, phrases=[]))
        timeline[i]["phrases"].extend(
            [[round(a + clock, 3), round(b + clock, 3), s] for a, b, s in turn.phrases]
        )
        clock += turn.seconds
        timeline[i]["end"] = clock
    dest.with_suffix(".vtt").write_text(captions(timeline))
    (destdir / (slug + ".clock.json")).write_text(
        json.dumps(timeline, ensure_ascii=False)
    )
    print(slug, clock, flush=True)


PUBLIC = ("earthquake", "volcanism", "selection")


def build(private=False, package_only=False):
    """Personal lessons always read from and write to out/field."""
    import re
    import hashlib
    from zipfile import ZipFile, ZIP_DEFLATED
    from guided import validate

    docs = Path("docs")
    src = Path("out/field" if private else "courses/field")
    dest = src if private else docs
    data = json.loads((src / "path.json").read_text())
    notes = json.loads((src / "teaching.json").read_text())
    for name, lesson in data.items():
        if not re.fullmatch(r"[a-z][a-z0-9_-]*", name) or (
            not private and name not in PUBLIC
        ):
            raise ValueError("Use --private for unpublished material")
        if not package_only:
            compile_audio(src / (name + ".txt"), dest)
        lesson.update(notes[name])
        clock = dest / (name + ".clock.json")
        if not lesson["source"].startswith("https://") or not lesson["stage"]:
            raise ValueError("Include the verified curriculum link and stage")
        steps = lesson["steps"] = json.loads(clock.read_text())
        if not len(lesson["look"]) == len(steps) == len(lesson["controls"]):
            raise ValueError("Missing scene direction")
        for q in lesson["checks"]:
            if not 0 <= q["after"] < len(steps) - 1:
                raise ValueError("Leave a final synthesis after the last check")
            q["at"] = steps[q["after"]]["end"]
            if len(q["retry"]) != 4 or q["retry"][-1] not in (0, 1):
                raise ValueError("Missing transfer check")
        validate(lesson["checks"], steps[-1]["end"])
        if lesson.get("next") and data[lesson["next"]]["previous"] != name:
            raise ValueError("Broken handover")
        lesson["revision"] = hashlib.sha256(json.dumps(lesson).encode()).hexdigest()[
            :12
        ]
        css = (docs / "field.css").read_text()
        shared = (docs / "guided.js").read_text().split("function guidedLesson")[0]
        inline = (
            shared
            + "\nconst fieldData="
            + json.dumps({name: lesson}).replace("<", "\\u003c")
            + ";\n"
        )
        for asset in [name, "field"] + (["mothlab"] if lesson.get("lab") else []):
            inline += (
                (dest if asset == name else docs) / (asset + ".js")
            ).read_text() + ";\n"
        html = f"""<!doctype html><html lang="en-IE"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>*{{box-sizing:border-box}}body{{margin:16px;background:#f8f7f1}}main{{max-width:1100px;margin:auto}}{css}</style>
<main></main><script>{inline}
fieldLesson(document.querySelector('main'),'{name}',true);
</script></html>"""
        with ZipFile(dest / (name + ".zip"), "w", compression=ZIP_DEFLATED) as pack:
            pack.writestr(name + ".html", html)
            pack.write(dest / (name + ".m4a"), name + ".m4a")
    (dest / "field-data.js").write_text(
        "const fieldData=" + json.dumps(data, ensure_ascii=False) + ";\n"
    )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private", action="store_true")
    parser.add_argument("--package-only", action="store_true")
    args = parser.parse_args()
    build(args.private, args.package_only)
