"""Illustrated evidence on a wooden table, with a timed inspection window."""

from functools import lru_cache
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageDraw

from effects import gradient
from motion import ease
from studio import STYLES

from . import recipe
from .heritage import _type

# Pen strokes on a ten-unit baseline. Slashes separate lifts of the nib.
_STROKES = {
    "M": "0,10 1,0 5,8 9,0 10,10",
    "e": "0,7 4,7 5,5 4,4 2,4 0,6 0,9 2,10 4,10 6,9",
    "t": "2,1 2,9 3,10 5,9 / 0,4 5,4",
    "f": "6,1 5,0 3,0 2,2 2,12 1,13 0,12 / 0,4 5,4",
    "o": "3,4 1,5 0,8 1,10 4,10 6,8 6,5 3,4",
    "r": "0,4 0,10 0,7 3,4 5,4",
    "p": "0,4 0,13 0,6 3,4 5,5 6,7 5,9 3,10 0,9",
    "a": "6,5 3,4 1,5 0,8 1,10 3,10 6,7 / 6,4 6,9 7,10",
    "y": "0,4 0,9 2,10 5,8 6,4 5,11 3,13 0,13 0,12",
    "s": "5,5 4,4 1,4 0,6 5,8 4,10 1,10 0,9",
    "u": "0,4 0,9 2,10 5,8 6,4 6,10",
    "n": "0,4 0,10 0,7 3,4 5,5 5,9 6,10",
    "i": "1,4 1,10 2,10 / 1,1 1,1",
    ".": "0,10 0,10",
}


def _write(d, words, y, scale, colour):
    lines = []
    x = 0
    for char in words:
        if char == " ":
            x += 4
            continue
        for stroke in _STROKES[char].split(" / "):
            line = []
            for point in stroke.split():
                u, v = map(int, point.split(","))
                line.append((x + u + (10 - v) * 0.14, v))
            lines.append(line)
        x = max(a for line in lines[-2:] for a, _ in line) + 2.5
    for line in lines:
        pts = [(640 + (u - x / 2) * scale, y + v * scale) for u, v in line]
        d.line(pts, colour, round(scale * 1.16), joint="curve")
        for a, b in (pts[0], pts[-1]):
            r = 0.55 * scale
            d.ellipse((a - r, b - r, a + r, b + r), colour)


def _parchment(d, rng, lines=None):
    d.rounded_rectangle((183, 151, 1124, 610), 40, "#291d25")
    d.rounded_rectangle((174, 132, 1102, 584), 28, "#ca8647")
    d.rounded_rectangle((196, 133, 1078, 573), 25, "#ffe2a1")
    for _ in range(760):
        x, y = rng.randrange(215, 1060), rng.randrange(145, 561)
        d.line((x, y, x + rng.randrange(2, 12), y - 1), "#f1cd8e", 2)
    for x in (159, 1029):
        d.rounded_rectangle((x, 110, x + 92, 594), 24, "#a65c36")
        d.rounded_rectangle((x, 111, x + 73, 576), 19, "#e3a65a")
        d.rounded_rectangle((x + 13, 111, x + 49, 572), 18, "#ffdf90")
        d.ellipse((x, 550, x + 92, 596), "#efb469")
        d.ellipse((x + 15, 558, x + 80, 587), "#844334")
    for y in (170, 536):
        d.line((286, y, 985, y), "#bd703c", 4)
        for x in (290, 640, 979):
            d.polygon([(x - 17, y), (x, y - 13), (x + 17, y), (x, y + 13)], "#993731")
    if lines:
        for words, y, width, colour in zip(
            lines, (244, 388), (725, 580), ("#42212a", "#892e25")
        ):
            face = STYLES["senior"].face(words, 65, width)
            d.text((640, y), words, font=face, anchor="mm", fill=colour)
    else:
        _write(d, "Meet for prayer", 195, 6, "#42212a")
        _write(d, "at sunrise.", 339, 7, "#892e25")
    d.arc((460, 443, 820, 483), 0, 180, "#ad5835", 5)


