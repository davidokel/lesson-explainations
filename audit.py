"""One local, small review packet from a decoded export. No model calls."""

import re
import subprocess

from PIL import Image, ImageChops, ImageDraw

from dialogue import MAX_QUESTIONS, plain
from player import timeline


def checks(scenes):
    warnings = []
    for i, scene in enumerate(scenes):
        if not scene.pause:
            continue
        if not scene.hint.strip():
            warnings.append(f"{i + 1} needs a hint")
        if not 3 <= scene.pause <= 5:
            warnings.append(f"{i + 1} check pause length")
        if i + 1 == len(scenes) or scenes[i + 1].pause:
            warnings.append(f"{i + 1} needs immediate feedback")
    asked = sum(bool(s.pause) for s in scenes)
    if asked > MAX_QUESTIONS:
        warnings.append(
            f"{asked} questions. Explain, don't quiz: keep at most {MAX_QUESTIONS}."
        )
    if len({s.speaker for s in scenes if s.narration}) == 1:
        warnings.append("One voice. Check whether a learner question would help.")
    return warnings


def check_audio(video, steps):
    """Check decoded audio against player timings, without a network service."""
    import sys
    from array import array

    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(video),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "8000",
            "-f",
            "s16le",
            "-",
        ]
    )
    data = array("h", raw)
    if sys.byteorder != "little":
        data.byteswap()
    alerts = []
    if abs(len(data) / 8000 - steps[-1]["end"]) > 0.10:
        alerts.append("Sound and video lengths differ. Check the last cut.")
    for i, step in enumerate(steps, 1):
        a, b, c = step["start"], step["stop"], step["end"]
        if max(map(abs, data[int(8000 * a) : int(8000 * (b or c))]), default=0) < 100:
            alerts.append(f"{i} missing or very quiet narration")
        if (
            b is not None
            and max(
                map(abs, data[int(8000 * (b + 0.06)) : int(8000 * (c - 0.06))]),
                default=0,
            )
            > 100
        ):
            alerts.append(f"{i} sound during countdown")
    return alerts


# Words that promise something visible is moving. When one is spoken, the
# picture should change while it is said, or the child hears an event and
# sees a still frame ("slide them back together" over pieces that never move).
ACTIONS = re.compile(
    r"\b(watch|slides?|sliding|squeez\w*|fills?|filling|pulls?|pushe?s?|"
    r"cuts?|folds?|rises?|rising|sinks?|sinking|cross(es|ing)?|spread\w*|"
    r"flows?|moves?|moving|drops?|falls?|grows?|melts?|bends?|swaps?|leaves?|"
    r"passes|pumps?|opens?)\b",
    re.I,
)


HYPOTHETICAL = re.compile(r"\b(would|could|can|might|may|will|if)\b", re.I)


def promised(line):
    """The first motion word said as happening now, outside questions and
    what-ifs ("Would it rise?", "Magma can rise" describe, not show)."""
    for sentence in re.split(r"(?<=[.!?])\s+", line):
        if sentence.rstrip().endswith("?") or HYPOTHETICAL.search(sentence):
            continue
        word = ACTIONS.search(sentence)
        if word:
            return word
    return None


def still_actions(steps, moving):
    """Spoken beats that describe motion while nothing on screen changes."""
    found = []
    for i, step in enumerate(steps, 1):
        for a, b, line in step["phrases"]:
            word = promised(line)
            if word and b - a >= 1 and not any(a - 0.25 <= t <= b + 0.5 for t in moving):
                found.append(f"{i} says '{word[0]}' but nothing moves: {line[:48]}")
    return found


def packet(scenes, video, fps, *, voiced=True):
    steps = timeline(scenes, fps)
    warnings = checks(scenes)
    if voiced:
        warnings.extend(check_audio(video, steps))
    out = video.parent / (video.stem + "-review")
    out.mkdir(exist_ok=True)
    index = 0
    selected = {}
    previous = None
    changes = [0] * len(steps)
    moving = []  # times at which the picture visibly changed
    goals = [
        (
            s["start"] + (s["end"] - s["start"]) * 0.65
            if s["stop"] is None
            else s["end"] - 0.8
        )
        for s in steps
    ]
    # Stream two small frames each second. Ignore title, timer and most captions.
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(video),
        "-vf",
        "fps=2,scale=256:144",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
        n = 0
        while raw := proc.stdout.read(256 * 144 * 3):
            t = (n + 0.5) / 2
            n += 1
            while index + 1 < len(steps) and t >= steps[index]["end"]:
                index += 1
                previous = None
            frame = Image.frombytes("RGB", (256, 144), raw)
            if index not in selected or abs(t - goals[index]) < selected[index][0]:
                selected[index] = (abs(t - goals[index]), frame)
            active = frame.crop((0, 24, 256, 111)).convert("L")
            if previous is not None and t < (
                steps[index]["stop"] or steps[index]["end"]
            ):
                hist = ImageChops.difference(active, previous).histogram()
                changed = sum(hist[16:]) > 60
                changes[index] += changed
                if changed:
                    moving.append(t)
            previous = active
    if proc.returncode or len(selected) != len(steps):
        raise ValueError(
            "Check movie duration and scene lengths. Review sampling needs at least 0.5 s per scene."
        )
    for old in out.glob("page-*.jpg"):
        if old.stem[5:].isdigit() and int(old.stem[5:]) * 12 >= len(scenes) + 12:
            old.unlink()
    warnings.extend(still_actions(steps, moving))
    lines = []
    for i, (step, scene) in enumerate(zip(steps, scenes)):
        if not changes[i] and scene.seconds - scene.pause > 4:
            warnings.append(f"{i + 1} little motion. Check purpose of hold.")
        stamp = f"{int(step['start']) // 60}:{int(step['start']) % 60:02}"
        if i % 12 == 0:
            board = Image.new(
                "RGB", (768, 166 * ((min(12, len(steps) - i) + 2) // 3)), "#172040"
            )
        x, y = (i % 3) * 256, (i % 12 // 3) * 166
        board.paste(selected[i][1], (x, y))
        ImageDraw.Draw(board).text(
            (x + 5, y + 147),
            f"{i + 1}   {stamp}   {scene.speaker if voiced else 'silent'}",
            "white",
        )
        if i % 12 == 11 or i == len(steps) - 1:
            board.save(out / f"page-{i // 12 + 1}.jpg", quality=90)
        lines.append(
            f"{i + 1} {stamp} {scene.speaker} {plain(scene.narration)}"
            + (f" [pause {scene.pause}s, hint {scene.hint}]" if scene.pause else "")
        )
    (out / "script.txt").write_text("\n".join(lines), encoding="utf-8")
    (out / "checks.txt").write_text("\n".join(warnings), encoding="utf-8")
    print(
        f"{out}: {len(scenes)} shots, {sum(bool(s.pause) for s in scenes)} questions, {len(warnings)} flags. See checks.txt."
    )
    return out
