"""An offline companion to the MP4. Never send a learner's responses anywhere."""

import html
import json
import math

from dialogue import plain
import re
from pathlib import Path
from zipfile import ZipFile

from companion import captions, printable, transcript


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
                "prompt": (
                    getattr(scene, "prompt", "")
                    or (
                        plain(scene.narration)
                        .replace(" | ", " ")
                        .replace("[[", "")
                        .replace("]]", "")
                        if scene.pause
                        else ""
                    )
                ),
                "hint": scene.hint.partition(" || ")[0],
                "followup": scene.hint.partition(" || ")[2],
                "speaker": "Learner" if scene.speaker == "am_fenrir" else "Teacher",
                "phrases": [
                    [
                        start + a,
                        start + b,
                        re.sub(r"\[\[([A-Z])\]\]", r"\1", plain(line)).replace(
                            " | ", " "
                        ),
                    ]
                    for a, b, line in scene.phrases
                ],
            }
        )
    return result


def write_player(scenes, video, fps, practice=None, age=None, coaching=()):

    data = timeline(scenes, fps)
    case = getattr(practice, "challenge", None)
    name = video.stem.removesuffix("-voiced").removesuffix("-recorded")
    if name in {"fractions", "diffusion", "sunlight", "heart", "ridge", "clues"}:
        from cases import CASES, enrich

        enrich(name, data)
        case = case or CASES[name]
    if any(item["phrases"] for item in data):
        video.with_suffix(".vtt").write_text(captions(data))
    practice_html = (
        practice.html().replace(
            '<details class="adult"', printable(practice) + '<details class="adult"'
        )
        if practice
        else ""
    )
    from coaching import panel

    write_timed(video, data, age, panel(coaching, data), practice_html, case)


def write_timed(video, data, age, support, practice_html, case=None):
    """Re-use speech timings when only the teaching aids have changed."""
    from challenge import Challenge, assets
    from direction import AGES, theme

    if isinstance(case, dict):
        case = Challenge(**case)
    css, js = assets()
    template = Path(__file__).with_name("player.html").read_text()
    if age:
        template = template.replace("</style>", "</style>" + theme(age), 1).replace(
            "Try explaining your answer out loud.", AGES[age][2]
        )
    template = template.replace("</style>", css + "</style>", 1).replace(
        "let printClosed",
        js
        + "\nstartChallenge(document,movie);\nbindReplays(document,movie,steps,go);\nlet printClosed",
        1,
    )
    content = (
        (case.html(data) if case else "") + support + transcript(data) + practice_html
    )
    from guided import embed

    video.with_suffix(".html").write_text(
        embed(
            video,
            data,
            template.replace("LESSON_FILE", html.escape(video.name, quote=True))
            .replace("LESSON_STEPS", json.dumps(data).replace("<", "\\u003c"))
            .replace("<!--PRACTICE-->", content),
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
