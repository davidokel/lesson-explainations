"""Rebuild assets/style/gallery.jpg: real approved frames beside deliberate failures.

Good frames come from the reviewed public lessons in docs/. Bad frames are drawn
here with the same tools so the contrast is fair. Run from the repository root:
    python engines/style_gallery.py
"""

import subprocess
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from graphics import page
from kit.diagrams import compare
from motion import Stage, font
from studio import STYLES, arrow

W, H, CAPTION = 600, 338, 86

# principle, (video, seconds, why it works), why the failure fails
ROWS = [
    (
        "Show the mechanism, not a chain of boxes",
        ("ridge", 99.0, "Junior Cycle. One marked piece of rock rises; arrows show pressure falling."),
        "Boxes and arrows name the steps but show no cause. A child can recite it without understanding.",
    ),
    (
        "A question must not leak its answer",
        ("fractions", 15.1, "Fourth class. Both cuts have equal weight while the timer runs."),
        "Tick and highlight on B during thinking time. The learner copies instead of reasons.",
    ),
    (
        "Few labels, large, attached to the thing",
        ("heart", 11.8, "Fifth class. Two labels with leaders to real parts of a detailed form."),
        "Ten tiny floating labels. Unreadable on a phone, and nothing says which part moves.",
    ),
    (
        "Art direction matches the learner's age",
        ("ridge", 49.5, "Junior Cycle. Accurate documentary map, restrained type, plates named."),
        "A smiling cartoon volcano for a 14-year-old. Patronising, and the shape teaches nothing.",
    ),
    (
        "Objects before symbols, kept side by side",
        ("fractions", 75.4, "Fourth class. The same cakes stay visible as 1/2 and 2/4 appear."),
        "Bare notation with no object. Nothing shows that the two amounts are the same.",
    ),
]


def frame(video, seconds):
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-ss", str(seconds), "-i", f"docs/{video}.mp4",
         "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"]
    )
    return Image.open(BytesIO(data)).convert("RGB")


def boxes():
    s = Stage("#000")
    ink, mark = page(s, "junior", "How volcanoes form")
    words = ["Hot rock", "Rises", "Melts", "Volcano"]
    for i, w in enumerate(words):
        x = 90 + i * 290
        s.d.rounded_rectangle((x, 300, x + 220, 420), 8, STYLES["junior"].wash, mark, 3)
        s.d.text((x + 110, 360), w, fill=ink, font=font(40), anchor="mm")
        if i < 3:
            arrow(s.d, (x + 228, 360), (x + 282, 360), mark, 5)
    return s.image


def leak():
    s = Stage("#000")
    compare(s, 6, "middle", "Which cut shares the cake fairly?", ["Cut A", "Cut B"], answer=1)
    s.pause(1.2, 3)
    return s.image


def tiny():
    s = Stage("#000")
    page(s, "senior", "The heart")
    d = s.d
    d.ellipse((470, 170, 810, 560), "#c0394b", "#5b1020", 6)
    d.line((640, 180, 640, 550), "#5b1020", 4)
    names = ["aorta", "vena cava", "left atrium", "right atrium", "mitral valve",
             "tricuspid", "septum", "left ventricle", "right ventricle", "pulmonary"]
    for i, n in enumerate(names):
        x = 160 if i % 2 else 900
        d.text((x, 170 + 38 * i), n, fill="#113552", font=font(15))
    return s.image


def cartoon():
    s = Stage("#a8e4ff")
    d = s.d
    d.rectangle((0, 520, 1280, 720), "#7fdc6b")
    d.polygon([(380, 540), (640, 190), (900, 540)], "#b0703c", "#5b3416")
    d.ellipse((560, 330, 590, 360), "black")
    d.ellipse((690, 330, 720, 360), "black")
    d.arc((580, 360, 700, 440), 20, 160, "black", 8)
    for x in (600, 640, 680):
        d.ellipse((x - 26, 120, x + 26, 172), "#ff6a3d")
    d.ellipse((1040, 50, 1180, 190), "#ffe14d")
    d.text((640, 620), "Mr Volcano says hello!", fill="#ff3d8b", font=font(56), anchor="mm")
    return s.image


def notation():
    s = Stage("#000")
    ink, mark = page(s, "middle", "Equivalent fractions")
    s.d.text((640, 360), "1/2 = 2/4", fill=ink, font=font(110), anchor="mm")
    return s.image


def cell(image, title, text, good):
    out = Image.new("RGB", (W, H + CAPTION), "white")
    out.paste(image.resize((W, H), Image.Resampling.LANCZOS))
    d = ImageDraw.Draw(out)
    colour = "#0b7a3b" if good else "#b3261e"
    d.rectangle((0, 0, W - 1, H + CAPTION - 1), outline=colour, width=6)
    d.text((14, H + 8), title, fill=colour, font=font(20))
    words, line, lines = text.split(), "", []
    for w in words:
        if font(17).getlength(line + " " + w) > W - 28:
            lines.append(line)
            line = w
        else:
            line = (line + " " + w).strip()
    lines.append(line)
    for i, l in enumerate(lines[:2]):
        d.text((14, H + 34 + 19 * i), l, fill="#1d2733", font=font(17))
    return out


def build(path=Path("assets/style/gallery.jpg")):
    bad = [boxes(), leak(), tiny(), cartoon(), notation()]
    head = 56
    sheet = Image.new("RGB", (2 * W + 36, len(ROWS) * (H + CAPTION + head) + 12), "#f2f4f6")
    d = ImageDraw.Draw(sheet)
    for i, ((principle, (video, t, why), fault), wrong) in enumerate(zip(ROWS, bad)):
        y = i * (H + CAPTION + head) + 12
        d.text((12, y + 10), f"{i + 1}. {principle}", fill="#0d243b", font=font(28))
        sheet.paste(cell(frame(video, t), f"DO  ({video} {t:.0f}s)", why, True), (12, y + head))
        sheet.paste(cell(wrong, "DON'T", fault, False), (W + 24, y + head))
    path.parent.mkdir(exist_ok=True)
    sheet.save(path, quality=84, optimize=True)
    return path


if __name__ == "__main__":
    print(build())
