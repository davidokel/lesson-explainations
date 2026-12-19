"""Pip's bakery. Reusable character acting, props and story beats."""

from math import cos, pi, sin

from lessons.cake import cake, oval
from motion import CREAM, GOLD, INK, ROSE, WHITE, Scene, tween

ORANGE = "#FF752E"
PURPLE = "#5637BC"
SKY = "#72DAFF"


def sparkle(s, x, y, r):
    pts = [
        (
            x + r * cos(i * pi / 4) * (0.32 if i % 2 else 1),
            y + r * sin(i * pi / 4) * (0.32 if i % 2 else 1),
        )
        for i in range(8)
    ]
    s.d.polygon(pts, GOLD, INK, 3)


def fox(s, x, y, t, question, speaking):
    """A bobbing baker, blinking eyes and a moving hand."""
    y += 7 * sin(4 * t) + tween(t, 0, 0.48, 65, 0)

    def e(a, b, w, h, c, o=INK):
        oval(s, x + a, y + b, w, h, c, o, 6)

    def poly(pts, c):
        s.d.polygon([(x + a, y + b) for a, b in pts], c, INK, 6)

    e(0, 180, 128, 146, ORANGE)
    e(0, 184, 95, 114, CREAM)
    s.panel(x - 100, y + 135, 200, 145, "#25C6AE", 37, 6)
    s.badge(x, y + 191, "PIP", GOLD)
    for side in (-1, 1):
        d = side
        tip = 197 + 6 * sin(t * 3 + side)
        poly([(d * 155, 0), (d * tip, -204), (d * 27, -111)], ORANGE)
        poly([(d * 141, -52), (d * 166, -153), (d * 78, -113)], "#FFAA97")
    e(0, 0, 184, 142, ORANGE)
    for d in (-1, 1):
        e(d * 68, 49, 101, 69, CREAM, None)
    e(0, 83, 104, 50, CREAM, None)
    for d in (-1, 1):
        blink = t % 3.13 > 2.98
        e(d * 73, -4, 19, 3 if blink else 30, INK, None)
        if not blink:
            e(d * 73 - 5, -16, 6, 8, WHITE, None)
        e(d * 119, 31, 22, 10, "#FF927A", None)
        high = -54 - (15 if question and d < 0 else 0) - 4 * sin(t * 5)
        s.d.line((x + d * 52, y + high, x + d * 91, y + high - 6), INK, 8)
    e(0, 34, 26, 17, INK, None)
    e(-7, 28, 7, 4, WHITE, None)
    from kit import look

    # The mouth follows Pip's own recorded voice, shape by shape.
    look.mouth(s, x, y + 81, 62, s.mouth(t) if speaking else "X", INK, "#2A1730", "#FFF8EC", ROSE)
    s.panel(x - 96, y - 195, 192, 98, WHITE, 33, 6)
    for a, b, r in [(-72, -197, 53), (73, -201, 55), (0, -224, 65)]:
        e(a, b, r, r, WHITE)
    s.d.rectangle((x - 79, y - 210, x + 79, y - 150), WHITE)
    s.d.line((x - 87, y - 135, x + 87, y - 135), INK, 5)
    u = sin(4 * t)
    e(-137, 185, 45, 52, ORANGE)
    e(146 + 7 * u, 151 - 24 * u, 43, 57, ORANGE)
    e(146 + 7 * u, 145 - 24 * u, 22, 24, CREAM, None)


def bun(s, x, y, t):
    oval(s, x, y + 60, 206, 64, INK)
    oval(s, x, y + 50, 206, 64, WHITE, INK, 6)
    oval(s, x, y + 10, 158, 77, "#B8632F", INK, 6)
    oval(s, x, y - 20, 157, 71, "#FFBC5C", INK, 6)
    for offset, colour, width in [(0, "#9C4225", 14), (-10, "#FFF2D2", 8)]:
        pts = []
        for j in range(181):
            a = j * 0.115
            pts.append((x + j * 0.78 * cos(a), y - 20 + offset + j * 0.32 * sin(a)))
        s.d.line(pts, colour, width, joint="curve")
    for j in range(3):
        pts = [
            (x + (j - 1) * 80 + 12 * sin(k * 0.16 + t * 3 + j), y - 114 - k)
            for k in range(70)
        ]
        s.d.line(pts, WHITE, 7)


