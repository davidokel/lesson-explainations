"""A scribe's desk: an open illuminated book, written line by line, in warm window light."""

from functools import lru_cache
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageDraw

from effects import gradient, oval
from motion import ease
from studio import STYLES

from . import recipe
from .heritage import _type

INK = "#3a1f24"
RED = "#b8392b"
GOLD = "#f2b544"
BLUE = "#2f6f9f"
GREEN = "#3f8a5c"
VELLUM = "#f6e2b3"

# Where each feature sits, and the leader's start on the left rail.
TARGETS = {"letter": (474, 300), "page": (930, 566), "quill": (1001, 318)}
LINES = [(720, 262 + 38 * i) for i in range(8)]
WRITE_START, WRITE_SECONDS = 1.0, 6.0


def _braid(d, box, a, b):
    """Two ribbons crossing along every edge of a frame read as interlace."""
    l, t, r, bottom = box
    edges = [((l, t), (r, t)), ((r, t), (r, bottom)), ((r, bottom), (l, bottom)), ((l, bottom), (l, t))]
    for (x0, y0), (x1, y1) in edges:
        n = max(1, round(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 / 4))
        nx, ny = (y1 - y0), -(x1 - x0)
        norm = (nx * nx + ny * ny) ** 0.5 or 1
        nx, ny = nx / norm, ny / norm
        for colour, phase in ((a, 0), (b, pi)):
            pts = []
            for i in range(n + 1):
                f = i / n
                w = 9 * sin(f * n / 5 + phase)
                pts.append((x0 + (x1 - x0) * f + nx * w, y0 + (y1 - y0) * f + ny * w))
            d.line(pts, "#2a1a1f", 9, joint="curve")
            d.line(pts, colour, 5, joint="curve")


def _spiral(d, x, y, r, colour):
    """Three linked spirals, the triskele found in Irish metalwork and books."""
    for k in range(3):
        a0 = k * 2 * pi / 3
        cx, cy = x + 0.45 * r * cos(a0), y + 0.45 * r * sin(a0)
        pts = [
            (cx + (0.5 * r) * (j / 40) * cos(a0 + 4 * pi * j / 40), cy + (0.5 * r) * (j / 40) * sin(a0 + 4 * pi * j / 40))
            for j in range(41)
        ]
        d.line(pts, colour, 4, joint="curve")


def _letters(d, x, y, width, rng, colour=INK):
    """A row of rounded insular letters drawn with a broad nib: thick downstrokes,
    hairline joins, arched n and m, round o, a and d."""
    end = x + width

    def stem(u, top=-12):
        d.line((u, y + top, u, y + 2), colour, 5)
        d.arc((u, y - 3, u + 8, y + 5), 90, 180, colour, 2)

    def bowl(u):
        d.ellipse((u, y - 12, u + 13, y + 3), None, colour, 4)

    while x < end - 16:
        kind = rng.random()
        if kind < 0.3:  # n or m
            humps = 2 if rng.random() < 0.3 else 1
            stem(x)
            for k in range(humps):
                d.arc((x + 10 * k, y - 15, x + 10 * k + 11, y - 3), 180, 360, colour, 3)
                stem(x + 10 * (k + 1))
            x += 10 * humps + 12
        elif kind < 0.55:  # o or e
            bowl(x)
            if rng.random() < 0.4:
                d.line((x + 2, y - 5, x + 11, y - 5), colour, 2)
            x += 17
        elif kind < 0.72:  # a
            bowl(x)
            stem(x + 13)
            x += 22
        elif kind < 0.84:  # d with its tall leftward stroke
            bowl(x)
            d.arc((x + 6, y - 28, x + 26, y + 2), 180, 270, colour, 5)
            x += 21
        else:  # i or l
            stem(x, -24 if rng.random() < 0.4 else -12)
            x += 11
        if rng.random() < 0.2:
            x += 11
    return x


