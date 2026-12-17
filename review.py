"""Make a phone-sized review strip for each question in the exported player."""

import argparse
import json
import re
import subprocess
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw


def review(video):
    page = video.with_suffix(".html").read_text()
    steps = json.loads(re.search(r"^const steps=(.*);$", page, re.MULTILINE)[1])
    questions = [i for i, step in enumerate(steps) if step["stop"] is not None]
    if not questions:
        raise ValueError("No question pauses in this player. Check the lesson design.")
    result = Image.new("RGB", (390 * 4, 253 * len(questions)), "white")
    labels = ImageDraw.Draw(result)
    for row, i in enumerate(questions):
        q = steps[i]
        if i + 1 == len(steps) or steps[i + 1]["stop"] is not None:
            raise ValueError(f"Missing answer after {q['title']}")
        stop, end = q["stop"], q["end"]
        answer = steps[i + 1]
        for col, (label, t) in enumerate(
            [
                ("Think", stop + min(0.15, (end - stop) / 4)),
                ("Last moment", end - 0.10),
                ("Reveal", end + min(0.5, (answer["end"] - end) / 4)),
                ("Explanation", (end + answer["end"]) / 2),
            ]
        ):
            data = subprocess.check_output(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-ss",
                    str(max(0, t)),
                    "-i",
                    str(video),
                    "-frames:v",
                    "1",
                    "-vf",
                    "scale=390:220",
                    "-f",
                    "image2pipe",
                    "-c:v",
                    "png",
                    "-",
                ]
            )
            pos = (col * 390, row * 253)
            result.paste(Image.open(BytesIO(data)), pos)
            labels.text((pos[0] + 8, pos[1] + 227), f"{label}   {t:.2f} s", "black")
    path = Path("out") / (video.stem + "-questions.jpg")
    path.parent.mkdir(exist_ok=True)
    result.save(path, quality=92)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    print(review(parser.parse_args().video))
