"""Junior Cycle science, Biological World 7. A tomato's sugar traced backwards."""

from math import cos, pi, sin
from pathlib import Path

from dialogue import turn
from effects import along, cutaway, flow, oval, sky, star
from lessons.sunlight_practice import PRACTICE  # noqa: F401
from motion import CREAM, GOLD, INK, MINT, ROSE, WHITE, tween

DRAWING_INPUTS = ("assets/chloroplast-turn.webp",)


def shot(key, title, text, learner=False, think=0, hint="", cue=""):
    return turn(
        title,
        lambda s, t: draw(s, t, key, title),
        text,
        learner=learner,
        think=think,
        hint=hint,
        cue=cue,
        full_bleed=True,
        visual_key=key,
        seconds=13 if key == "recipe" else 4 + think,
    )


SCENES = [
    shot(
        "sweet",
        "A sweet mystery",
        "This tomato tastes sweet. But all I gave the plant was water! Where did the sugar come from?",
        True,
        cue="theme",
    ),
    shot(
        "guess",
        "Where did the sugar come from?",
        "Did the roots collect sugar from the soil? Or did the plant make it? Pick one and say why.",
        think=4,
        hint="Think about what the roots take in when you water a plant.",
    ),
    shot(
        "roots",
        "Follow the water",
        "The plant makes its own sugar. | Watch the blue water enter the roots. | It travels up tiny tubes in the stem, all the way to a leaf. Water is one of the ingredients.",
    ),
    shot(
        "missing",
        "What else goes in?",
        "Hang on. Sugar contains carbon. There's no carbon in water. Where does the plant get it?",
        True,
    ),
    shot(
        "pore",
        "A doorway in the leaf",
        "Let's zoom in under the leaf. See that tiny opening? It's called a stoma. | Carbon dioxide gas from the air slips through. That's where the carbon comes from.",
    ),
    shot(
        "light",
        "What does light bring?",
        "So the leaf has water and carbon dioxide. Does sunlight bring another ingredient, or does it supply energy?",
        True,
        4,
        "Think about what a solar panel gets from the sun.",
    ),
    shot(
        "cell",
        "Inside a leaf cell",
        "Light supplies energy. Inside a leaf cell are tiny green structures called chloroplasts. | A green pigment inside them, called chlorophyll, captures light energy.",
    ),
    shot(
        "join",
        "Two materials and one energy source",
        "Watch the blue water and purple carbon dioxide. | Using energy from light, the plant rearranges atoms from these materials to make a sugar called glucose. | Oxygen is released too. This is a simplified model.",
    ),
    shot(
        "return",
        "Photosynthesis",
        "That process is called photosynthesis. The plant can use the sugar to grow. | It can also transport sugar from the leaf to the fruit. That's why our tomato tastes sweet.",
        cue="pop",
    ),
    shot(
        "off",
        "The only lamp goes out",
        "What if I switch off the only light? There's still water and carbon dioxide. Can photosynthesis keep going in the dark? Why?",
        True,
        5,
        "Which job was the lamp doing?",
    ),
    shot(
        "dark",
        "What is missing?",
        "No. Both materials are still here, but there's no light energy to drive the change. The plant can still use sugar it made earlier.",
    ),
    shot(
        "recall",
        "Rebuild the recipe",
        "The light is back. We have water. Which gas must enter the leaf? And what does it supply?",
        think=4,
        hint="What does sugar contain that water doesn't?",
    ),
    shot(
        "recipe",
        "Read the word equation",
        "Carbon dioxide supplies carbon. Water and carbon dioxide are the materials. Light supplies the energy. | The products are glucose and oxygen.",
    ),
    shot(
        "pond",
        "Would a brighter lamp help?",
        "Here's a pond plant. It has light and water, but no carbon dioxide it can use. Could a brighter lamp alone keep photosynthesis going? Explain.",
        think=5,
        hint="Which job can the lamp do? Which job needs a material?",
    ),
    shot(
        "restore",
        "Energy cannot replace carbon",
        "No. More light can supply more energy, but it can't supply carbon. | Now let's put carbon dioxide back. With both materials and light, the plant can make sugar again.",
    ),
    shot(
        "finish",
        "Mystery solved!",
        "I've got it! Water and carbon dioxide give the plant the materials. Light gives it energy to make sugar. And the roots didn't dig up a single spoonful!",
        True,
        cue="resolve",
    ),
]

