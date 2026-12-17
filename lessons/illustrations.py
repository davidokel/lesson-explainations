"""Illustrated objects used where a change of representation helps."""

from itertools import pairwise
from math import cos, pi, sin

from motion import BLUE, GOLD, INK, MINT, ROSE, WHITE, tween


def fold(s, t):
    """Orthographic projection of the right half folding over the left."""
    angle = pi * tween(t, 2, 5, 0, 1)
    s.panel(208, 276, 432, 126, GOLD, 12)
    x = 640 + 432 * cos(angle)
    lift = 86 * sin(angle)
    if abs(x - 640) > 2:
        colour = WHITE if x > 640 else "#FFAC6A"
        s.d.polygon(
            [(640, 278), (x, 278 - lift), (x, 400 - lift), (640, 400)], colour, INK, 5
        )
    s.d.line((640, 214, 640, 448), INK, 5)
    if t >= 5:
        s.badge(424, 212, "Exact fit", MINT)
    s.text(
        640, 532, "The two parts match." if t >= 5 else "Fold the strip at its middle."
    )
    s.text(640, 604, "One equal part out of two is one half.", 37)


def number_line(s, t):
    s.d.line((208, 361, 1072, 361), INK, 7)
    for j in range(5):
        x = 208 + 216 * j
        if j % 2 == 0 or t > 4:
            s.d.line((x, 338, x, 384), INK, 6)
    for x, msg in [(208, "0"), (1072, "1 whole")]:
        s.text(x, 440, msg, 38)
    for j in range(2):
        x = tween(t, 1 + 4 * j, 3 + 4 * j, 208, 640)
        if t < 4 * j:
            continue
        y = 312 + 98 * j
        s.d.line((208, y, x, y), [GOLD, ROSE][j], 26)
        s.dot(x, y, 22, [GOLD, ROSE][j])
        if t > 3 + 4 * j:
            s.badge(640, 222 + 284 * j, ["1/2", "2/4"][j], [GOLD, ROSE][j])
    if t > 7:
        s.text(640, 609, "Both stop at the same point.", 42)


def pizza(show):
    def paint(s, t):
        x, y, r = 358, 370, 197
        s.dot(x + 4, y + 9, r, INK)
        s.dot(x, y, r, "#E48D4F")
        s.dot(x, y, r - 17, "#FFF0BD")
        s.d.pieslice((x - r + 19, y - r + 19, x + r - 19, y + r - 19), -90, 180, GOLD)
        for j in range(8):
            a = (j + 0.5) * pi / 4 - pi / 2
            for rr in (79, 139):
                xx = x + rr * cos(a)
                yy = y + rr * sin(a)
                if j < 6:
                    s.dot(xx, yy, 16, ROSE)
                    s.d.ellipse((xx - 7, yy - 7, xx - 1, yy - 1), WHITE)
            k = tween(t, 1, 4, 0, 1) if show else 0
            length = r * (k if j % 2 else 1)
            a = j * pi / 4 - pi / 2
            s.d.line((x, y, x + length * cos(a), y + length * sin(a)), INK, 5)
        s.badge(889, 236, "3/4 with tomato")
        if show:
            for j in range(6):
                if t >= 4 + j * 0.7:
                    s.dot(774 + (j % 2) * 59, 340 + j // 2 * 58, 20, ROSE)
            if t > 8:
                s.text(973, 400, "6/8", 64)
            s.text(892, 554, "Same share of pizza", 35)
        else:
            s.text(891, 362, "Halve every slice.", 40)
            s.text(891, 451, "How many eighths", 38)
            s.text(891, 508, "have tomato?", 38)

    return paint


def pipette(s, t):
    s.panel(112, 254, 1056, 278, WHITE, 30)
    s.panel(128, 289, 1024, 227, BLUE, 18, 0)
    s.panel(272, 169, 30, 95, WHITE, 12)
    s.panel(248, 138, 78, 69, ROSE, 30)
    y = tween(t, 0.55, 1.5, 261, 362)
    if t < 1.5:
        s.dot(287, y, 16, ROSE)
    else:
        for j in range(62):
            k = tween(t, 1.5, 6, 0, 1)
            a = j * 2.4
            x = 287 + k * (53 + 132 * cos(a) * (j / 62) ** 0.5)
            y = 362 + k * (35 + 87 * sin(a) * (j / 62) ** 0.5)
            s.dot(x, y, 10, ROSE)
    s.text(640, 589, "Could the dye reach the other end?", 41)


def collision(s, t):
    """A slow-motion collision sketch with a new incoming molecule each beat."""
    s.panel(125, 167, 1030, 345, WHITE, 42)
    points = [(388, 329), (541, 420), (691, 275), (836, 354)]
    trail = [points[0]]
    for j, (a, b) in enumerate(pairwise(points)):
        start = j * 3.5
        if t < start:
            break
        k = max(0, min(1, (t - start - 1.5) / 2))
        x = a[0] + (b[0] - a[0]) * k
        y = a[1] + (b[1] - a[1]) * k
        trail.append((x, y))
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        distance = 58 + max(0, 1.5 - (t - start)) * 79 + 42 * k
        norm = (dx * dx + dy * dy) ** 0.5
        if t - start < 3.5:
            s.dot(a[0] - dx / norm * distance, a[1] - dy / norm * distance, 21, BLUE)
    s.d.line(trail, INK, 5)
    s.dot(*trail[-1], 37, ROSE)
    s.badge(410, 586, "Water molecule", BLUE)
    s.badge(884, 586, "Dye particle", ROSE)
