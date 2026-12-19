"""Draw individual wedges of a layered sponge on a shared oval plate."""

from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageSequence

from motion import GOLD, INK, ROSE, WHITE, tween


def oval(s, x, y, w, h, fill, edge=None, stroke=3):
    s.d.ellipse((x - w, y - h, x + w, y + h), fill, edge, stroke)


def berry(s, x, y, r):
    oval(s, x, y, r * 1.07, r * 0.97, "#B7314E", INK, 2)
    oval(s, x, y - r * 0.16, r * 0.94, r * 0.77, "#F94B62")
    for dx, dy in [
        (-0.5, -0.24),
        (0.12, -0.4),
        (0.55, 0.07),
        (-0.25, 0.33),
        (0.2, 0.49),
    ]:
        oval(s, x + dx * r, y + dy * r, r * 0.09, r * 0.105, "#FFF0AD")
    for k in [-1, 0, 1]:
        oval(
            s,
            x + k * r * 0.4,
            y - r * 0.87,
            r * 0.32,
            r * (0.21 if k else 0.39),
            "#25725B",
        )
    oval(s, x - r * 0.49, y - r * 0.43, 0.11 * r, 0.09 * r, WHITE)


def wedge(s, x, y, r, a, b, icing):
    # Top circumference and both cut faces share the same projected vertices.
    angles = [a + (b - a) * j / 90 for j in range(91)]
    arc = [(x + r * cos(h), y + 0.67 * r * sin(h)) for h in angles]
    pts = [(x, y), *arc] if b - a < 2 * pi - 0.01 else arc
    for depth, colour in [
        (0.34, INK),
        (0.315, "#BC673A"),
        (0.28, "#F5AE5E"),
        (0.216, "#FFF1DA"),
        (0.172, "#BB3847"),
        (0.138, "#FFCA79"),
        (0.06, "#FFF1DA"),
    ]:
        s.d.polygon([(xx, yy + depth * r) for xx, yy in pts], colour)
    s.d.polygon(pts, icing, INK, 4)
    for j in range(16):
        angle = (j + 0.5) * pi / 8
        if not 0 < (angle - a) % (2 * pi) < b - a:
            continue
        xx = x + 0.84 * r * cos(angle)
        yy = y + 0.56 * r * sin(angle)
        oval(s, xx, yy, r * 0.092, r * 0.062, "#E2837D")
        oval(s, xx, yy - 0.023 * r, r * 0.082, r * 0.056, "#FFF7E6")
        oval(s, xx - r * 0.02, yy - r * 0.032, r * 0.036, r * 0.025, WHITE)
    for j in range(8):
        angle = (j + 0.5) * pi / 4
        if not 0 < (angle - a) % (2 * pi) < b - a:
            continue
        xx = x + 0.57 * r * cos(angle)
        yy = y + 0.37 * r * sin(angle)
        oval(s, xx, yy + 9, r * 0.11, r * 0.064, "#DF8A81")
        berry(s, xx, yy, r * 0.095)
        oval(s, x + 0.31 * r * cos(angle), y + 0.207 * r * sin(angle), 4, 3, "#FFF6DE")


def cake(s, x, y, r, parts=2, gap=0, colour=False, unequal=False, serve=0):
    for offset, scale, c in [
        (10, 1.29, INK),
        (3, 1.29, WHITE),
        (2, 1.21, "#BDD7EB"),
        (0, 1.16, "#EDF6FF"),
    ]:
        oval(s, x, y + 0.25 * r + offset, r * scale, r * 0.797 * scale, c)
    sectors = (
        [(0, pi / 2), (pi / 2, 2 * pi)]
        if unequal
        else [
            (pi / 2 + j * 2 * pi / parts, pi / 2 + (j + 1) * 2 * pi / parts)
            for j in range(parts)
        ]
    )
    for a, b in sorted(sectors, key=lambda pair: sin(sum(pair) / 2)):
        mid = (a + b) / 2
        left = cos(mid) < 0
        xx = x + gap * cos(mid) + (-serve if left else serve)
        yy = y + gap * 0.72 * sin(mid)
        wedge(s, xx, yy, r, a, b, GOLD if colour and left else "#FFABC0")


def fair(s, t):
    gap = tween(t, 1, 3, 0, 17)
    for x, letter in [(346, "A"), (934, "B")]:
        cake(s, x, 302, 187, 2, gap, unequal=letter == "B")
        s.badge(x, 522, letter)
    s.text(640, 599, "Which cut shares the cake fairly?", 42)


def half(s, t):
    zoom = tween(t, 6, 7.1, 0, 1)
    if zoom < 1:
        x = 934 + 630 * zoom
        cake(s, x, 302, 187, 2, tween(t, 2.8, 4.4, 17, 42), unequal=True)
        if not zoom:
            s.badge(x, 522, "B  •  unequal" if t > 3 else "B", ROSE)
    cake(s, 346 + 294 * zoom, 302, 187 + 18 * zoom, 2, 17 + 10 * zoom, t >= 7)
    if not zoom:
        s.badge(346, 522, "A  •  equal", GOLD)
    if zoom == 1:
        s.badge(238, 269, "Your half", GOLD)
        s.badge(1041, 269, "Other half", ROSE)
    s.text(
        640,
        599,
        "Two halves must be equal." if t >= 5 else "Compare the sizes of the pieces.",
        39,
    )