JADE = "#094E46"
BLUE = "#43CDFC"
PURPLE = "#BA96FF"
LIME = "#CCF853"
NIGHT = "#092D43"
MODEL = Path(__file__).resolve().parents[1] / "assets/chloroplast-turn.webp"


def leaf(s, x, y, k, h=1):
    def p(u, v):
        return x + k * h * (u + 0.19 * v), y + k * (v - 0.36 * u)

    def edge(j, d):
        return p(
            j * 2.7, d * 81 * sin(pi * j / 100) ** 0.82 * (1 + 0.06 * sin(j * 0.44))
        )

    for d, c in ((1, "#108564"), (-1, "#39C570")):
        s.d.polygon(
            [p(0, 0)] + [edge(j, d) for j in range(101)], c, JADE, max(1, int(3 * k))
        )
        for j in range(10, 80, 14):
            s.d.line([p(2.7 * j, 0), edge(j + 12, d)], "#9FED96", max(1, int(3 * k)))
    s.d.line([p(0, 0), p(267, 0)], "#CEF590", max(2, int(5 * k)))


def tomato(s, x, y, r):
    for dx, dy, k, c in [
        (0, 0, 1, INK),
        (0, 0, 0.974, "#C2244D"),
        (-0.055, -0.09, 0.89, "#FF4E48"),
        (-0.16, -0.24, 0.67, "#FF654F"),
    ]:
        oval(s, x + dx * r, y + dy * r, r * k, r * k * 0.94, c)
    oval(s, x - 0.48 * r, y - 0.41 * r, 0.17 * r, 0.12 * r, "#FFB99A")
    oval(s, x - 0.24 * r, y - 0.54 * r, 0.053 * r, 0.046 * r, CREAM)
    for i in range(5):
        a = i * 2 * pi / 5
        s.d.polygon(
            [
                (x, y - r * 0.79),
                (x + r * 0.25 * cos(a - 0.74), y - r * 0.79 + r * 0.17 * sin(a - 0.74)),
                (x + r * 0.71 * cos(a), y - r * 0.79 + r * 0.34 * sin(a)),
                (x + r * 0.28 * cos(a + 0.74), y - r * 0.79 + r * 0.16 * sin(a + 0.74)),
            ],
            JADE,
        )
    s.d.line(
        [(x, y - r * 0.77), (x + r * 0.13, y - r * 1.16)],
        "#178359",
        max(3, int(0.1 * r)),
    )


def bee(s, x, y, t):
    y += 12 * sin(t * 3)
    for d in (-1, 1):
        oval(s, x + d * 64, y - 80, 48, 57 + 16 * sin(t * 12), WHITE, INK, 5)
        oval(s, x + d * 64, y - 80, 32, 38, "#B7EDFF")
    oval(s, x, y + 29, 97, 103, INK)
    for j in range(2):
        oval(s, x, y + 50 * j + 32, 89 - j * 15, 23, GOLD)
    oval(s, x, y - 21, 115, 100, GOLD, INK, 6)
    for d in (-1, 1):
        s.d.line((x + d * 37, y - 104, x + d * 66, y - 147), INK, 6)
        s.dot(x + d * 66, y - 147, 12, INK)
        oval(s, x + d * 74, y + 1, 19, 10, "#FC9367")
        eye = 3 if t % 2.9 < 0.13 else 21
        oval(s, x + d * 46, y - 32, 14, eye, INK)
        if eye > 3:
            oval(s, x + d * 46 - 3, y - 39, 5, 6, WHITE)
        oval(s, x + d * 77, y + 68 + 8 * sin(t * 5 + d), 23, 27, GOLD, INK, 5)
    oval(s, x, y + 6, 21, 6 + abs(sin(t * 11)) * 15, INK)
    oval(s, x, y + 10, 11, 4, ROSE)