def _bones(d, rng):
    for r, c in [
        (0, "#291d25"),
        (15, "#dda85e"),
        (27, "#1a525c"),
        (45, "#80c0ad"),
        (53, "#163c48"),
    ]:
        d.ellipse((73 + r, 92 + r, 1207 - r, 640 - r), c)
    for _ in range(115):
        x, y = rng.randrange(275, 998), rng.randrange(218, 528)
        r = rng.choice([2, 3, 5, 8])
        d.ellipse(
            (x - r, y - r, x + r, y + r), rng.choice(["#ad7043", "#db9b56", "#f4cf81"])
        )
    # Apple core and a torn crust.
    d.line((300, 242, 321, 203), "#9d6839", 10)
    d.ellipse((312, 199, 365, 220), "#96b247")
    d.polygon(
        [(247, 237), (354, 237), (324, 284), (357, 332), (243, 332), (275, 284)],
        "#ffe299",
    )
    for y in (234, 325):
        d.rounded_rectangle((241, y, 358, y + 18), 8, "#df4d32")
    d.ellipse((291, 266, 302, 287), "#64322c")
    d.polygon(
        [
            (819, 212),
            (863, 182),
            (944, 202),
            (990, 264),
            (905, 285),
            (884, 258),
            (847, 265),
        ],
        "#bf632f",
    )
    d.polygon(
        [
            (831, 220),
            (873, 198),
            (936, 219),
            (984, 260),
            (906, 283),
            (884, 258),
            (847, 265),
        ],
        "#ffcb77",
    )
    for x, y in [(865, 230), (927, 235), (909, 257)]:
        d.ellipse((x - 8, y - 6, x + 8, y + 6), "#de9250")
    # Fish skull, vertebrae, paired ribs and forked tail.
    ivory = "#ffedc2"
    d.polygon([(863, 365), (1038, 306), (999, 365), (1038, 430)], "#d89e64")
    for y in range(315, 428, 18):
        d.line((875, 365, 989 + abs(y - 365) * 0.7, y), ivory, 7)
    for i in range(10):
        x = 456 + 43 * i
        for sign in (-1, 1):
            h = (94 - i * 5) * sign
            d.line(
                [(x, 365), (x + 19, 365 + h * 0.66), (x + 39, 365 + h)],
                ivory,
                12,
                joint="curve",
            )
        d.ellipse((x - 17, 344, x + 17, 386), "#e3bc82")
    d.line((404, 365, 904, 365), ivory, 17)
    d.polygon(
        [
            (261, 397),
            (342, 320),
            (416, 304),
            (438, 352),
            (425, 415),
            (365, 449),
            (271, 418),
            (334, 395),
        ],
        ivory,
    )
    d.ellipse((339, 344, 387, 390), "#1c3742")
    d.arc((356, 315, 420, 424), 287, 428, "#ac7a51", 8)
    for x, y in [(405, 512), (901, 478)]:
        d.pieslice((x - 61, y - 47, x + 61, y + 59), 191, 349, "#dd8861")
        for i in range(7):
            a = pi + (0.23 + i * 0.45)
            d.line((x, y + 5, x + 59 * cos(a), y + 52 * sin(a)), "#ffcca0", 5)


@lru_cache(2)
def _table(item, lines=None):
    art = gradient("#664038", "#321c29").copy()
    d = ImageDraw.Draw(art)
    rng = Random(8)
    for y in range(0, 720, 120):
        d.line((0, y, 1280, y), "#241725", 6)
        for _ in range(30):
            x, v = rng.randrange(-300, 1280), y + rng.randrange(8, 116)
            d.line((x, v, x + rng.randrange(80, 400), v - 2), "#794835", 2)
    if item == "bones":
        _bones(d, rng)
    else:
        _parchment(d, rng, lines)
    return art


@recipe(
    "artifact",
    "artefact evidence inspect magnify history scraps fish skeleton food archaeology manuscript parchment rule prayer",
    {"heading": "Look at the evidence", "item": "bones", "label": "Kitchen scraps"},
    "Check that magnification exposes the same detail and the complete rule remains readable.",
    inputs=("effects.py", "studio.py", "kit/heritage.py"),
)
def artifact(s, t, age, heading, item, label, lines=None):
    """Inspect bones or a handwritten rule on the second spoken beat."""
    if item not in ("bones", "rule"):
        raise ValueError("Choose bones or rule")
    p = STYLES[age]
    if lines is not None and (
        item != "rule"
        or not isinstance(lines, list)
        or len(lines) != 2
        or not all(isinstance(w, str) and w.strip() for w in lines)
    ):
        raise ValueError("Give a rule exactly two short lines")
    art = _table(item, tuple(lines) if lines else None)
    s.image.paste(art)
    d = s.d
    face = _type(age, heading, 1120, p.size + 4)
    width = face.getlength(heading) / 2 + 30
    d.rounded_rectangle((640 - width, 20, 640 + width, 101), p.radius, p.paper)
    d.text((640, 58), heading, font=face, anchor="mm", fill=p.ink)
    face = _type(age, label, 840, p.size)
    f = ease((t - s.beat(1, 1.45)) / 0.72)
    if f:
        x, y, w, h = (644, 373, 410, 116) if item == "bones" else (640, 388, 315, 56)
        zoom = 1 + 0.47 * f
        a, b = round(w * zoom), round(h * zoom)
        patch = art.crop((x - w, y - h, x + w, y + h)).resize(
            (a * 2, b * 2), Image.Resampling.LANCZOS
        )
        mask = Image.new("L", patch.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 2 * a - 1, 2 * b - 1), 28, 255)
        s.image.paste(patch, (x - a, y - b), mask)
        for r, c in [(8, "#191726"), (4, "#ffcf6a")]:
            d.rounded_rectangle(
                (x - a - r, y - b - r, x + a + r, y + b + r), 28 + r, None, c, 6
            )
        width = face.getlength(label) / 2 + 35
        d.rounded_rectangle((640 - width, 555, 640 + width, 629), p.radius, p.accent)
        d.text((640, 590), label, font=face, anchor="mm", fill="#15263a")
