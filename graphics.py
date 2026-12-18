"""Reusable 2D annotations for full-frame footage. Coordinates use the lesson stage."""

from functools import lru_cache
from math import ceil

from PIL import Image, ImageDraw, ImageFilter

from effects import gradient
from motion import ease
from studio import STYLES, arrow


def page(stage, age, title):
    """One visual hierarchy across text, sequences and quantitative diagrams."""
    p = STYLES[age]
    stage.image.paste(gradient(p.paper, p.wash))
    d = stage.d
    face = p.face(title, p.size + 8, 1140, 44)
    if age in ("early", "middle", "senior"):
        d.text((640, 63), title, anchor="mm", fill=p.ink, font=face)
        d.rounded_rectangle((568, 106, 712, 117), 5, p.mark)
    else:
        d.rectangle((64, 42, 73, 90), p.mark)
        d.text((95, 63), title, anchor="lm", fill=p.ink, font=face)
        d.line((64, 109, 1216, 109), p.mark, 2)
    return p.ink, p.mark


@lru_cache(24)
def _card(age, heading, lines):
    p = STYLES[age]
    face = p.face("".join(lines), max(40, p.size))
    small = p.face(heading, max(34, p.size - 10))
    width = (
        ceil(max(small.getlength(heading), *(face.getlength(s) for s in lines))) + 88
    )
    spacing = face.size + 11
    height = 86 + len(lines) * spacing
    if width > 1140 or height > 500:
        raise ValueError("Split this annotation into shorter cues")
    panel = Image.new("RGBA", (width + 56, height + 56))
    r = p.radius
    ImageDraw.Draw(panel).rounded_rectangle(
        (28, 38, width + 28, height + 38), r, "#06152888"
    )
    panel = panel.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(panel)
    d.rounded_rectangle((28, 28, width + 28, height + 28), r, p.paper, p.mark, 3)
    if p.rounded:
        d.ellipse((48, 53, 74, 79), p.accent, p.mark, 3)
    else:
        d.rectangle((53, 49, 61, 83), p.mark)
    d.text((84, 65), heading, font=small, anchor="lm", fill=p.mark)
    for i, s in enumerate(lines):
        d.text((58, 118 + i * spacing), s, anchor="lm", font=face, fill=p.ink)
    return panel


def cue(stage, t, heading, *lines, age="senior", corner="ne", at=0):
    """One age-styled, content-sized callout. Leave the question timer clear."""
    if t <= at:
        return
    if corner not in ("ne", "nw", "se", "sw", "sc") or not lines:
        raise ValueError("Choose a corner and provide text")
    card = _card(age, heading, lines)
    x = 1280 - card.width - 12 if "e" in corner else 12
    if corner == "sc":
        x = (1280 - card.width) // 2
    y = 620 - card.height if "s" in corner else 10
    p = STYLES[age]
    f = ease((t - at) / p.reveal)
    if f < 1:
        card = card.copy()
        card.putalpha(card.getchannel("A").point(lambda x: round(f * x)))
    stage.image.paste(card, (x, round(y + p.radius * (1 - f))), card)


def trail(stage, points, progress, colour="#ffd26a", radius=8):
    """Reveal positions sampled at equal time intervals on a 2D diagram."""
    for i, (x, y) in enumerate(points):
        if i >= progress * (len(points) - 1):
            break
        stage.d.ellipse(
            (x - radius, y - radius, x + radius, y + radius), colour, "#102d48", 3
        )


def motion_plot(stage, points, progress, heading, note, *, age="junior", focus=None):
    """Draw a moving, equally sampled path in an undistorted side elevation."""
    from math import floor

    if len(points) < 2:
        raise ValueError("Sample at least two positions")
    xs, ys = zip(*points)
    dx, dy = max(xs) - min(xs), max(ys) - min(ys)
    if dx == dy == 0:
        raise ValueError("Static path")
    scale = min(1020 / max(dx, 1e-9), 302 / max(dy, 1e-9))
    path = [
        (640 + (x - (max(xs) + min(xs)) / 2) * scale, 468 - (y - min(ys)) * scale)
        for x, y in points
    ]
    style = STYLES[age]
    ink, mark = page(stage, age, heading)
    d = stage.d
    grid = Image.blend(
        Image.new("RGB", (1, 1), style.wash), Image.new("RGB", (1, 1), ink), 0.19
    ).getpixel((0, 0))
    if not style.rounded:
        for y in range(166, 480, 63):
            d.line((65, y, 1215, y), grid, 2)
    d.line((64, 482, 1216, 482), ink, 3)
    f = max(0, min(1, progress)) * (len(path) - 1)
    k = min(len(path) - 2, floor(f))
    p = tuple(a + (b - a) * (f - k) for a, b in zip(path[k], path[k + 1]))
    for x, y in path[: k + 1]:
        d.line((x, y, x, 481), grid, 3)
    d.line(
        path[: k + 1] + [p], fill=mark, width=8 if style.rounded else 5, joint="curve"
    )
    trail(stage, path, progress, style.accent, 13 if style.rounded else 11)
    x, y = p
    for radius, c in [(style.size * 0.55, ink), (style.size * 0.42, style.accent)]:
        d.ellipse((x - radius, y - radius, x + radius, y + radius), c)
    if focus is not None and f >= focus:
        x, y = path[focus]
        d.ellipse((x - 28, y - 28, x + 28, y + 28), outline=mark, width=4)
        arrow(d, (x + 34, y), (min(x + 227, 1225), y), mark, 7)
    d.rounded_rectangle((70, 520, 1210, 606), style.radius, style.paper, mark, 3)
    d.text(
        (640, 562), note, font=style.face(note, style.size, 1080), fill=ink, anchor="mm"
    )