@lru_cache(4)
def _desk(lines_done):
    rng = Random(11)
    art = gradient("#4a3540", "#1d1520").copy()
    d = ImageDraw.Draw(art)
    # Stone wall courses.
    for y in range(0, 330, 46):
        d.line((0, y, 1280, y), "#3a2a33", 3)
        for x in range(-40 + (y // 46 % 2) * 60, 1280, 120):
            d.line((x, y, x, y + 46), "#3a2a33", 3)
    # Round-headed window and its warm light.
    d.rounded_rectangle((1130, 24, 1250, 230), 60, "#2b1d24")
    d.rounded_rectangle((1142, 36, 1238, 230), 48, "#ffe4a6")
    d.rectangle((1142, 150, 1238, 230), "#ffd27f")
    light = Image.new("RGBA", art.size)
    ImageDraw.Draw(light).polygon(
        [(1142, 60), (1238, 60), (960, 720), (420, 720)], (255, 214, 140, 46)
    )
    art = Image.alpha_composite(art.convert("RGBA"), light).convert("RGB")
    d = ImageDraw.Draw(art)
    # Sloped writing desk.
    d.polygon([(150, 640), (230, 190), (1130, 190), (1210, 640)], "#5a3521")
    d.polygon([(170, 628), (244, 204), (1116, 204), (1190, 628)], "#8a5532")
    for _ in range(70):
        x, y = rng.randrange(240, 1150), rng.randrange(212, 620)
        d.line((x, y, x + rng.randrange(40, 160), y + 1), "#7a4a2c", 2)
    # Open book: shadow, two vellum pages, the gutter.
    d.polygon([(286, 232), (640, 252), (996, 232), (1018, 606), (640, 628), (262, 606)], "#2a1a1f")
    d.polygon([(296, 220), (632, 238), (632, 600), (276, 588)], VELLUM)
    d.polygon([(648, 238), (984, 220), (1004, 588), (648, 600)], "#f9e8bf")
    d.line((640, 238, 640, 602), "#c8a46a", 8)
    for _ in range(260):
        x, y = rng.randrange(300, 980), rng.randrange(232, 586)
        d.line((x, y, x + rng.randrange(3, 10), y), "#efd59f", 2)
    # Left page: interlace frame and a gilded initial with red dotting.
    _braid(d, (320, 252, 604, 572), BLUE, GREEN)
    d.rounded_rectangle((388, 290, 432, 532), 18, "#2a1a1f")
    d.rounded_rectangle((392, 294, 428, 528), 16, GOLD)
    d.ellipse((400, 286, 548, 430), "#2a1a1f")
    d.ellipse((404, 290, 544, 426), GOLD)
    d.ellipse((432, 318, 516, 398), VELLUM)
    _spiral(d, 474, 358, 74, RED)
    for a in range(0, 360, 14):
        r = 84
        x, y = 474 + r * cos(a * pi / 180), 358 + r * sin(a * pi / 180)
        if x > 432:
            d.ellipse((x - 3, y - 3, x + 3, y + 3), RED)
    for y in range(300, 528, 16):
        d.ellipse((380 - 3, y - 3, 380 + 3, y + 3), RED)
    rng_text = Random(5)
    for y in (470, 504, 538):
        _letters(d, 452, y, 130, rng_text)
    # Right page: finished lines of script, the first word in red.
    rng_text = Random(21)
    for i, (x, y) in enumerate(LINES[:lines_done]):
        _letters(d, x - 40, y, 270, rng_text, RED if i == 0 else INK)
    # Ink horn.
    d.polygon([(1052, 330), (1090, 330), (1080, 420), (1062, 420)], "#3b2a2a")
    d.ellipse((1050, 322, 1092, 338), "#1a1014")
    return art


@recipe(
    "manuscript",
    "history ireland monk scribe book of kells manuscript illuminated writing vellum quill monastery scriptorium",
    {"heading": "Copying a book by hand", "label": "Decorated letter", "focus": "letter"},
    "The script grows line by line; the leader reaches the chosen feature on beat two.",
    inputs=("effects.py", "studio.py", "kit/heritage.py"),
)
def manuscript(s, t, age, heading, label, focus):
    """Watch a scribe's page being written; point at the decorated letter, the vellum page or the quill."""
    if focus not in TARGETS:
        raise ValueError("Choose letter, page or quill")
    p = STYLES[age]
    progress = max(0.0, min(1.0, (t - WRITE_START) / WRITE_SECONDS)) * len(LINES)
    done = int(progress)
    s.image.paste(_desk(done))
    d = s.d
    # The line being written grows behind the nib.
    nib = None
    if done < len(LINES):
        x, y = LINES[done]
        width = 270 * (progress - done)
        if width > 12:
            rng = Random(21)
            for x0, _ in LINES[:done]:
                _letters(ImageDraw.Draw(Image.new("1", (1, 1))), x0 - 40, 0, 270, rng)
            end = _letters(d, x - 40, y, width, rng, RED if done == 0 else INK)
        else:
            end = x - 40
        nib = (end + 4, y + 2)
    else:
        nib = (1001, 318)
    # Quill: a goose feather from the nib, vanes either side of a pale shaft.
    nx, ny = nib
    wobble = 3 * sin(9 * t)
    tip = (nx + 120, ny - 230 + wobble)
    dx, dy = tip[0] - nx, tip[1] - ny
    norm = (dx * dx + dy * dy) ** 0.5
    px, py = -dy / norm, dx / norm
    left, right = [], []
    for k in range(13):
        f = 0.22 + 0.78 * k / 12
        w = 26 * sin(pi * (f - 0.22) / 0.78) ** 0.7
        cx, cy = nx + dx * f, ny + dy * f
        left.append((cx + px * w, cy + py * w))
        right.append((cx - px * w * 0.7, cy - py * w * 0.7))
    d.polygon([(nx + dx * 0.22, ny + dy * 0.22)] + left + right[::-1], "#2a1a1f")
    d.polygon([(nx + dx * 0.22, ny + dy * 0.22)] + left + right[::-1], "#f7f1e4", "#8f8576")
    for k in range(2, 12):
        f = 0.22 + 0.78 * k / 12
        cx, cy = nx + dx * f, ny + dy * f
        d.line((cx, cy, *left[k]), "#cfc4b2", 2)
    d.line([(nx, ny), tip], "#b9ad98", 4)
    d.line([(nx, ny), (nx + dx * 0.1, ny + dy * 0.1)], "#2a1a1f", 5)
    # Candle-warm flicker on the window light.
    glow = 0.5 + 0.5 * sin(3.1 * t) * cos(1.7 * t)
    oval(s, 1190, 110, 18 + 4 * glow, 18 + 4 * glow, "#fff3cf")
    # Heading.
    d.rounded_rectangle((40, 28, 640, 118), p.radius, p.paper)
    d.text((340, 73), heading, font=_type(age, heading, 560, p.size + 5), fill=p.ink, anchor="mm")
    f = ease((t - s.beat(1, 1.35) + 0.55) / 0.55)
    if f:
        x, y = TARGETS[focus] if focus != "quill" else nib
        face = _type(age, label, 560, p.size + 4)
        half = face.getlength(label) / 2 + 36
        cx = max(40 + half, min(1100 - half, x))
        u, v = cx + (x - cx) * f, 206 + (y - 206) * f
        for colour, w in [("#112138", 12), (p.accent, 6)]:
            d.line((cx, 206, u, v), colour, w)
        oval(s, u, v, 12, 12, p.accent, "#112138", 4)
        d.rounded_rectangle((cx - half, 134, cx + half, 206), p.radius, p.accent)
        d.text((cx, 170), label, font=face, fill="#112138", anchor="mm")
