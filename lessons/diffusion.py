"""Junior Cycle science. A counting example of net movement."""

from math import cos, sin

from motion import BLUE, GOLD, INK, MINT, ROSE, WHITE, Scene, tween


def positions(progress):
    for row in range(2):
        for col in range(4):
            x = 215 + col * 113
            if col >= 2:
                x += progress * 315
            yield x, 287 + row * 159
    yield 1065, 287
    yield 1065 - progress * 720, 366


def chamber(s, t, k, exchange=None):
    s.panel(114, 191, 1052, 337, WHITE, 35)
    for y in range(206, 515, 27):
        s.d.line((640, y, 640, y + 14), INK, 4)
    for j, (x, y) in enumerate(positions(k)):
        if exchange is not None and j in (1, 6):
            x, y = (
                (328 + 356 * exchange, 287) if j == 1 else (756 - 320 * exchange, 446)
            )
        x += 6 * sin(t * 3 + j)
        y += 4 * cos(t * 4 + j)
        s.dot(x, y, 34, GOLD if exchange is not None and j in (1, 6) else ROSE)
        s.d.ellipse((x - 19, y - 20, x - 5, y - 6), WHITE)
    if k in (0, 1) and exchange is None:
        s.badge(380, 191, "8 particles" if k == 0 else "5 particles", GOLD)
        s.badge(900, 191, "2 particles" if k == 0 else "5 particles", GOLD)


def ask(s, t):
    chamber(s, t, 0)
    s.text(640, 599, "Equal volumes. Which side is more concentrated?", 39)


def cross(s, t):
    k = tween(t, 1, 4, 0, 1)
    chamber(s, t, k)
    s.text(
        640,
        599,
        "Four go right. One goes left."
        if k == 1
        else "Imagine half of each group crosses.",
    )


def count(s, t):
    chamber(s, t, 1)
    s.text(640, 599, "What is the net movement?")


def result(s, t):
    chamber(s, t, 1)
    s.text(640, 599, "4 right  −  1 left  =  3 right")
    x = tween(t, 0.3, 2, 473, 797)
    if x > 482:
        s.d.line((473, 366, x, 366), INK, 9)
        s.d.polygon([(x, 344), (x + 30, 366), (x, 388)], INK)


def transfer(s, t):
    chamber(s, t, 1)
    s.text(640, 599, "Do the particles stop moving?")


def balanced(s, t):
    k = tween(t, 0.7, 3, 0, 1)
    chamber(s, t, 1, k)
    s.text(640, 599, "On average, as many cross each way.", 40)


SCENES = [
    Scene(
        "A drop of dye in water",
        7,
        ask,
        BLUE,
        "Only the dye is shown. The two sides hold equal volumes. Which side has the higher concentration?",
        3,
    ),
    Scene(
        "More dye on the left",
        7,
        cross,
        MINT,
        "Dye particles move randomly. Here is one possible result. Imagine half of each group crosses the line.",
    ),
    Scene(
        "Four right, one left",
        7,
        count,
        BLUE,
        "Particles went both ways. What is the overall change? Give a number and a direction.",
        3,
    ),
    Scene(
        "Net movement",
        8,
        result,
        MINT,
        "Four minus one gives three to the right. Diffusion is the net movement from higher to lower concentration due to random motion.",
    ),
    Scene(
        "Now the colour looks even",
        6,
        transfer,
        BLUE,
        "Once the dye is evenly spread, do particles stop moving?",
        3,
    ),
    Scene(
        "Still moving",
        7,
        balanced,
        MINT,
        "No. Even at equal concentration, particles keep moving. On average the same number cross each way.",
    ),
]
