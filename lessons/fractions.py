"""Primary maths. Keep the whole and the shaded extent invariant."""

from lessons.bakery import beat
from lessons.cake import cut, fair, half, match, notation, predict
from lessons.fractions_practice import PRACTICE  # noqa: F401

AGE = "middle"
from lessons.illustrations import fold, number_line, pizza
from motion import GOLD, INK, LILAC, MINT, WHITE, Scene, tween


def bar(s, y, count, shaded, cut=1):
    from kit import look

    width = 864
    cell = width // count
    # A lit paper strip: soft shadow, gold share, fine folds between parts.
    look.shadow(s, (208, y, 208 + width, y + 112), 18)
    s.d.rounded_rectangle((208, y, 208 + width, y + 112), 18, WHITE, look.edge(WHITE), 2)
    s.d.rounded_rectangle((208, y, 208 + shaded * cell, y + 112), 18, GOLD)
    # Keep the end of the selected region square.
    s.d.rectangle((208 + shaded * cell - 22, y, 208 + shaded * cell - 1, y + 111), GOLD)
    s.d.rectangle((216, y + 4, 208 + shaded * cell - 8, y + 26), "#FFE48F")
    for j in range(1, count):
        x = 208 + j * cell
        s.d.line((x, y, x, y + 111), INK, 5)
    if cut > 0:
        for j in range(count):
            x = 208 + cell * (j + 0.5)
            s.d.line((x, y, x, y + 111 * cut), INK, 4)
            if cut < 1:
                tip = y + 111 * cut
                for side in [-1, 1]:
                    s.d.line((x + side * 18, tip - 48, x - side * 9, tip + 9), "#5A6378", 6)
                    look.sphere(s, x + side * 18, tip - 48, 12, "#FF6684")


def thirds(s, t):
    bar(s, 300, 3, 2, 0)
    s.badge(496, 218, "Two thirds")
    s.text(640, 507, "Split each third in two.", 42)
    s.text(640, 591, "Count the whole strip first.", 41)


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
    s.text(640, 501, "Count the gold sixths.")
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
        4,
        predict,
        LILAC,
        "Suppose I cut across the cake along the dotted line, and you keep both gold pieces. Two pieces sounds like more. Let's watch whether your share really changes.",
    ),
    Scene(
        "Watch what changes",
        11,
        cut,
        MINT,
        "Here comes the second cut, right along the dotted line. | Now you have two gold pieces. | But when we slide them back together, they fit exactly where your half was. No extra cake!",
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
        13,
        match,
        MINT,
        "Imagine the same cake cut two ways. One half covers just as much as two quarters. We call these equivalent fractions. Equivalent means equal in value. | But only for the same size cake. Half of a tiny cake is less than half of a huge one.",
        cue="pop",
    ),
    Scene(
        "Can we show it on paper?",
        12,
        fold,
        LILAC,
        "Let's change the shape. Fold a paper strip in the middle. The ends match, so each part is a half. Now fold it again, and open it up. Four equal quarters. And the gold half covers exactly two of them.",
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
        4,
        thirds,
        LILAC,
        "Now two thirds are gold. Let's split every third in two. Count the whole bar first.",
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
        4,
        missing,
        LILAC,
        "Six pieces altogether. Now count just the gold sixths.",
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
