"""Junior Cycle science. A counting example of net movement."""

from functools import lru_cache
from math import cos, sin

from lessons.illustrations import collision, pipette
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


@lru_cache(None)
def increments(j):
    import random

    rng = random.Random(47 + j)
    x, y = 260 + rng.random() * 155, 272 + rng.random() * 165
    path = [(x, y)]
    for _ in range(1000):
        x += rng.uniform(-54, 54)
        y += rng.uniform(-54, 54)
        path.append((x, y))
    return path


def random_path(t, j):
    """Reproducible random walk in a reflecting rectangle."""
    path = increments(j)
    u = t * 6
    index = int(u)
    x, y = path[index]
    nx, ny = path[index + 1]
    x += (nx - x) * (u - index)
    y += (ny - y) * (u - index)
    return 1120 - abs((x - 160) % 1920 - 960), 477 - abs((y - 240) % 474 - 237)


def water(s):
    s.panel(114, 191, 1052, 337, WHITE, 35)
    s.panel(130, 211, 1020, 297, BLUE, 24, 0)


def motion(s, t):
    water(s)
    path = [random_path(j / 24, 3) for j in range(int(t * 24) + 1)]
    if len(path) > 1:
        s.d.line(path[-100:], INK, 5)
    s.dot(*path[-1], 21, ROSE)
    s.text(640, 585, "Random motion changes direction.", 40)


def concentration(s, t):
    chamber(s, t, 0)
    s.text(640, 596, "Concentration = amount per unit volume", 39)


def ask(s, t):
    chamber(s, t, 0)
    s.text(640, 595, "Which side is more concentrated? Why?", 41)


def explain(s, t):
    chamber(s, t, 0)
    s.text(640, 597, "Equal volumes. More dye on the left.", 41)


def cross(s, t):
    k = tween(t, 3, 8, 0, 1)
    chamber(s, t, k)
    s.text(
        640,
        599,
        "Four go right. One goes left."
        if k == 1
        else "Imagine half of each group crosses.",
    )


def tally(s, t):
    for j in range(4):
        x = 340 + j * 198
        s.dot(x, 247, 35, ROSE)
        s.text(x, 327, "Right", 32)
    s.dot(340, 415, 35, ROSE)
    s.text(340, 491, "Left", 32)
    if t > 2:
        k = tween(t, 2, 3.5, 0, 1)
        s.d.line((271, 192, 271 + 136 * k, 192 + 338 * k), INK, 7)
    if t > 5:
        s.text(750, 452, "3 more went right.", 42)
    s.text(640, 591, "Net movement means the overall change.", 40)


def check(s, t):
    s.badge(640, 249, "6 dye particles go right", GOLD)
    s.badge(640, 376, "2 dye particles go left", GOLD)
    s.text(640, 536, "What is the net movement?")
    s.text(640, 600, "Give a number and a direction.", 36)


def feedback(s, t):
    for row, n in enumerate([6, 2]):
        s.text(225, 258 + row * 151, ["Right", "Left"][row], 37)
        for j in range(n):
            s.dot(374 + j * 134, 258 + row * 151, 36, ROSE)
    for j in range(2):
        if t > 1.5 + j * 2:
            s.d.line((330 + j * 134, 210, 417 + j * 134, 455), INK, 7)
    if t > 5:
        s.text(640, 576, "6 right  −  2 left  =  4 right")


def concept(s, t):
    chamber(s, t, tween(t, 4, 10, 0, 1))
    s.text(640, 581, "Net movement from higher to lower concentration", 37)
    s.text(640, 637, "caused by random motion", 34)


def transfer(s, t):
    chamber(s, 0, 1)
    s.text(640, 587, "Do the particles stop moving? Explain.", 39)


def balanced(s, t):
    chamber(s, t, 1, tween(t, 2, 7, 0, 1))
    s.text(640, 599, "On average, as many cross each way.", 40)


