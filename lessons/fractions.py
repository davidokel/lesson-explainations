"""Primary maths. Keep the whole and the shaded extent invariant."""

from lessons.bakery import beat
from lessons.cake import cut, fair, half, match, notation, predict
from lessons.fractions_practice import PRACTICE  # noqa: F401
from lessons.illustrations import fold, number_line, pizza
from motion import GOLD, INK, LILAC, MINT, WHITE, Scene, tween


def bar(s, y, count, shaded, cut=1):
    width = 864
    cell = width // count
    # The gold paper changes into equal tabs as the scissors pass.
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
                tip = y + 111 * cut
                for side in [-1, 1]:
                    s.d.line((x + side * 18, tip - 48, x - side * 9, tip + 9), INK, 7)
                    s.dot(x + side * 18, tip - 48, 13, "#FF6684")
                    s.dot(x + side * 18, tip - 48, 6, WHITE)
                s.dot(x, tip - 10, 6, GOLD)


def thirds(s, t):
    bar(s, 300, 3, 2, 0)
    s.badge(496, 218, "Two thirds")
    s.text(640, 507, "Split each third in two.", 42)
    s.text(640, 591, "How many pieces in the whole strip?", 41)


def six(s, t):
    bar(s, 300, 3, 2, tween(t, 1, 4, 0, 1))
    for j in range(6):
        if t > 3.9 + j * 0.38:
            s.badge(280 + 144 * j, 214, str(j + 1), MINT)
    s.text(640, 510, "Each third becomes two pieces.", 40)
    if t > 6.3:
        s.text(640, 593, "3 groups of 2 make 6 equal pieces.", 40)


def missing(s, t):
    bar(s, 300, 3, 2, 1)
    s.text(640, 501, "How many sixths are gold?")
    s.text(640, 593, "2/3 = ?/6", 49)


def answer(s, t):
    bar(s, 300, 3, 2, 1)
    for j in range(4):
        if t > 0.22 + j * 0.40:
            s.badge(280 + 144 * j, 214, str(j + 1), MINT)
    if t > 5:
        s.text(640, 508, "2/3 = 4/6", 50)
    s.text(640, 597, "Each gold third became two gold sixths.", 39)


SCENES = [
    beat("deal", 5),
    Scene(
        "Cake for two",
        13,
        fair,
        LILAC,
        "Imagine it's your birthday. You're sharing a cake with your best friend. Look at these two ways of cutting it. Which one is fair, [[A]] or [[B]]? Why?",
        3,
        hint="Would you be equally happy with either piece?",
    ),
    Scene(
        "Two pieces or two halves?",
        11,
        half,
        MINT,
        "[[A]] is fair. Both pieces are the same size. [[B]] has two pieces too, but one is bigger. Two halves must be equal. Let's call the gold half yours.",
        cue="pop",
    ),
    beat("bet", 4),
    Scene(
        "You keep all the gold",
        15,
        predict,
        LILAC,
        "Suppose I cut across the cake along the dotted line. You keep both gold pieces. Will you get more cake, less cake, or exactly the same amount? Why?",
        4,
        hint="Did anyone add or take away any cake?",
    ),
    Scene(
        "Watch what changes",
        11,
        cut,
        MINT,
        "Watch your gold half. Here comes the second cut. Now you have two pieces. But when we slide them back together, they fit exactly where your half was. No extra cake!",
    ),
    beat("fit", 4.5),
    Scene(
        "How do we write your share?",
        11,
        notation,
        MINT,
        "First count all the equal pieces. Four. That's the bottom number. How many are yours? Two. That's the top number. We say two quarters.",
    ),
    Scene(
        "Same size cakes, same share",
        10,
        match,
        MINT,
        "Imagine the same cake cut two ways. One half covers just as much as two quarters. We call these equivalent fractions. Equivalent means equal in value.",
        cue="pop",
    ),
    Scene(
        "Can we show it on paper?",
        9,
        fold,
        LILAC,
        "Let's change the shape. Fold a paper strip in the middle. The ends match. Just like the cake, one of the two equal parts is a half.",
    ),
    Scene(
        "Where is one half?",
        10,
        number_line,
        LILAC,
        "Imagine walking half the distance from zero to one. Now travel two quarters instead. You reach exactly the same point. That's what equivalent means.",
    ),
    Scene(
        "Try one step",
        13,
        thirds,
        LILAC,
        "Now two thirds are gold. Imagine splitting every third in two. First, how many pieces will the whole bar have?",
        4,
        hint="Draw three equal parts. Make one extra cut in each.",
    ),
    Scene(
        "Count the whole first",
        11,
        six,
        MINT,
        "Each of the three sections splits into two. Count them with me. One, two, three, four, five, six. The pieces are called sixths.",
        cue="pop",
    ),
    Scene(
        "Now count your share",
        10,
        missing,
        LILAC,
        "Six pieces altogether. How many of those sixths are gold? Say the whole fraction.",
        3,
        hint="Count the gold pieces only. Keep the whole count underneath.",
    ),
    Scene(
        "Two groups of two",
        9,
        answer,
        MINT,
        "One, two, three, four. Two gold thirds give us four gold sixths. We split every piece, so both numbers doubled.",
        cue="pop",
    ),
    Scene(
        "Your turn with a pizza",
        17,
        pizza(False),
        LILAC,
        "Three of the four equal slices have tomato. Imagine cutting every slice in half. How many eighths will have tomato? Explain why. Pause if you'd like more time.",
        5,
        hint="Mark each old tomato slice with two small dots.",
    ),
    Scene(
        "Four quarters become eight eighths",
        11,
        pizza(True),
        MINT,
        "Now each slice becomes two smaller ones. Three pairs of slices have tomato. That's six out of eight. Three quarters and six eighths describe the same share of this pizza.",
    ),
    beat("party", 5.2),
]
