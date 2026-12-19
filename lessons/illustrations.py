"""Illustrated objects used where a change of representation helps."""

from itertools import pairwise
from math import cos, pi, sin

from motion import BLUE, GOLD, INK, MINT, ROSE, WHITE, tween


PAPER = "#FFF3D6"  # the back of the strip
PAPER_GOLD = "#FFD55E"


def _flap(s, hinge, far, top, bottom, angle, front, back, behind=False):
    """A strip section hinged at x=hinge folding over (or behind) towards the left."""
    from kit import look

    x = hinge + (far - hinge) * cos(angle)
    lift = (-40 if behind else 70) * sin(angle)
    if abs(x - hinge) < 2:
        return
    colour = front if (x - hinge) * (far - hinge) > 0 else back
    s.d.polygon(
        [(hinge, top), (x, top - lift), (x, bottom - lift), (hinge, bottom)],
        colour, look.edge(colour), 2,
    )


def fold(s, t):
    """Fold a strip in half, fold again, open it: one half is two quarters."""
    from kit import look

    top, bottom = 286, 396
    first = pi * (tween(t, 1, 3, 0, 1) - tween(t, 8, 9.5, 0, 1))
    second = pi * (tween(t, 4.5, 6.5, 0, 1) - tween(t, 7.4, 8.8, 0, 1))
    opened = t >= 9.5
    # The folded stack sits on the right half, then on its left quarter.
    box = (208, 1072) if first < 0.01 else ((640, 1072) if second < 0.01 else (640, 856))
    look.shadow(s, (box[0], top, box[1], bottom), 6)
    if opened:
        # Opened flat again: the creases split the strip into four quarters.
        s.d.rectangle((208, top, 1072, bottom), PAPER, look.edge(PAPER), 2)
        s.d.rectangle((208, top, 640, bottom), PAPER_GOLD, look.edge(PAPER_GOLD), 2)
        for x in (424, 640, 856):
            for y in range(top + 6, bottom - 6, 18):
                s.d.line((x, y, x, y + 9), look.edge(PAPER), 3)
        if t > 10.6:
            look.pill(s, 424, 236, "1/2 = 2/4", PAPER_GOLD, 34)
            for j in range(4):
                s.text(316 + 216 * j, 448, "1/4", 32)
        look.caption(s, "One half covers two of the four quarters.", 560, 36)
        return
    # The left half is gold on both faces; the right half is plain paper.
    if first < 0.01:
        s.d.rectangle((208, top, 1072, bottom), PAPER, look.edge(PAPER), 2)
        s.d.rectangle((208, top, 640, bottom), PAPER_GOLD, look.edge(PAPER_GOLD), 2)
        for y in range(top + 6, bottom - 6, 18):
            s.d.line((640, y, 640, y + 9), look.edge(PAPER_GOLD), 3)
    elif second < 0.01:
        # The gold half (gold on both faces) folds over onto the plain half,
        # so the gold stays in view the whole time.
        s.d.rectangle((640, top, 1072, bottom), PAPER, look.edge(PAPER), 2)
        _flap(s, 640, 208, top, bottom, first, PAPER_GOLD, PAPER_GOLD)
    else:
        # Folded once, gold on top. Its right quarter folds behind the left one.
        _flap(s, 856, 1072, top, bottom, second, PAPER_GOLD, PAPER, behind=True)
        s.d.rectangle((640, top, 856, bottom), PAPER_GOLD, look.edge(PAPER_GOLD), 2)
    if first > 2.9 and second < 0.01 and t < 4.5:
        look.pill(s, 856, 236, "The ends match", "#AFF1D5", 32)
    label = (
        "Fold the strip at its middle."
        if t < 3.2
        else "Two equal parts: halves."
        if t < 4.5
        else "Fold it again."
        if t < 7.4
        else "Now open it up."
    )
    look.caption(s, label, 560, 38)


def number_line(s, t):
    s.d.line((208, 361, 1072, 361), INK, 7)
    for j in range(5):
        x = 208 + 216 * j
        if j % 2 == 0 or t > 4:
            s.d.line((x, 338, x, 384), INK, 6)
    for x, msg in [(208, "0"), (1072, "1 whole")]:
        s.text(x, 482, msg, 38)
    if t > 4:
        for y in range(324, 411, 15):
            s.d.line((640, y, 640, y + 7), INK, 4)
    for j in range(2):
        x = (
            tween(t, 1, 3, 208, 640)
            if not j
            else tween(t, 4.3, 5.4, 208, 424) + tween(t, 6, 7, 0, 216)
        )
        if t < 4 * j:
            continue
        y = 312 + 98 * j
        s.d.line((208, y, x, y), [GOLD, ROSE][j], 26)
        u = (x - 208) / 432
        jump = abs(sin(pi * (1 + j) * u)) * 57
        height = y - jump if j == 0 else y + jump
        s.dot(x, height, 24, [GOLD, ROSE][j])
        for dx in (-8, 8):
            s.d.ellipse((x + dx - 3, height - 7, x + dx + 3, height + 1), INK)
        s.d.arc((x - 9, height - 4, x + 9, height + 12), 15, 165, INK, 3)
        if t > 3 + 4 * j:
            s.badge(640, 222 + 284 * j, ["1/2", "2/4"][j], [GOLD, ROSE][j])
    if t > 7:
        s.text(640, 609, "Both stop at the same point.", 42)


