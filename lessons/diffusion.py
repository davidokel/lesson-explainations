"""Junior Cycle science. A counting example of net movement."""

from functools import lru_cache
from math import cos, pi, sin

from lessons.bakery import beat
from lessons.diffusion_practice import PRACTICE  # noqa: F401

AGE = "junior"
from lessons.illustrations import collision, pipette
from kit import look
from motion import INK, WHITE, Scene, ease, tween


DYE = "#E2457E"
RIGHT = "#F7B500"  # crossers going right
LEFT = "#17B3A3"  # crossers going left
TANK = (114, 196, 1166, 528)

# Eight dye particles crowd the left half, two sit on the right.
START = [(215 + c * 113, 287 + r * 159) for r in range(2) for c in range(4)]
START += [(872, 318), (1040, 440)]
# One possible exchange: three cross right, one crosses left, leaving 6 and 4.
CROSS = {3: (1040, 262, 0.0), 7: (812, 452, 0.18), 2: (770, 262, 0.36), 8: (498, 368, 0.1)}
# Later, two swap sides: the even spread survives the swap.
SWAP = {1: (700, 340, -60), 2: (560, 460, 0)}


def tint(j, active):
    if j in CROSS and active:
        return RIGHT if CROSS[j][0] > START[j][0] else LEFT
    return DYE


FOLLOW = "#F4F7FF"  # the two particles we follow once the colour is even


def place(j, k, swap=0, even=False):
    """Where particle j is after crossing progress k and swap progress.
    Even mode is a later moment: five dye particles on each side."""
    x, y = START[j]
    if even and j == 0:
        x, y = 930, 350
        k = 1
    if j in CROSS:
        ex, ey, delay = CROSS[j]
        u = ease(min(1, max(0, (k - delay) / 0.62)))
        x, y = x + (ex - x) * u, y + (ey - y) * u - 46 * sin(pi * u)
    if swap and j in SWAP:
        ex, ey, arc = SWAP[j]
        u = ease(swap)
        x, y = x + (ex - x) * u, y + (ey - y) * u + arc * sin(pi * u)
    return x, y


def divider(s, box=TANK):
    for y in range(box[1] + 16, box[3] - 16, 26):
        s.d.line((640, y, 640, y + 13), (255, 255, 255), 4)


def counts(s, xs):
    left = sum(x < 640 for x in xs)
    look.pill(s, 377, 156, f"{left} dye particles", "#FFFFFF", 30)
    look.pill(s, 903, 156, f"{len(xs) - left} dye particles", "#FFFFFF", 30)


def chamber(s, t, k, swap=None, highlight=False, counting=False, trails=False, even=False):
    look.tank(s, TANK)
    divider(s)
    xs = []
    for j in range(10):
        x, y = place(j, k, swap or 0, even)
        if trails and j in CROSS and k > CROSS[j][2]:
            colour = tint(j, True)
            sx, sy = START[j]
            if abs(x - sx) > 40:
                look.arrow(s, (sx, sy), (x - (22 if x > sx else -22), y), colour, 6, 20)
        x += 5 * sin(t * 3 + j)
        y += 4 * cos(t * 4 + j)
        xs.append(x)
        if highlight and j < 8 and t > j * 0.33:
            look.glow(s, x, y, 62, "#FFE27A", 0.9)
        colour = DYE
        if even:
            if swap is not None and j in SWAP:
                colour = FOLLOW  # the narration follows "the two white particles"
        elif j in CROSS and k > CROSS[j][2]:
            colour = tint(j, True)
        if colour != DYE:
            look.glow(s, x, y, 58, "#FFFFFF" if colour == FOLLOW else colour, 0.55)
        look.sphere(s, x, y, 30, colour)
        if counting and t >= 4 + j * 0.43 and j < 10:
            s.text(x, y + 1, str(j % 8 + 1) if j < 8 else str(j - 7), 28, WHITE)
    mid_swap = swap is not None and 0 < swap < 1
    if (not counting or t >= 8.2) and not mid_swap:
        counts(s, xs)
    return xs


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
    look.tank(s, TANK)


def motion(s, t):
    water(s)
    path = [random_path(j / 24, 3) for j in range(int(t * 24) + 1)]
    if len(path) > 1:
        o = s.overlay()
        tail = path[-100:]
        for i in range(1, len(tail)):
            o.line((*tail[i - 1], *tail[i]), (255, 255, 255, int(40 + 200 * i / len(tail))), 5)
    look.glow(s, *path[-1], 60, "#FFFFFF", 0.5)
    look.sphere(s, *path[-1], 24, DYE)
    look.caption(s, "Random motion changes direction.")


