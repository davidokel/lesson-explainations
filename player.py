"""An offline companion to the MP4. Never send a learner's responses anywhere."""

from companion import captions, printable, transcript
import html
import json
import math
import re
from pathlib import Path
from zipfile import ZipFile


def timeline(scenes, fps):
    frame = 0
    result = []
    for scene in scenes:
        start = frame / fps
        frame += math.ceil(scene.seconds * fps)
        end = frame / fps
        result.append(
            {
                "start": start,
                "end": end,
                "stop": end - scene.pause if scene.pause else None,
                "title": scene.title,
                "hint": scene.hint.partition(" || ")[0],
                "followup": scene.hint.partition(" || ")[2],
                "speaker": "Learner" if scene.speaker == "am_fenrir" else "Teacher",
                "phrases": [
                    [
                        start + a,
                        start + b,
                        re.sub(r"\[\[([A-Z])\]\]", r"\1", line).replace(" | ", " "),
                    ]
                    for a, b, line in scene.phrases
                ],
            }
        )
    return result


def write_player(scenes, video, fps, practice=None, age=None, coaching=()):
    from direction import AGES, theme
    from coaching import panel

    data = timeline(scenes, fps)
    if any(item["phrases"] for item in data):
        video.with_suffix(".vtt").write_text(captions(data))
    steps = json.dumps(data).replace("<", "\\u003c")
    template = Path(__file__).with_name("player.html").read_text()
    if age:
        template = template.replace("</style>", "</style>" + theme(age), 1).replace(
            "Try explaining your answer out loud.", AGES[age][2]
        )
    video.with_suffix(".html").write_text(
        template.replace("LESSON_FILE", html.escape(video.name, quote=True))
        .replace("LESSON_STEPS", steps)
        .replace(
            "<!--PRACTICE-->",
            panel(coaching, data)
            + transcript(data)
            + (
                practice.html().replace(
                    '<details class="adult"',
                    printable(practice) + '<details class="adult"',
                )
                if practice
                else ""
            ),
        )
    )


def bundle(video):
    """Keep the player and its media adjacent in a portable download."""
    with ZipFile(video.with_suffix(".zip"), "w") as archive:
        for path in (video.with_suffix(".html"), video):
            archive.write(path, path.name)
        track = video.with_suffix(".vtt")
        if track.exists():
            archive.write(track, track.name)