def pizza(show):
    def paint(s, t):
        from kit import look

        x, y, r = 358, 370, 197
        look.disc(s, x, y, r + 21, "#FFFFFF", 0.1, 12)  # plate
        look.disc(s, x, y, r + 9, "#CFE6EE", 0.15)
        look.disc(s, x, y, r, "#D98244", 0.25)  # crust
        look.disc(s, x, y, r - 17, "#FFF0BD", 0.12)
        s.d.pieslice((x - r + 19, y - r + 19, x + r - 19, y + r - 19), -90, 180, "#FFC94A")
        for j in range(8):
            a = (j + 0.5) * pi / 4 - pi / 2
            for rr in (55, 101, 161):
                xx = x + rr * cos(a + 0.21)
                yy = y + rr * sin(a + 0.21)
                s.d.ellipse((xx - 9, yy - 4, xx + 9, yy + 4), "#E59938")
            for rr in (79, 139):
                xx = x + rr * cos(a)
                yy = y + rr * sin(a)
                if j < 6:
                    look.sphere(s, xx, yy, 20, "#F2553C")
                    s.d.ellipse((xx - 23, yy - 19, xx - 5, yy - 8), "#30AF7D")
            k = tween(t, 1, 4, 0, 1) if show else 0
            length = (r - 17) * (k if j % 2 else 1)
            a = j * pi / 4 - pi / 2
            s.d.line((x, y, x + length * cos(a), y + length * sin(a)), "#8A4B22", 4)
        look.pill(s, 889, 236, "3/4 with tomato", "#FFD55E")
        if show:
            for j in range(6):
                if t >= 4 + j * 0.7:
                    look.sphere(s, 774 + (j % 2) * 59, 340 + j // 2 * 58, 20, "#F2553C")
                    a = (j + 0.5) * pi / 4 - pi / 2
                    look.disc(s, x + 109 * cos(a), y + 109 * sin(a), 24, "#FFFFFF", 0.05, 6)
                    s.text(x + 109 * cos(a), y + 109 * sin(a), str(j + 1), 28)
            if t > 8:
                s.text(973, 400, "6/8", 64)
            s.text(892, 554, "Same share of pizza", 35)
        else:
            s.text(891, 362, "Halve every slice.", 40)
            s.text(891, 451, "How many eighths", 38)
            s.text(891, 508, "have tomato?", 38)

    return paint


DYE = "#E2457E"


def pipette(s, t):
    from kit import look

    look.tank(s, (112, 300, 1168, 540))
    # Glass dropper: a clear barrel with a soft rubber bulb.
    look.card(s, (272, 196, 302, 320), "#EEF7FF", 14, 0.4, 6)
    s.d.line((282, 206, 282, 308), (255, 255, 255), 3)
    look.card(s, (254, 150, 320, 212), "#C83A6C", 30, 0.3, 8)
    y = tween(t, 0.55, 1.5, 326, 392)
    if t < 1.5:
        look.sphere(s, 287, y, 14, DYE)  # the drop falls from the tip
    else:
        k = tween(t, 1.5, 6, 0, 1)
        look.glow(s, 287 + 60 * k, 400 + 30 * k, round(60 + 110 * k), "#F0609A", 0.55)
        for j in range(62):
            a = j * 2.4
            x = 287 + k * (53 + 132 * cos(a) * (j / 62) ** 0.5)
            y = 392 + k * (35 + 87 * sin(a) * (j / 62) ** 0.5)
            look.sphere(s, x, y, 9, DYE, light=False)
    look.caption(s, "Could the dye reach the other end?")


def collision(s, t):
    """A slow-motion collision sketch with a new incoming molecule each beat."""
    from kit import look

    look.tank(s, (125, 167, 1155, 512))
    # Out-of-focus water behind the collision plane.
    for j in range(38):
        x = 183 + (j * 179) % 910 + 14 * sin(2 * t + j)
        y = 216 + (j * 87) % 239 + 11 * cos(3 * t + j)
        look.glow(s, x, y, 16 + 5 * (j % 3), "#E6F6FF", 0.45)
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
            look.sphere(s, a[0] - dx / norm * distance, a[1] - dy / norm * distance, 21, "#DDF2FF")
    o = s.overlay()
    for i in range(1, len(trail)):
        o.line((*trail[i - 1], *trail[i]), (255, 255, 255, 200), 5)
    x, y = trail[-1]
    look.glow(s, x, y, 80, "#FFFFFF", 0.35)
    look.sphere(s, x, y, 37, DYE)
    look.pill(s, 410, 586, "Water molecule", "#DDF2FF")
    look.pill(s, 884, 586, "Dye particle", DYE, colour=WHITE)