def concentration(s, t):
    chamber(s, t, 0, counting=True)
    look.caption(s, "Concentration = amount per unit volume", size=36)


def ask(s, t):
    chamber(s, t, 0)
    look.caption(s, "Same volume. Different amounts of dye.")


def explain(s, t):
    chamber(s, t, 0, highlight=True)
    look.caption(s, "Equal volumes. More dye on the left.")


def cross(s, t):
    k = tween(t, 3, 9, 0, 1)
    xs = chamber(s, t, k, trails=True)
    went_right = sum(1 for j in (3, 7, 2) if xs[j] > 640)
    went_left = 1 if xs[8] < 640 else 0
    if k == 0:
        look.caption(s, "Watch both directions.")
    else:
        look.pill(s, 470, 596, f"{went_right} crossed right", RIGHT, 34)
        look.pill(s, 840, 596, f"{went_left} crossed left", LEFT, 34, WHITE)


def tally(s, t):
    look.card(s, (150, 180, 1130, 540), "#FFFFFF", 30, 0.0, 12)
    for j in range(3):
        x = 380 + j * 190
        look.sphere(s, x, 262, 32, RIGHT)
        look.arrow(s, (x - 40, 318), (x + 40, 318), RIGHT, 6, 18)
    look.sphere(s, 380, 432, 32, LEFT)
    look.arrow(s, (420, 488), (340, 488), LEFT, 6, 18)
    s.text(230, 262, "Right", 32)
    s.text(230, 432, "Left", 32)
    if t > 2:
        k = tween(t, 2, 3.5, 0, 1)
        s.d.line((380, 300, 380, 300 + 100 * k), INK, 6)
    if t > 5:
        s.text(840, 432, "2 more went right.", 40)
    look.caption(s, "Net movement means the overall change.")


def check(s, t):
    look.pill(s, 640, 262, "6 dye particles go right", RIGHT, 34)
    look.pill(s, 640, 382, "2 dye particles go left", LEFT, 34, WHITE)
    look.caption(s, "Find the net movement.", 530, 42)
    s.text(640, 612, "Pair off opposite journeys.", 34)


def feedback(s, t):
    look.card(s, (150, 180, 1130, 520), "#FFFFFF", 30, 0.0, 12)
    for row, n in enumerate([6, 2]):
        s.text(240, 268 + row * 151, ["Right", "Left"][row], 34)
        for j in range(n):
            look.sphere(s, 384 + j * 128, 268 + row * 151, 34, [RIGHT, LEFT][row])
    for j in range(2):
        if t > 1.5 + j * 2:
            s.d.line((384 + j * 128, 312, 384 + j * 128, 375), INK, 6)
    if t > 5:
        look.caption(s, "6 right  −  2 left  =  4 right", size=40)


def concept(s, t):
    chamber(s, t, tween(t, 4, 10, 0, 1), trails=True)
    look.caption(s, "Net movement: higher to lower concentration", 586, 34)
    s.text(640, 648, "caused by random motion", 32)


def transfer(s, t):
    chamber(s, t, 1, even=True)
    look.caption(s, "Have the particles stopped moving?")


def balanced(s, t):
    chamber(s, t, 1, tween(t, 2, 7, 0, 1), even=True)
    look.caption(s, "On average, as many cross each way.")


def reverse(reveal):
    def paint(s, t):
        # Mirror the crowded half to the right without mirroring any text.
        look.tank(s, TANK)
        divider(s)
        k = tween(t, 1, 7, 0, 1) if reveal else 0
        for j in range(10):
            x, y = place(j, k)
            x = 1280 - x + 5 * sin(4 * t + j)
            y += 7 * cos(3 * t + j)
            odd = reveal and j == 8 and k > 0.1
            if odd:
                look.glow(s, x, y, 58, RIGHT, 0.6)
            look.sphere(s, x, y, 28, RIGHT if odd else "#8A7BD8")
        if reveal:
            x = tween(t, 4, 6, 795, 475)
            if x < 791:
                look.arrow(s, (795, 562), (x, 562), INK, 7, 24)
        look.caption(
            s,
            "Overall: left. One particle can still go right."
            if reveal
            else "Which way overall? Can any go back?",
            632 if reveal else 596,
            34 if reveal else 38,
        )

    return paint