def orchard(s, t, key):
    sky(s, "#61DBEA", "#FFF9C9")
    for j in range(4):
        x = j * 410 - 50 + t * 8
        for i in range(3):
            oval(s, x + 53 * i, 165 + 65 * (j % 2), 68, 34 + (i % 2) * 18, CREAM)
    for j in range(6):
        oval(s, j * 305, 690 + 50 * sin(j), 368, 292, "#64C69A" if j % 2 else "#3AAB87")
    for j in range(3):
        leaf(s, 320 + j * 335, 751, 0.92, -1 if j % 2 else 1)
    if key in ("sweet", "finish", "missing"):
        s.d.line([(308, 0), (293, 149), (340, 252)], JADE, 21)
        leaf(s, 300, 155, 0.75, -1)
        leaf(s, 300, 155, 0.83)
        tomato(s, 318, 370, 145 + 12 * sin(t * 0.9))
        bee(s, 958, 355, t)
        for x, y in [(531, 301), (577, 416), (113, 351)]:
            star(s, x, y, 17 + 11 * sin(t * 4 + x), WHITE)
    else:
        s.d.rectangle((0, 470, 1280, 720), "#844439")
        s.d.rectangle((0, 470, 1280, 494), "#AB5B3B")
        for j in range(50):
            oval(s, (j * 179) % 1280, 500 + (j * 57) % 124, 10, 5, "#CF8354")
        for h in [-1, 1]:
            for j in range(3):
                x = 640 + h * (76 + j * 115)
                route = [
                    (640, 461),
                    (640 + h * 42, 505),
                    (x, 532 + j * 15),
                    (x + h * 55, 601),
                ]
                s.d.line(route, "#FFCE88", 9)
                s.d.line([route[2], (x - h * 12, 597)], "#FFCE88", 5)
        s.d.line((640, 472, 640, 207), JADE, 22)
        leaf(s, 640, 237, 0.89)
        leaf(s, 640, 316, 1.08, -1)
        s.d.line((640, 267, 771, 292), JADE, 11)
        tomato(s, 766, 365, 76)
        if key == "roots":
            route = [
                (314, 591),
                (334, 561),
                (598, 505),
                (640, 461),
                (640, 238),
                (849, 161),
            ]
            s.d.line(route, JADE, 13)
            for i in range(6):
                u = tween(
                    t, s.beat(1, 1.7) + 0.51 * i, s.beat(2, 4.1) + 2.5 + 0.51 * i, 0, 1
                )
                if 0 < u < 1:
                    x, y = along(route, u)
                    s.dot(x, y, 16, BLUE)
            s.badge(246, 403, "Water", BLUE)
            if t > 5:
                s.badge(1000, 244, "Leaf", LIME)
        if key == "return":
            path = [(840, 165), (640, 237), (640, 267), (771, 292), (767, 361)]
            for j in range(3):
                u = tween(
                    t, s.beat(1, 2) + j * 1.25, s.beat(1, 2) + 3.3 + j * 1.25, 0, 1
                )
                if 0 < u < 1:
                    s.d.regular_polygon((*along(path, u), 21), 6, 30, GOLD, INK, 3)
            s.badge(1030, 286, "Sugar", GOLD)


def micro(s, t, key):
    sky(s, "#0C3B50", "#11635F")
    for j in range(37):
        x = (j * 311) % 1300 + 10 * sin(t + j)
        y = 114 + (j * 67) % 445 + 8 * cos(t + j)
        oval(s, x, y, 6 + j % 9, 6 + j % 9, "#19686A")
    if key == "pore":
        k = tween(t, 0.3, 2, 0, 1)
        if k < 1:
            leaf(s, 296 - 434 * k, 476 + 131 * k, 2.4 + 3 * k)
        else:
            for j in range(11):
                a = j * 2 * pi / 11
                oval(
                    s,
                    642 + 348 * cos(a),
                    359 + 199 * sin(a),
                    120,
                    65,
                    "#258264",
                    JADE,
                    4,
                )
            for d in [-1, 1]:
                h = tween(t, 2, 4, 0, 58)
                for i in range(51):
                    a = i * pi / 50
                    x = 640 + d * (62 + (65 + h) * sin(a))
                    y = 355 - 147 * cos(a)
                    oval(s, x, y, 62, 54, "#67CD74")
                    oval(s, x, y - 6, 50, 43, "#9BE578")
                for i in range(7):
                    a = i * pi / 6
                    oval(
                        s,
                        640 + d * (65 + (65 + h) * sin(a)),
                        349 - 149 * cos(a),
                        15,
                        10,
                        "#248D5F",
                    )
            s.badge(281, 359, "Stoma", LIME)
            s.d.line((367, 359, 612, 359), WHITE, 4)
            oval(s, 612, 359, 7, 7, WHITE)
            if t > s.beat(1, 4.5):
                s.badge(988, 186, "Carbon dioxide", PURPLE)
                flow(
                    s,
                    [(864, 196), (683, 257), (640, 347), (640, 404)],
                    t - s.beat(1, 4.5),
                    PURPLE,
                    4,
                    19,
                    2.8,
                )
    elif key == "cell":
        if t < 3.8:
            s.panel(256, 160, 768, 373, "#6EB85B", 95)
            s.panel(279, 182, 722, 329, "#C4F9B6", 84)
            oval(s, 640, 346, 253, 115, "#95DFD1")
            for j in range(12):
                a = j * pi / 6
                x, y = 640 + 294 * cos(a), 346 + 129 * sin(a)
                oval(s, x, y, 48, 25, "#148060", JADE, 4)
                for n in range(3):
                    oval(s, x - 20 + n * 20, y, 7, 12, "#8ED950")
            r = tween(t, 1.5, 3.8, 56, 110)
            s.d.ellipse((936 - r, 346 - r, 936 + r, 346 + r), outline=GOLD, width=7)
        else:
            cutaway(s, MODEL, t - 3.8, 640, 342)
            s.badge(230, 260, "Chloroplast", LIME)
            if t > s.beat(1, 6):
                rays(s, t, 965, 123, 740, 302)
                s.badge(1028, 490, "Light energy", GOLD)
    else:
        recipe(s, t, key)