def reverse(reveal):
    def paint(s, t):
        # Mirror the starting distribution without reversing the text.
        for x, n in [(114, 2), (640, 8)]:
            s.panel(x, 200, 526, 296, WHITE, 22)
            for j in range(n):
                s.dot(x + 88 + j % 4 * 116, 296 + j // 4 * 105, 32, ROSE)
        if reveal:
            x = tween(t, 2, 6, 795, 475)
            if x < 791:
                s.d.line((795, 525, x, 525), INK, 7)
                s.d.polygon([(x, 506), (x - 26, 525), (x, 544)], INK)
        s.text(
            640,
            597,
            "More will go left than right, at first."
            if reveal
            else "Which way overall? Can any go back?",
            41,
        )

    return paint


def spread(s, t):
    water(s)
    for j in range(120):
        x, y = random_path(4 * t, j)
        s.dot(x, y, 10, ROSE)
    s.text(640, 586, "Time sped up   •   Only dye shown", 37)


SCENES = [
    Scene(
        "A drop of dye in still water",
        20,
        pipette,
        BLUE,
        "A drop of dye starts at one end of a narrow tank. Nobody stirs. Could the colour reach the other end? What might make it move?",
        11,
        hint="Think about what is moving even when there is no current.",
    ),
    Scene(
        "A closer look",
        13,
        collision,
        BLUE,
        "Zoom in. Even in still water, water molecules move. Watch these blue molecules bump into the pink dye particle. Each knock changes its direction. This is a simplified view.",
    ),
    Scene(
        "Follow just one dye particle",
        13,
        motion,
        BLUE,
        "Trace the pink particle's path with your finger. Sometimes it goes back on itself. We call this random motion. So how can the colour spread overall?",
    ),
    Scene(
        "Where is the dye crowded?",
        14,
        concentration,
        MINT,
        "Let's count just the dye particles. That dotted line is imaginary. It splits the water into two equal volumes. Concentration tells us how much dye there is per unit of volume.",
    ),
    Scene(
        "Compare equal volumes",
        17,
        ask,
        BLUE,
        "Which side has the higher concentration? Use the numbers in your explanation.",
        10,
        hint="The two halves are the same size. Compare their dye counts.",
    ),
    Scene(
        "Eight compared with two",
        12,
        explain,
        MINT,
        "The left. It holds eight dye particles in the same space that holds two on the right. That also gives more particles a chance to cross from the left.",
    ),
    Scene(
        "One possible exchange",
        15,
        cross,
        MINT,
        "Let's slow things down. Imagine half of each group happens to cross. Watch both directions. Four go right. One goes left. The fraction can be different each time.",
    ),
    Scene(
        "What counts as overall?",
        14,
        tally,
        MINT,
        "Match one journey to the right with one to the left. Those two balance. That leaves three more going right. We call that overall change the net movement.",
    ),
    Scene(
        "Another moment in a tank",
        21,
        check,
        BLUE,
        "Try a different count. Six go right and two go left. What's the net movement? Say how many, and which way.",
        12,
        hint="Match one trip in each direction. Repeat until only one direction remains.",
    ),
    Scene(
        "Match opposite journeys",
        14,
        feedback,
        MINT,
        "Pair off two going right with the two going left. That leaves four going right. Eight is the total number of crossings. Four to the right is the net movement.",
    ),
    Scene(
        "Putting it together",
        16,
        concept,
        MINT,
        "The dye has no preferred direction. But more particles start on the crowded side. Random motion produces a net movement from higher to lower concentration. That's diffusion.",
    ),
    Scene(
        "Back to the tank",
        14,
        spread,
        BLUE,
        "Back to our tank. We've sped up the motion and hidden the water. Each dye particle moves randomly. Together, the particles spread through the water without stirring.",
    ),
    Scene(
        "Now the colour looks even",
        20,
        transfer,
        BLUE,
        "Here is a snapshot taken later. Someone says the particles must have stopped because the colour looks even. What would you say?",
        12,
        hint="Can a pair trade places without changing either total?",
    ),
    Scene(
        "Movement continues",
        13,
        balanced,
        MINT,
        "They still move. Follow the two yellow particles. Over time, about as many cross each way. There is no net movement on average, so the colour stays even.",
    ),
    Scene(
        "Try a gas instead",
        26,
        reverse(False),
        BLUE,
        "Imagine scent particles in still air. The two halves have equal volumes. The scent is more concentrated on the right. Predict the net direction. Could an individual particle move the other way?",
        15,
        hint="Separate what one particle can do from what happens to the group.",
    ),
    Scene(
        "Overall and individual motion",
        16,
        reverse(True),
        MINT,
        "The net movement is to the left, from the higher concentration towards the lower one. An individual particle can still go right. Random motion explains both observations.",
    ),
]
