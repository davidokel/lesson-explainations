"""Rebuild assets/style/gallery.jpg: cinematic 3D frames beside the failures they avoid.

Good frames are rendered from the trusted Three.js films in engines/ (the same
ones the volcano and heart lessons use) with kit labels on real geometry, or
taken from the reviewed heart lesson. Bad frames are drawn with the same tools
so the contrast is fair. Needs `npm ci` and Chromium. From the repository root:
    python engines/style_gallery.py
"""

import os
import subprocess
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from graphics import cue, page  # noqa: E402
from motion import Stage, font  # noqa: E402
from studio import STYLES, Layout, arrow  # noqa: E402

W, H, CAPTION = 600, 338, 86
CHROME = "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome"


def film(slug, frames, index):
    """One frame of a 3D film, rendered fresh at full quality."""
    env = dict(os.environ)
    if "CHROME_PATH" not in env and Path(CHROME).is_file():
        env["CHROME_PATH"] = CHROME
    subprocess.run(["node", "engines/film.mjs", slug, str(frames), str(index)],
                   check=True, env=env, capture_output=True)
    return Image.open(f"out/{slug}-{frames}/preview.jpg").convert("RGB").resize((1280, 720))


def video(name, seconds):
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-ss", str(seconds), "-i", f"docs/{name}.mp4",
         "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"]
    )
    return Image.open(BytesIO(data)).convert("RGB")


def staged(image):
    s = Stage("#000")
    s.image.paste(image)
    s.phrases = ()
    return s


def cutaway():
    s = staged(film("section", 144, 45))
    layout = Layout(s, "junior")
    layout.label("Crust", 300, 400, anchor=(420, 340))
    layout.label("Hot mantle", 1090, 640, anchor=(800, 560))
    cue(s, 5, "Change the view", "Cut the island open", age="junior", corner="nw")
    return s.image


def eruption():
    s = staged(film("lava", 240, 100))
    layout = Layout(s, "junior")
    layout.label("Vent", 360, 160, anchor=(640, 150))
    layout.label("Lava flow", 1020, 470, anchor=(770, 440))
    return s.image


def heart():
    return video("heart", 11.8)


def kick(leak=False):
    s = staged(film("flight_demo", 97, 80))
    cue(s, 5, "Your turn", "Where will it land?", age="junior", corner="nw")
    layout = Layout(s, "junior")
    for name, x, y, focus in (("A", 1150, 590, leak), ("B", 995, 600, False)):
        s.d.ellipse((x - 16, y - 8, x + 16, y + 8), "#ffda76" if focus else "#f5fcff", "#102135", 3)
        layout.label(name + (" is right" if focus else ""), x, y - 70, anchor=(x, y), focus=focus)
    s.pause(1.2, 4)
    return s.image


def gears():
    s = staged(film("gears", 96, 30))
    layout = Layout(s, "middle")
    layout.label("36 teeth: 1 turn", 210, 60, anchor=(330, 170))
    layout.label("18 teeth: 2 turns", 1090, 110, anchor=(1040, 215))
    layout.label("36 : 18 = 2 : 1", 1120, 588, focus=True)
    return s.image


# principle, good-frame builder, why it works, why the failure fails
ROWS = [
    (
        "Change the view to expose the mechanism",
        cutaway, "section 3D",
        "Junior Cycle. The island splits open: surface and inside stay linked in one object.",
        "Boxes and arrows name the steps but show no cause. A child can recite it without understanding.",
    ),
    (
        "A real, age-true setting",
        eruption, "lava 3D",
        "Junior Cycle. A lit, deep landscape a teenager respects, with two anchored labels.",
        "A smiling cartoon volcano for a 14-year-old. Patronising, and the shape teaches nothing.",
    ),
    (
        "Few labels, large, attached to the thing",
        heart, "heart lesson 12s, cell 3D",
        "Fifth class. Two labels with leaders to real parts of a detailed form.",
        "Ten tiny floating labels. Unreadable on a phone, and nothing says which part moves.",
    ),
    (
        "A question must not leak its answer",
        kick, "flight_demo 3D",
        "Both landing spots look identical while the timer runs. The traced path is the evidence.",
        "The same shot with A highlighted and marked right. The learner copies instead of reasoning.",
    ),
    (
        "Objects first, then symbols beside them",
        gears, "gears 3D",
        "Middle primary. Teeth and turns are countable on the object before the ratio appears.",
        "Bare notation with no object. Nothing shows where 2 : 1 comes from.",
    ),
]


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
    return kick(leak=True)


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
    ink, mark = page(s, "middle", "Gear ratios")
    s.d.text((640, 360), "2 : 1", fill=ink, font=font(130), anchor="mm")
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
    bad = [boxes(), cartoon(), tiny(), leak(), notation()]
    head = 56
    sheet = Image.new("RGB", (2 * W + 36, len(ROWS) * (H + CAPTION + head) + 12), "#f2f4f6")
    d = ImageDraw.Draw(sheet)
    for i, ((principle, good, source, why, fault), wrong) in enumerate(zip(ROWS, bad)):
        y = i * (H + CAPTION + head) + 12
        d.text((12, y + 10), f"{i + 1}. {principle}", fill="#0d243b", font=font(28))
        sheet.paste(cell(good(), f"DO  ({source})", why, True), (12, y + head))
        sheet.paste(cell(wrong, "DON'T", fault, False), (W + 24, y + head))
    path.parent.mkdir(exist_ok=True)
    sheet.save(path, quality=84, optimize=True)
    return path


if __name__ == "__main__":
    print(build())