def rays(s, t, x, y, xx, yy):
    for i in (-1, 0, 1):
        for j in range(3):
            u = (t * 0.92 + j / 3) % 1
            v = min(1, u + 0.19)
            s.d.line(
                (
                    x + 22 * i + (xx - x) * u,
                    y + (yy - y) * u,
                    x + 22 * i + (xx - x) * v,
                    y + (yy - y) * v,
                ),
                GOLD,
                6,
            )


def carbon(s, t):
    # Track one selected carbon atom through the overall change.
    u = tween(t, 1.5, 8, 0, 1)
    x, y = along([(405, 443), (517, 443), (636, 364), (795, 273), (898, 273)], u)
    if t < 2.6:
        for i in (-1, 1):
            s.dot(x + i * 34, y, 18, ROSE)
    if t > 7.5:
        for i in range(1, 6):
            a = pi + i * pi / 3
            s.dot(935 + 37 * cos(a), 273 + 37 * sin(a), 15, PURPLE)
        # A tally of atoms, not a structural formula. Track the hydrogen from water.
        for j in range(6):
            a = pi / 6 + j * pi / 3
            s.dot(935 + 55 * cos(a), 273 + 55 * sin(a), 10, ROSE)
        for j in range(12):
            a = j * pi / 6
            p = tween(t, 7.5 + j * 0.06, 8.5 + j * 0.06, 0, 1)
            hx, hy = along(
                [(734, 314), (824, 249), (935 + 73 * cos(a), 273 + 73 * sin(a))], p
            )
            oval(s, hx, hy, 8, 8, BLUE)
    s.dot(x, y, 23, PURPLE)
    s.text(x, y - 2, "C", 30)
    s.text(
        640,
        515,
        "Water supplies hydrogen for glucose."
        if t >= 8.4
        else "Follow one carbon atom into glucose",
        36,
        WHITE,
    )


def recipe(s, t, key):
    dark = key in ("off", "dark")
    hide = key == "recall"
    if key == "off" and t < 1.6:
        dark = False
    for i, (y, label, c) in enumerate(
        [(273, "Water", BLUE), (443, "?" if hide else "Carbon dioxide", PURPLE)]
    ):
        s.badge(226, y, label, c)
        if not (hide and i) and not (key == "join" and i):
            flow(s, [(393, y), (516, y), (638, 360)], t, c, 4, 14, 2.6)
    if not dark:
        s.badge(640, 177, "Sunlight" if key == "light" else "Light energy", GOLD)
        rays(s, t, 640, 220, 640, 277)
    else:
        s.badge(640, 177, "Light off", "#AFBDCE")
    oval(s, 640, 362, 113, 83, JADE, LIME, 5)
    leaf(s, 571, 386, 0.53)
    if key == "light":
        bee(s, 977, 349, t)
    if key in ("join", "recipe"):
        for i, (y, label, c) in enumerate(
            [(273, "Glucose", GOLD), (443, "Oxygen", MINT)]
        ):
            start = ([6.7, s.beat(2, 8.2)] if key == "join" else [s.beat(1, 5.8)] * 2)[
                i
            ]
            if t > start:
                if i or key != "join":
                    flow(s, [(750, 361), (854, y), (955, y)], t, c, 3, 13, 2.4)
                s.badge(1091, y, label, c)
    if key == "join" and t > 4:
        for j in range(8):
            a = pi * j / 4
            star(
                s, 640 + 126 * cos(a), 362 + 97 * sin(a), 11 + 6 * sin(4 * t + j), GOLD
            )
    if key == "join":
        carbon(s, t)
    if key == "recipe" and t > 4.5:
        s.text(640, 513, "Water + carbon dioxide  make  glucose + oxygen", 37, WHITE)


