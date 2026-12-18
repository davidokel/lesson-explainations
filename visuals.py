"""Small subject-independent drawing tools. Use only what the explanation needs."""

from dataclasses import dataclass
from itertools import pairwise
from math import cos, pi, sin

from effects import along, oval
from motion import GOLD, INK, ROSE, WHITE, tween


@dataclass(frozen=True)
class Camera:
    """Project world coordinates around a moving focus without raster warping."""

    x: float = 640
    y: float = 360
    zoom: float = 1

    def point(self, x, y, depth=1):
        return 640 + (x - 640 - (self.x - 640) * depth) * self.zoom, 360 + (
            y - 360 - (self.y - 360) * depth
        ) * self.zoom

    def move(self, t, start, end, target):
        return Camera(
            *(
                tween(t, start, end, a, b)
                for a, b in zip(
                    (self.x, self.y, self.zoom), (target.x, target.y, target.zoom)
                )
            )
        )


def route(s, points, progress, colour=INK):
    """Trace a supplied map route at constant speed. Coordinates in display pixels."""
    if len(points) < 2:
        raise ValueError("A route needs two points")
    end = max(0, min(1, progress))
    path = [along(points, end * j / 120) for j in range(121)]
    s.d.line(path, colour, 7)
    s.dot(*path[-1], 14, GOLD)
    return path[-1]


def timeline(s, events, t, interval=2):
    """Reveal equally spaced events in order. Label durations separately."""
    if not events or interval <= 0:
        raise ValueError("Supply events and a positive interval")
    dx = 920 / max(1, len(events) - 1)
    s.d.line((180, 360, 1100, 360), INK, 6)
    for i, (date, what) in enumerate(events):
        if t < i * interval:
            break
        x = 180 + i * dx
        rise = tween(t, i * interval, i * interval + 0.35, 12, 0)
        s.dot(x, 360, 16, GOLD)
        s.text(x, 298 + rise, date, 36)
        s.text(x, 426 + rise, what, 32)


def transform(s, labels, origin, destination, t, start, end, colour=INK):
    """Track terms or evidence into new positions while retaining identity."""
    for text, (x, y), (xx, yy) in zip(labels, origin, destination, strict=True):
        s.text(
            tween(t, start, end, x, xx), tween(t, start, end, y, yy), text, 43, colour
        )


def graph(s, points, progress, bounds, box=(175, 175, 1110, 510)):
    """Linear axes, specified ranges, piecewise-linear interpolation along x."""
    a, b, c, d = bounds
    if (
        b <= a
        or d <= c
        or len(points) < 2
        or any(q[0] <= p[0] for p, q in pairwise(points))
    ):
        raise ValueError("Use increasing x and positive axis ranges")
    if any(not a <= x <= b or not c <= y <= d for x, y in points):
        raise ValueError("Point outside graph")
    left, top, right, bottom = box
    s.d.line([(left, top), (left, bottom), (right, bottom)], INK, 5)
    for x, y, label in [
        (left, bottom + 38, a),
        (right, bottom + 38, b),
        (left - 55, top, d),
        (left - 55, bottom, c),
    ]:
        s.text(x, y, str(label), 30)

    def xy(x, y):
        return left + (x - a) * (right - left) / (b - a), bottom - (y - c) * (
            bottom - top
        ) / (d - c)

    target = points[0][0] + max(0, min(1, progress)) * (points[-1][0] - points[0][0])
    path = [xy(*points[0])]
    for (x, y), (xx, yy) in pairwise(points):
        u = min(target, xx)
        path.append(xy(u, y + (yy - y) * (u - x) / (xx - x)))
        if xx >= target:
            break
    s.d.line(path, INK, 6)
    s.dot(*path[-1], 14, ROSE)
    return path[-1]


def molecule(s, atoms, bonds):
    """A labelled ball-and-stick schematic. Bonds are pairs of atom indices."""
    for a, b in bonds:
        s.d.line([atoms[a][:2], atoms[b][:2]], INK, 10)
    for x, y, label, colour in atoms:
        s.dot(x, y, 36, colour)
        oval(s, x - 16, y - 20, 6, 5, WHITE)
        s.text(x, y + 3, label, 31)


def wheel(s, x, y, radius, angle, spokes=8):
    """Use distance / radius for rolling, or gearing ratios for linked wheels."""
    s.dot(x, y, radius, WHITE)
    for i in range(spokes):
        a = angle + 2 * pi * i / spokes
        s.d.line((x, y, x + radius * cos(a), y + radius * sin(a)), INK, 5)
    s.dot(x, y, 12, GOLD)
    s.dot(x + 0.78 * radius * cos(angle), y + 0.78 * radius * sin(angle), 9, ROSE)
