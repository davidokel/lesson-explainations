"""Reusable 2D annotations for full-frame footage. Coordinates use the lesson stage."""

from functools import lru_cache
from math import ceil

from PIL import Image, ImageDraw, ImageFilter

from motion import alternate, ease
from studio import STYLES


@lru_cache(24)
def _card(age, heading, lines):
    p = STYLES[age]
    face = alternate(max(40, p.size))
    small = alternate(29)
    width = (
        ceil(max(small.getlength(heading), *(face.getlength(s) for s in lines))) + 88
    )
    spacing = face.size + 11
    height = 86 + len(lines) * spacing
    if width > 1140 or height > 500:
        raise ValueError("Split this annotation into shorter cues")
    panel = Image.new("RGBA", (width + 56, height + 56))
    r = max(10, p.radius)
    ImageDraw.Draw(panel).rounded_rectangle(
        (28, 38, width + 28, height + 38), r, "#06152878"
    )
    panel = panel.filter(ImageFilter.GaussianBlur(12))
    d = ImageDraw.Draw(panel)
    d.rounded_rectangle(
        (28, 28, width + 28, height + 28), r, "#09233df5", "#ffffff4d", 2
    )
    d.rounded_rectangle((52, 55, 59, 83), 3, p.accent)
    d.text((78, 68), heading, font=small, anchor="lm", fill=p.accent)
    for i, s in enumerate(lines):
        d.text((58, 114 + i * spacing), s, anchor="lm", font=face, fill="#fcfdff")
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
    f = ease((t - at) / 0.34)
    if f < 1:
        card = card.copy()
        card.putalpha(card.getchannel("A").point(lambda x: round(f * x)))
    stage.image.paste(card, (x, round(y + 12 * (1 - f))), card)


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

    from effects import gradient
    from studio import arrow

    if len(points) < 2:
        raise ValueError("Sample at least two positions")
    xs, ys = zip(*points)
    dx, dy = max(xs) - min(xs), max(ys) - min(ys)
    if dx == dy == 0:
        raise ValueError("Static path")
    scale = min(1020 / max(dx, 1e-9), 326 / max(dy, 1e-9))
    path = [
        (640 + (x - (max(xs) + min(xs)) / 2) * scale, 468 - (y - min(ys)) * scale)
        for x, y in points
    ]
    warm = STYLES[age].accent
    stage.image.paste(gradient("#071e37", "#154362"))
    d = stage.d
    d.text((640, 63), heading, font=alternate(44), fill="#f6f9ff", anchor="mm")
    for y in range(148, 480, 64):
        d.line((65, y, 1215, y), "#254b67", 2)
    d.line((64, 482, 1216, 482), "#82a4b6", 3)
    f = max(0, min(1, progress)) * (len(path) - 1)
    k = min(len(path) - 2, floor(f))
    p = tuple(a + (b - a) * (f - k) for a, b in zip(path[k], path[k + 1]))
    for x, y in path[: k + 1]:
        d.line((x, y, x, 481), "#55809a", 2)
    d.line(path[: k + 1] + [p], fill="#71d9de", width=5, joint="curve")
    trail(stage, path, progress, warm, 11)
    x, y = p
    for radius, c in [(21, "#ffffff"), (15, warm)]:
        d.ellipse((x - radius, y - radius, x + radius, y + radius), c)
    if focus is not None and f >= focus:
        x, y = path[focus]
        d.ellipse((x - 28, y - 28, x + 28, y + 28), outline=warm, width=4)
        arrow(d, (x + 34, y), (x + 227, y), warm, 7)
    d.rounded_rectangle((70, 520, 1210, 606), 18, "#09243c")
    d.text((640, 562), note, font=alternate(36), fill="#ffffff", anchor="mm")