def kitchen(s, t, kind, words):
    s.image.paste(PURPLE, (0, 0, 1280, 720))
    # Candy-striped shop awning and counter.
    for i in range(16):
        c = CREAM if i % 2 else "#FF7690"
        s.panel(80 * i - 2, -52, 85, 113 + 5 * sin(i * 0.5 + t * 2), c, 38, 4)
    oval(s, 942, 380, 275, 270, "#AB9BFF", INK, 6)
    fox(s, 948, 391, t, "?" in words[-1], kind not in ("air", "current"))
    s.panel(-20, 625, 1320, 134, GOLD, 16, 6)
    for i in range(17):
        s.d.line((i * 80, 634, i * 80 + 38, 720), "#FFAF4C", 20)
    if kind in ("deal", "party"):
        cake(
            s,
            370,
            445,
            154,
            4 if kind == "party" or t > 3.45 else 2,
            tween(t, 3.45, 4.35, 0, 19),
            True,
        )
    if kind in ("smell", "finish", "current", "air"):
        bun(s, 344, 512, t)
        if kind != "smell":
            for i in range(16):
                k = (i / 16 + t * 0.14) % 1
                s.dot(
                    482 + 336 * k + 35 * sin(5 * t + i),
                    432 + 45 * sin(2 * pi * k + i + 3 * t),
                    9,
                    GOLD,
                )
    for i, line in enumerate(words):
        y = (
            170 + i * 76
            if kind in ("deal", "party", "smell", "finish", "current", "air")
            else 279 + i * 85
        )
        s.text(
            350 + tween(t, i * 0.16, i * 0.16 + 0.42, -32, 0),
            y,
            line,
            54 if len(line) > 16 else 66,
            CREAM if i == 0 else GOLD,
        )
    for x, y in [(696, 177), (633, 489), (1189, 185)]:
        sparkle(s, x, y, 16 + 6 * sin(5 * t + x))


# Each exchange surfaces a plausible idea before the worked explanation.
DIALOGUE = {
    "deal": (
        ["Double the", "cake?"],
        "I've worked out how to get twice as much birthday cake. Just cut my slice in two!",
    ),
    "bet": (
        ["Two pieces", "must mean", "more, right?"],
        "Hang on. If I get two pieces instead of one, surely I've got more?",
    ),
    "fit": (
        ["More pieces.", "Same cake!"],
        "Oh! I've doubled the number of pieces. But each one is only half as big!",
    ),
    "party": (
        ["Two quarters.", "One half!"],
        "So much for my extra cake trick! Two quarters and one half give me the same amount.",
    ),
    "smell": (
        ["How can I", "smell that?"],
        "I can smell cinnamon from over here! How did a bit of that bun get all the way to my nose?",
    ),
    "air": (
        ["A clue in", "the air"],
        "Aha! Draughts carry scent around a kitchen. But scent spreads even in perfectly still air. Let's see how.",
    ),
    "riddle": (
        ["Random…", "so why does", "it spread?"],
        "If each particle just gets knocked about, how can the dye spread in one direction overall?",
    ),
    "cross": (
        ["Four crossings.", "How many", "overall?"],
        "I counted four crossings. So is the answer four?",
    ),
    "pause": (
        ["Did they", "all stop?"],
        "I think they've all stopped. The colour isn't changing any more.",
    ),
    "finish": (
        ["One particle,", "either way."],
        "Now I get it. One particle can go either way. But at first, more scent particles spread out from the bun!",
    ),
    "current": (
        ["Diffusion or", "air currents?"],
        "That's diffusion. Air currents carry scent faster, but diffusion still happens when the air is perfectly still.",
    ),
}


def beat(key, seconds):
    words, spoken = DIALOGUE[key]
    return Scene(
        " ".join(words),
        seconds,
        lambda stage, t: kitchen(stage, t, key, words),
        narration=spoken,
        speaker="af_heart" if key in ("air", "current") else "am_fenrir",
        cue="theme"
        if key in ("deal", "smell")
        else "resolve"
        if key in ("party", "finish")
        else "",
        full_bleed=True,
    )