def pond(s, t, key):
    sky(s, "#5E77BA", "#8FE7DC")
    s.panel(133, 247, 1014, 332, "#CBFFFF", 40)
    for i, c in enumerate(["#37C4CB", "#2295B6", "#155D89"]):
        s.d.polygon(
            [(143, 564)]
            + [
                (x, 291 + 75 * i + 8 * sin(0.019 * x + t * 2 + i))
                for x in range(143, 1138, 4)
            ]
            + [(1137, 564)],
            c,
        )
    on = key == "restore"
    brightness = tween(t, 1, 3, 0, 1) if on else 0
    s.d.polygon(
        [
            (537, 218),
            (743, 218),
            (912 + 75 * brightness, 559),
            (368 - 75 * brightness, 559),
        ],
        "#E1F7A4" if brightness > 0.55 else "#85D6BC",
    )
    if on:
        for i in range(-3, 4):
            s.d.line((640 + i * 24, 227, 640 + i * 61, 227 + brightness * 208), GOLD, 4)
    oval(s, 640, 216, 78, 26, GOLD)
    s.d.polygon([(562, 146), (718, 146), (767, 215), (513, 215)], INK)
    s.d.line((640, 99, 640, 148), INK, 11)
    for j in range(44):
        oval(
            s,
            157 + 22 * j,
            551 + 7 * sin(j),
            18,
            14,
            ["#9889AD", "#515085", "#F4AD89"][j % 3],
            INK,
        )
    for j in range(5):
        x = 485 + j * 74
        for i in range(6):
            y = 534 - i * 31 + 12 * sin(j)
            xx = x + 11 * sin(t + i * 0.6 + j)
            s.d.line((x, 543, xx, y), JADE, 6)
            leaf(s, xx, y, 0.26, (-1) ** i)
    back = on and t > s.beat(1, 4.8)
    s.badge(
        955,
        309,
        "Dissolved carbon dioxide" if back else "No usable carbon dioxide",
        PURPLE,
    )
    if back:
        flow(s, [(934, 381), (783, 409), (648, 429)], t, PURPLE, 5, 14)
        if t > s.beat(1, 4.8) + 2:
            s.badge(329, 398, "Glucose", GOLD)
            for j in range(3):
                x, y = along(
                    [(650, 427), (447, 420)],
                    ((t - s.beat(1, 4.8) - 2) * 0.4 + j / 3) % 1,
                )
                s.d.regular_polygon((x, y, 15), 6, 30, GOLD, INK, 3)


CAPTIONS = {
    "sweet": "Where did the sugar come from?",
    "guess": "Collected by roots or made by the plant?",
    "roots": "Water travels up the stem to a leaf.",
    "missing": "Where does the carbon come from?",
    "pore": "Carbon dioxide enters through tiny pores.",
    "light": "Another ingredient or a source of energy?",
    "cell": "Chlorophyll captures light energy.",
    "join": "Light powers the change.  •  Simplified model",
    "return": "Sugar travels from the leaf to the fruit.",
    "off": "Can the plant keep making sugar in the dark?",
    "dark": "The materials are here. Light energy is missing.",
    "recall": "Name the gas. What does it supply?",
    "recipe": "Glucose is a sugar.",
    "pond": "No usable carbon dioxide. Can extra light help?",
    "restore": "Light provides energy. Carbon dioxide supplies carbon.",
    "finish": "The plant makes its own sugar!",
}


def draw(s, t, key, title):
    if key in ("guess", "sweet", "roots", "missing", "return", "finish"):
        orchard(s, t, key)
    elif key in ("pond", "restore"):
        pond(s, t, key)
    else:
        micro(s, t, key)
    s.panel(85, 30, 1110, 81, INK, 40)
    s.text(640, 67, title, 49, WHITE)
    s.panel(83, 568, 1114, 72, CREAM, 35)
    s.text(640, 601, CAPTIONS[key], 37)
    s.d.rectangle((0, 643, 1280, 720), CREAM)