def spread(s, t):
    water(s)
    for j in range(120):
        x, y = random_path(4 * t, j)
        look.sphere(s, x, y, 10, DYE, light=False)
    look.caption(s, "Time sped up   •   Only dye shown", size=34)


SCENES = [
    beat("smell", 5.5),
    beat("air", 6.2),
    Scene(
        "A drop of dye in still water",
        14,
        pipette,
        look.STUDIO,
        "A drop of dye starts at one end of a narrow tank. Nobody stirs. Could the colour reach the other end? What might make it move?",
        4,
        hint="Think about what is moving even when there is no current.",
    ),
    Scene(
        "A closer look",
        11,
        collision,
        look.STUDIO,
        "Zoom in. Even in still water, water molecules move. Watch these blue molecules bump into the pink dye particle. Each knock changes its direction. This is a simplified view.",
    ),
    Scene(
        "Follow just one dye particle",
        10,
        motion,
        look.STUDIO,
        "Trace the pink particle's path with your finger. Sometimes it goes back on itself. We call this random motion. So how can the colour spread overall?",
    ),
    beat("riddle", 5.5),
    Scene(
        "Where is the dye crowded?",
        11,
        concentration,
        look.STUDIO,
        "Let's count just the dye particles. That dotted line is imaginary. It splits the water into two equal volumes. Concentration tells us how much dye there is per unit of volume.",
    ),
    Scene(
        "Compare equal volumes",
        4,
        ask,
        look.STUDIO,
        "Compare the two sides. Same volume of water, different amounts of dye.",
    ),
    Scene(
        "Eight compared with two",
        10,
        explain,
        look.STUDIO,
        "The left has the higher concentration. It holds eight dye particles in the same space that holds two on the right. That also gives more particles a chance to cross from the left.",
    ),
    Scene(
        "One possible exchange",
        12,
        cross,
        look.STUDIO,
        "Let's slow things down and watch both directions. Three dye particles happen to cross to the right. One crosses to the left. Next time the numbers could be different.",
    ),
    beat("cross", 3.5),
    Scene(
        "What counts as overall?",
        10,
        tally,
        look.STUDIO,
        "Match one journey to the right with one to the left. Those two balance. That leaves two more going right. We call that overall change the net movement.",
    ),
    Scene(
        "Another moment in a tank",
        4,
        check,
        look.STUDIO,
        "Try a different count. Six go right and two go left. Let's find the net movement.",
    ),
    Scene(
        "Match opposite journeys",
        10,
        feedback,
        look.STUDIO,
        "Pair off two going right with the two going left. That leaves four going right. Eight is the total number of crossings. Four to the right is the net movement.",
    ),
    Scene(
        "Diffusion",
        12,
        concept,
        look.STUDIO,
        "The dye has no preferred direction. But more particles start on the crowded side. Random motion produces a net movement from higher to lower concentration. That's diffusion.",
    ),
    Scene(
        "Back to the tank",
        11,
        spread,
        look.STUDIO,
        "Back to our tank. We've sped up the motion and hidden the water. Each dye particle moves randomly. Together, the particles spread through the water without stirring.",
    ),
    Scene(
        "Now the colour looks even",
        4,
        transfer,
        look.STUDIO,
        "Here is a snapshot taken later. Five dye particles on each side: the colour looks even. Someone says the particles must have stopped.",
    ),
    Scene(
        "Movement continues",
        10,
        balanced,
        look.STUDIO,
        "They still move. Follow the two white particles. Over time, about as many cross each way. There is no net movement on average, so the colour stays even.",
    ),
    Scene(
        "Try a gas instead",
        17,
        reverse(False),
        look.STUDIO,
        "Imagine scent particles in still air. The two halves have equal volumes. The scent is more concentrated on the right. Predict the net direction. Could an individual particle move the other way?",
        5,
        hint="Separate what one particle can do from what happens to the group.",
    ),
    Scene(
        "Overall and individual motion",
        12,
        reverse(True),
        look.STUDIO,
        "The net movement is to the left, from the higher concentration towards the lower one. An individual particle can still go right. Random motion explains both observations.",
    ),
    beat("finish", 6.5),
    beat("current", 6.8),
]