def predict(s, t):
    cake(s, 640, 307, 207, 2, 14, True)
    if t > 2:
        for x in range(405, 872, 25):
            s.d.line((x, 307, x + 13, 307), INK, 5)
    s.text(640, 589, "Watch whether your share changes.", 41)


@lru_cache(1)
def turn():
    # Pre-rendered Three.js shot keeps the Python-only workflow portable.
    with Image.open(
        Path(__file__).resolve().parents[1] / "assets/cake-turn.webp"
    ) as im:
        return [
            f.convert("RGBA").resize((612, 446), Image.Resampling.LANCZOS)
            for f in ImageSequence.Iterator(im)
        ]


def plate(s, x, y, r):
    for offset, scale, c in [
        (10, 1.29, INK),
        (3, 1.29, WHITE),
        (2, 1.21, "#BDD7EB"),
        (0, 1.16, "#EDF6FF"),
    ]:
        oval(s, x, y + 0.25 * r + offset, r * scale, r * 0.797 * scale, c)


def cut(s, t):
    """Cut along the same dotted line as the prediction, lift the two gold
    pieces out, then slide them back on the spoken words: they fill exactly
    the dashed outline of the old half."""
    from kit import look

    x, y, r = 640, 307, 207
    k = tween(t, 1, 3, 0, 1)
    if t < 3:
        cake(s, x, y, r, 2, 14, True)
        end = 405 + 467 * k
        for xx in range(405, 872, 25):
            if xx > end:
                s.d.line((xx, y, xx + 13, y), INK, 5)
        if k > 0:
            s.d.line((405, y, end, y), INK, 6)
            # A simple knife blade at the cutting point.
            s.d.polygon([(end, 300), (end + 70, 290), (end + 70, 314), (end, 314)], "#DDE3EA", "#8A94A6", 2)
            s.d.rounded_rectangle((end + 70, 290, end + 130, 314), 8, "#6B4A3A")
        look.caption(s, "Cut along the dotted line.", 592, 40)
        return
    # Lift on "two gold pieces", slide back on "slide them back together".
    out = tween(t, s.beat(1, 4.2), s.beat(1, 4.2) + 0.9, 0, 1)
    home = tween(t, s.beat(2, 7.0), s.beat(2, 7.0) + 1.3, 0, 1)
    f = out * (1 - home)
    plate(s, x, y, r)
    if f > 0.02:
        # Where your half was: a dashed outline the pieces must fill again.
        cx = x - 14
        for j in range(0, 180, 6):
            a, b = pi / 2 + pi * j / 180, pi / 2 + pi * (j + 3) / 180
            s.d.line(
                (cx + r * cos(a), y + 0.67 * r * sin(a), cx + r * cos(b), y + 0.67 * r * sin(b)),
                INK, 4,
            )
        for yy in range(round(y - 0.67 * r), round(y + 0.67 * r), 22):
            s.d.line((cx, yy, cx, yy + 11), INK, 4)
    for a, b in [(-pi / 2, 0), (0, pi / 2)]:
        wedge(s, x + 14, y, r, a, b, "#FFABC0")
    # Upper quarter, then the lower one in front of it.
    for (a, b), dy in [((pi, 3 * pi / 2), -1), ((pi / 2, pi), 1)]:
        wedge(s, x - 14 - 150 * f, y + 18 * f + dy * (4 + 14 * f), r, a, b, GOLD)
    if t >= s.beat(1, 4.2) and home < 1:
        look.pill(s, 150, 470, "Two gold pieces", GOLD, 30)
    if home >= 1:
        look.pill(s, 200, 307, "Still yours", GOLD, 30)
        look.arrow(s, (290, 307), (380, 307), INK, 6, 18)
    look.caption(
        s,
        "Same gold half. Two smaller pieces." if home >= 1 else "Two pieces. Is it more cake?",
        592,
        40,
    )


def notation(s, t):
    cake(s, 364, 320, 224, 4, 20, True)
    s.d.line((739, 339, 866, 339), INK, 7)
    if t >= 3:
        s.text(801, 417, "4", 86)
        s.text(1030, 415, "equal pieces", 34)
    if t >= 6:
        s.text(801, 256, "2", 86)
        s.text(1030, 255, "gold pieces", 34)
    s.text(
        640, 649, "Two quarters" if t >= 6 else "Count all the equal pieces first.", 42
    )


def match(s, t):
    from kit import look

    caveat = s.beat(1, 7.0)
    if t < caveat:
        for x, n in [(329, 2), (951, 4)]:
            cake(s, x, 304, 183, n, tween(t, 1, 3, 0, 16), True)
            s.badge(x, 537, "1/2" if n == 2 else "2/4")
        if t >= 3:
            s.text(640, 342, "=", 78)
        look.caption(s, "Equivalent fractions show the same amount.", 626, 38)
        return
    # The caveat, shown: half of a tiny cake beside half of a huge one.
    g = tween(t, caveat, caveat + 0.8, 0, 1)
    cake(s, 300, 380, 20 + 60 * g, 2, 6, True)
    cake(s, 850, 290, 40 + 175 * g, 2, 12, True)
    if g >= 1:
        look.pill(s, 300, 520, "1/2 of a tiny cake", GOLD, 30)
        look.pill(s, 850, 585, "1/2 of a huge cake", GOLD, 30)
    look.caption(s, "Same fraction, different amounts of cake.", 660, 36)
