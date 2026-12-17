"""Primary maths. Keep the whole and the shaded extent invariant."""

from motion import GOLD, INK, LILAC, MINT, WHITE, Scene, tween


def bar(s, y, count, shaded, cut=1):
    width = 864
    cell = width // count
    s.panel(208, y + 7, width, 112, INK, 18)
    s.panel(208, y, width, 112, WHITE, 18)
    s.panel(208, y, shaded * cell, 112, GOLD, 18)
    # Keep the end of the selected region square.
    s.d.rectangle(
        (208 + shaded * cell - 22, y + 5, 208 + shaded * cell - 1, y + 106), GOLD
    )
    for j in range(shaded):
        x = 208 + j * cell
        for k in (0, 2):
            cx = x + cell * (k + 1) / 4
            s.d.line((cx - 10, y + 70, cx + 10, y + 42), INK, 5)
    for j in range(1, count):
        x = 208 + j * cell
        s.d.line((x, y, x, y + 111), INK, 6)
    if cut > 0:
        for j in range(count):
            x = 208 + cell * (j + 0.5)
            s.d.line((x, y, x, y + 111 * cut), INK, 6)
            if cut < 1:
                s.dot(x, y + 111 * cut, 9, MINT)


def compare(s, t):
    bar(s, 200, 2, 1, 0)
    bar(s, 398, 2, 1, 1)
    s.text(127, 254, "1/2")
    s.text(127, 452, "2/4")
    s.text(640, 590, "Which strip has more gold?", 43)


def split(s, t):
    k = tween(t, 1, 3, 0, 1)
    bar(s, 310, 2, 1, k)
    s.badge(424, 219, "1 half" if k < 1 else "2 quarters", MINT)
    s.text(
        640,
        536,
        "Cut each half in two." if k < 1 else "The gold ends at the same point.",
    )
    if k == 1:
        s.text(640, 613, "1/2 = 2/4", 52)


def thirds(s, t):
    bar(s, 296, 3, 2, 0)
    s.badge(496, 212, "2 thirds")
    s.text(640, 535, "How many sixths would be gold?")


def answer(s, t):
    k = tween(t, 0.5, 2, 0, 1)
    bar(s, 296, 3, 2, k)
    if k == 1:
        for j in range(4):
            if t >= 2.1 + j * 0.35:
                s.badge(280 + 144 * j, 212, str(j + 1), MINT)
    s.text(640, 527, "2/3 = 4/6" if t >= 3.5 else "Split every third in two.", 51)
    if t >= 3.5:
        s.text(640, 610, "Twice as many pieces, each half as big.", 36)


SCENES = [
    Scene(
        "Would you swap?",
        7,
        compare,
        LILAC,
        "Two strips of the same size. Would you swap one half for two quarters? Which has more gold?",
        3,
    ),
    Scene(
        "Watch the edge of the gold",
        7,
        split,
        MINT,
        "Cut each half in two. The gold still ends at the halfway point. Two quarters is exactly one half.",
    ),
    Scene(
        "Try it with thirds",
        9,
        thirds,
        LILAC,
        "Two thirds are gold. Imagine splitting every third in two. How many sixths would be gold?",
        4,
    ),
    Scene(
        "Same amount, smaller pieces",
        7,
        answer,
        MINT,
        "One third becomes two sixths. So two thirds become four sixths. Twice as many pieces, each half as big.",
    ),
]
