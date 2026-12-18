"""Stop incomplete or stale exports before signing off a family lesson."""

import json
import re
import subprocess

from companion import captions
from library import unchanged


def verify(movie, report, notes):
    from release import fingerprint

    if report.get("export_sha256") != fingerprint(movie):
        raise ValueError(
            "Rebuild before review. The export has changed or predates this gate."
        )
    if not unchanged(movie):
        raise ValueError("Archive differs from delivered files")
    if not re.search(r"\b\d+:\d\d\b", notes) or len(notes.split()) < 6:
        raise ValueError(
            "Include a timestamp and describe the actual review and its limits"
        )
    page = movie.with_suffix(".html").read_text()
    if (
        f'src="{movie.name}"' not in page
        or '<article id="practice">' not in page
        or 'data-revisit="' not in page
    ):
        raise ValueError("Include the movie, practice and targeted replay")
    steps = json.loads(re.search(r"const steps=(.*);", page)[1])
    if (
        len(steps) != report["scenes"]
        or not report["practice"]
        or not report["questions"]
    ):
        raise ValueError("Missing practice, questions or shots")
    last = questions = 0
    for i, step in enumerate(steps):
        a, b, c = step["start"], step["stop"], step["end"]
        if a != last or c <= a:
            raise ValueError("Non-contiguous chapters")
        last = c
        if b is not None:
            questions += 1
            if not (
                a < b
                and 2.99 <= c - b <= 5.01
                and step["hint"]
                and step["followup"]
                and i + 1 < len(steps)
                and steps[i + 1]["stop"] is None
            ):
                raise ValueError(
                    f"Question {i + 1} needs two hints, thinking time and feedback"
                )
        for start, end, _ in step["phrases"]:
            if not a <= start < end <= (b or c) + 0.045:
                raise ValueError("Speech outside its chapter or during countdown")
    if questions != report["questions"] or abs(last - report["runtime_seconds"]) > 0.02:
        raise ValueError("Incorrect timeline")
    if report["voiced"] and (
        not all(s["phrases"] for s in steps)
        or movie.with_suffix(".vtt").read_text() != captions(steps)
    ):
        raise ValueError("Missing or stale captions")
    metadata = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(movie)]
        )
    )
    video = next(s for s in metadata["streams"] if s["codec_type"] == "video")
    if (
        video["codec_name"] != "h264"
        or video["pix_fmt"] != "yuv420p"
        or abs(float(video["duration"]) - last) > 0.1
    ):
        raise ValueError("Check phone codec and actual duration")
    if report["voiced"] and not any(
        s["codec_name"] == "aac" for s in metadata["streams"]
    ):
        raise ValueError("AAC track missing")
    folder = movie.parent / (movie.stem + "-review")
    flags = (folder / "checks.txt").read_text()
    if any(
        k in flags
        for k in [
            "sound during countdown",
            "missing or very quiet",
            "lengths differ",
            "timer covers text",
            "clipped text",
        ]
    ):
        raise ValueError("Resolve blocking checks in checks.txt")
    if flags.strip() and "flag" not in notes.lower():
        raise ValueError("Review checks.txt and include a flag disposition in notes")
