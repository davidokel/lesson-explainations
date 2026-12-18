"""Small reusable drawing primitives for original shots. Times in seconds."""

from functools import lru_cache
from itertools import pairwise
from math import cos, hypot, pi, sin

from PIL import Image, ImageColor, ImageSequence


@lru_cache(24)
def gradient(top, bottom):
    ramp = Image.new("RGB", (1, 2))
    ramp.putdata([ImageColor.getrgb(c) for c in (top, bottom)])
    return ramp.resize((1280, 720), Image.Resampling.BILINEAR)


def sky(s, top, bottom):
    s.image.paste(gradient(top, bottom))


def oval(s, x, y, rx, ry, c, edge=None, width=3):
    s.d.ellipse((x - rx, y - ry, x + rx, y + ry), c, edge, width)


def star(s, x, y, r, c):
    s.d.polygon(
        [
            (
                x + cos(i * pi / 4) * r * (0.32 if i % 2 else 1),
                y + sin(i * pi / 4) * r * (0.32 if i % 2 else 1),
            )
            for i in range(8)
        ],
        c,
    )


def along(points, u):
    """Constant distance per unit of progress, including unequal segments."""
    segments = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in pairwise(points)]
    distance = max(0, min(1, u)) * sum(segments)
    for (x, y), (xx, yy), length in zip(points, points[1:], segments):
        if length and distance <= length:
            return x + (xx - x) * distance / length, y + (yy - y) * distance / length
        distance -= length
    return points[-1]


def flow(s, points, t, colour, count=5, radius=9, period=3):
    for j in range(count):
        u = (t / period - j / count) % 1
        x, y = along(points, u)
        r = radius * min(1, u * 14, (1 - u) * 14)
        oval(s, x, y, r, r, colour)
        oval(s, x - r * 0.3, y - r * 0.35, r * 0.26, r * 0.26, "#FFFFFF")


@lru_cache(1)
def frames(path):
    with Image.open(path) as im:
        return [f.convert("RGBA") for f in ImageSequence.Iterator(im)]


def cutaway(s, path, t, x, y, fps=24):
    seq = frames(path)
    frame = seq[min(len(seq) - 1, max(0, int(t * fps)))]
    s.image.paste(frame, (int(x - frame.width / 2), int(y - frame.height / 2)), frame)
