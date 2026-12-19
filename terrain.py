"""Procedural terrain, moving sections and linked geographic views."""

from functools import lru_cache
from math import cos, sin, pi
from random import Random
from PIL import Image, ImageDraw
from effects import gradient, along, oval, flow
from motion import ease, Stage
from studio import Layout, arrow, camera

GOLD = "#ffda76"
ICE = "#94edff"
HOT = "#ff5c26"
ASH = "#33485d"
INK = "#0a1927"
W = "#f4fafb"


def reveal(d, path, f, c, w):
    if f <= 0:
        return
    if f >= 1:
        d.line(path, c, w, joint="curve")
        return
    d.line([along(path, k * f / 90) for k in range(91)], c, w, joint="curve")


@lru_cache(None)
def landscape(basalt):
    rng = Random(92)
    im = gradient("#152e49", "#ff9762" if not basalt else "#c7eded").copy()
    d = ImageDraw.Draw(im)
    for j, col in enumerate(["#596376", "#374457", "#202e40"]):
        path = [
            (x, 169 + 40 * j + 40 * sin(x / 97 + j) + rng.randint(-6, 6))
            for x in range(-10, 1300, 8)
        ]
        d.polygon(path + [(1300, 720), (0, 720)], col)
    if basalt:
        d.rectangle((0, 242, 1280, 720), "#296481")
        for _ in range(450):
            x, y = rng.randrange(1280), rng.randrange(244, 690)
            d.line(
                (x, y, x + rng.randrange(5, 72), y),
                rng.choice([ICE, "#437d93", "#245870"]),
                2,
            )
        # Projected hexagonal prisms with independently lit facets.
        for row in range(8):
            for k in range(12):
                x = k * 118 + 59 * (row % 2)
                y = (
                    430
                    + row * 49
                    - rng.randint(5, 72)
                    - max(0, 180 - abs(x - 870) * 0.43)
                )
                p = [
                    (x + 68 * cos(pi * (j + 0.5) / 3), y + 32 * sin(pi * (j + 0.5) / 3))
                    for j in range(6)
                ]
                for j, col in zip([-1, 0, 1], ["#354354", "#495865", "#263342"]):
                    a, b = p[j], p[j + 1]
                    d.polygon([a, b, (b[0], 800), (a[0], 800)], col, INK, 2)
                d.polygon(p, rng.choice(["#8c989e", "#b1bcc2", "#717f8a"]), INK, 3)
                d.line(p[:3], "#d9dcda", 3)
    else:
        for _ in range(9200):
            x, y = rng.randrange(1280), rng.randrange(300, 720)
            d.line(
                (x, y, x + int((y - 200) / 28), y - 2),
                rng.choice(["#141e2e", "#304055", "#263043"]),
                3,
            )
        d.polygon(
            [(30, 325), (380, 228), (560, 125), (711, 125), (925, 248), (1280, 314)],
            "#172233",
        )
        for _ in range(100):
            x = rng.randrange(560, 710)
            d.line(
                (
                    x,
                    130,
                    x + (x - 640) * 4 + rng.randrange(-30, 30),
                    rng.randrange(185, 302),
                ),
                "#293449",
                3,
            )
    return im


def intro(s, t, i):
    s.image.paste(landscape(i))
    if i:
        s.image.paste(camera(s.image, (880, 380), 1 + 0.15 * ease(t / 10)))
        return
    d = s.d

    def river(f):
        return 640 + f * (215 * sin(9 * f) - 80), 130 + 605 * f

    for j in range(155):
        f = j / 154
        x, y = river(f)
        r = 23 + f * f * 175 + 7 * sin(j * 0.65)
        oval(s, x, y, r, 8 + f * 17, "#a83122")
        oval(s, x, y, r * 0.8, 7 + f * 13, HOT)
    for k in range(230):
        f = (k * 0.618 + t * 0.066) % 1
        x, y = river(f)
        x += sin(k * 9.31) * (12 + 140 * f * f)
        oval(s, x, y, 4 + 22 * f * f, 1 + 4 * f, [GOLD, "#ff963d", "#661f21"][k % 3])
    for k in range(62):
        f = (t * 0.6 + k * 0.193) % 1
        x = 633 + sin(k) * 152 * f
        y = 132 - (50 + k % 71) * 4 * f * (1 - f)
        oval(s, x, y, 3, 5, GOLD if k % 2 else HOT)
    s.image.paste(camera(s.image, (640, 170), 1 + 0.16 * ease(t / 9)))


@lru_cache(None)
def chart(name):
    im = Image.open("assets/" + name + ".png").convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, 1280, 130):
        d.line((x, 0, x, 720), (195, 243, 249, 22), 2)
    for y in range(0, 720, 145):
        d.line((0, y, 1280, y), (195, 243, 249, 22), 2)
    return im


def atlas(s, t, i, l, b, c):
    d = s.d
    s.image.paste(chart("andes" if i == 14 else "atlantic"))
    if i == 14:
        l("South America", 790, 236)
        l("Nazca plate", 201, 296)
        coast = [(476, 110), (458, 175), (467, 242), (553, 328), (563, 402), (531, 586)]
        # The boundary is offshore: a trench just west of the coast.
        trench = [(x - 46, y) for x, y in coast]
        reveal(d, trench, ease(t / 3), GOLD, 10)
        l("Trench", 300, 520, trench[4])
        if t > 2:
            # The Andes are mountains on land, a little way inland.
            for x, y in coast[1:]:
                for dy in (-20, 22):
                    px, py = x + 46, y + dy
                    d.polygon([(px - 16, py + 12), (px, py - 16), (px + 16, py + 12)], ASH, W, 2)
            l("Andes", 830, 430, (611, 412))
        if t > b:
            arrow(d, (250, 384), (395, 384), W, 10)
            arrow(d, (760, 330), (650, 330), W, 10)
        return
    f = ease((t - b) / 2.3) if i == 2 else 0 if i == 20 else 1
    path = [
        (391, 720),
        (382, 628),
        (455, 565),
        (538, 458),
        (576, 395),
        (616, 307),
        (572, 259),
        (605, 224),
        (659, 199),
        (681, 152),
        (642, 132),
        (690, 52),
        (732, -9),
    ]
    reveal(d, path, f, GOLD, 9)
    if i != 20:
        l("Iceland", 407, 151, (596, 186))
        l("Ireland", 1015, 566, (934, 514))
    if i in (3, 21):
        if t > b or i == 21:
            arrow(d, (515, 371), (360, 371), W, 9)
            arrow(d, (642, 371), (797, 371), W, 9)
        l("North American plate", 249, 291, size=35)
        l("Eurasian plate", 984, 311, size=35)
        l("Mid-Atlantic Ridge", 294, 539, (507, 492), size=36)
    if i == 4:
        d.line((411, 184, 844, 184), W, 6)
        for x in [411, 844]:
            d.line((x, 169, x, 199), W, 6)


@lru_cache(None)
def section():
    im = gradient("#123753", "#ba5a37").copy()
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1280, 249), "#15364e")
    for j in range(2):
        p = [
            (x, 178 + j * 23 + sin(x * 0.016 + j) * 17 + sin(x * 0.061) * 6)
            for x in range(0, 1291, 7)
        ]
        d.polygon(p + [(1290, 260), (0, 260)], ["#345670", "#53788a"][j])
    d.rectangle((0, 231, 1280, 280), "#187aa3")
    rng = Random(28)
    for _ in range(3900):
        x, y = rng.randrange(1280), rng.randrange(275, 720)
        d.line(
            (x, y, x + rng.randrange(2, 16), y - 3),
            rng.choice(["#944b42", "#703e40", "#754144"]),
            2,
        )
    return im


def slab(d, p):
    d.polygon(p, ASH, INK, 4)
    d.line(p[: len(p) // 2], "#91a4b0", 10, joint="curve")


def cone(s, x, y, f):
    for k in range(7):
        h = (109 - 13 * k) * f
        w = (195 - 25 * k) * f
        s.d.polygon(
            [(x - w, y), (x - 20 * f, y - h), (x + 20 * f, y - h), (x + w, y)],
            ["#323744", "#665052"][k % 2],
        )
    s.d.line(
        [
            (x - 18 * f, y - 109 * f),
            (x + 18 * f, y - 109 * f),
            (x + 90 * f, y - 60 * f),
        ],
        HOT,
        9,
    )


def spread(s, t, i, l, b, c):
    d = s.d
    s.image.paste(section())
    if i in (5, 6):
        slab(d, [(0, 218), (1280, 218), (1280, 374), (0, 374)])
        reveal(
            d,
            [(640, 218), (610, 278), (656, 308), (620, 370)],
            ease(t / 2) if i == 5 else 1,
            INK,
            16,
        )
        if i == 6 or t >= 1.15:
            l("Crack", 390, 305, (612, 279))
        if i == 6 and t > b:
            l("Solid mantle", 652, 499, focus=True)
        return
    f = ease((t - b) / 2.5) if i == 7 else int(i >= 8)
    for side in (-1, 1):
        x = 640 + side * (7 + 48 * f)
        edge = 640 + side * 650
        slab(
            d,
            [
                (edge, 268),
                (640 + side * 188, 227),
                (x, 223),
                (x + side * 60, 315),
                (640 + side * 280, 363),
                (edge, 365),
            ],
        )
        if i in (4, 7, 8):
            arrow(
                d,
                (640 + side * (144 + 48 * f), 285),
                (640 + side * (300 + 48 * f), 285),
                W,
                9,
            )
    if i == 4:
        l("West", 125, 171)
        l("East", 1155, 171)
        l("Plate", 246, 310)
        if t > b:
            l("Mantle", 633, 484, focus=True)
        if t > c:
            l("Mostly solid rock", 632, 561)
    d.polygon(
        [
            (633 - 48 * f, 223),
            (647 + 48 * f, 223),
            (707 + 48 * f, 315),
            (573 - 48 * f, 315),
        ],
        "#794248",
    )
    if i in (7, 8, 9):
        y = 517 - f * 144
        if i != 9:
            for side in (-1, 1):
                x = 640 + side * 141
                arrow(d, (x, 314), (x, y + 3), GOLD, 8)
            l("Pressure falls" if f > 0.5 else "High pressure", 973, 471)
            l("Hot mantle", 287, 459, (569, y))
        oval(s, 640, y, 72, 72, "#78392f", GOLD, 5)
        for k in range(17):
            r = 13 * (k**0.5)
            x, z = 640 + r * cos(k * 2.4), y + r * sin(k * 2.4)
            melt = (i == 9 or (i == 8 and t > b + k * 0.09)) and k % 3 == 0
            oval(
                s,
                x,
                z,
                12,
                12,
                HOT if melt else "#b2775f",
                GOLD if melt else "#563939",
                2,
            )
        if i == 8 and t > c:
            l("Magma", 344, 553, (640, 373), True)
        if i == 9:
            p = [(640, 373), (621, 320), (654, 277), (640, 222)]
            reveal(d, p, ease((t - b) / 1.6), HOT, 22)
            l("Magma", 337, 446, (640, 370))
            if t > c:
                a = ease((t - s.beat(3, c + 3)) / 3)
                cone(s, 640, 223, a)
                d.line((640, 224, 640, 223 - 109 * a), HOT, 17)
                oval(s, 640, 222 - 109 * a, 24, 8, GOLD)
                l("Lava", 934, 170, (650, 219 - 109 * a), True)
    if i in (10, 11):
        a = ease((t - b) / 3) if i == 11 else 0
        if i == 11:
            for j in range(7):
                path = [
                    (640 + (j - 3) * 45, 734),
                    (640 + (j - 3) * 17, 472),
                    (640 + (j - 3) * 54, 329),
                ]
                flow(s, path, t, "#ff944b", 6, 10, 4)
            l("Hotspot", 276, 499, (588, 482))
        cone(s, 640, 225, 0.55 + a * 0.45)
        l("Sea level", 1032, 188, (940, 232))
        if a > 0.7:
            l("Thick crust", 967, 391, (722, 287))


def compare(s, t, i, l, b):
    """Two boundaries on the ground, seen from above at a slant, so every
    arrow lies along the ground and none can read as rock rising."""
    d = s.d
    f = ease(t / 4) if i == 12 else 1

    def ground(x, y, cx):
        # Gentle perspective: the far edge (top) is narrower and closer.
        k = 0.7 + 0.3 * (y - 190) / 330
        return cx + (x - cx) * k, 214 + (y - 190) * 0.8

    for j, cx in enumerate([325, 955]):
        for side in (-1, 1):
            u = cx + side * (121 + 34 * f * j)
            v = 350 + side * 40 * f * (1 - j)
            corners = [(u - 116, v - 126), (u + 116, v - 126), (u + 116, v + 126), (u - 116, v + 126)]
            d.polygon([ground(x, y, cx) for x, y in corners], "#4f6b5a", "#7f9c84", 3)
            # A few ground marks move with each plate so the motion reads as sliding.
            for dx, dy, r in ((-72, -88, 9), (52, -40, 6), (-30, 18, 5), (66, 64, 8), (-60, 96, 4), (8, -104, 4)):
                mx, my = u + dx, v + dy
                d.ellipse([*ground(mx - r * 1.6, my - r, cx), *ground(mx + r * 1.6, my + r, cx)], "#3e5a4a")
            arrow(
                d,
                ground(u - side * j * 55, v - side * (1 - j) * 64, cx),
                ground(u + side * j * 55, v + side * (1 - j) * 64, cx),
                W,
                10,
            )
        names = ("A   Sliding", "B   Spreading") if i == 13 else ("A", "B")
        l(names[j], cx, 565, focus=bool(i == 13 and j))
    l("Seen from above", 640, 160)
    if i == 13:
        for k in range(8):
            x, y = ground(955, 236 + 30 * k, 955)
            oval(s, x, y, 8, 9, HOT)
        l("Rising rock", 1130, 205, ground(955, 240, 955))


def island_arc(s, t, i, l, b, c):
    """A fresh case: two ocean plates, the right one sinking under the left.
    No trace and no answer on screen until the explanation (shot 18)."""
    d = s.d
    s.image.paste(section())
    d.rectangle((0, 0, 1280, 210), "#15364e")
    d.polygon([(0, 210), (1280, 210), (1280, 300), (905, 300), (872, 345), (842, 300), (0, 300)], "#157ea2")
    slab(d, [(1280, 300), (905, 300), (872, 330), (560, 690), (622, 726), (928, 380), (1280, 380)])
    slab(d, [(0, 300), (842, 300), (866, 326), (826, 372), (0, 372)])
    arrow(d, (1160, 340), (1020, 340), W, 9)
    arrow(d, (110, 336), (250, 336), W, 9)
    l("Ocean", 110, 160)
    l("Ocean", 1170, 160)
    l("Trench", 1010, 250, (872, 318))
    l("Sinking plate", 1080, 560, (760, 560))
    if i == 18:
        if t >= b:
            for k in range(4):
                flow(s, [(700 - 26 * k, 520 + 30 * k), (640 - 26 * k, 450)], t, ICE, 3, 9, 2.4)
            l("Water", 330, 600, (640, 560))
        if t > b + 1.8:
            for k in range(9):
                oval(s, 590 + 41 * cos(k * 2.4), 440 + 17 * sin(k * 2.4), 13, 11, HOT, GOLD, 2)
            l("Partial melting", 250, 470, (560, 445), True)
        if t > c:
            a = ease((t - c) / 1.6)
            reveal(d, [(590, 440), (585, 370), (590, 300)], min(1, a / 0.8), HOT, 16)
            if a > 0.8:
                g = ease((a - 0.8) * 5)
                cone(s, 590, 300, 1.2 * g)
                l("Volcanic islands", 330, 200, (530, 230))


def coast(s, t, i, l, b, c):
    if i in (17, 18):
        return island_arc(s, t, i, l, b, c)
    d = s.d
    X = lambda x: x
    pts = lambda p: [(X(x), y) for x, y in p]
    s.image.paste(section())
    ocean = pts(
        [
            (0, 244),
            (355, 244),
            (425, 290),
            (908, 708),
            (774, 735),
            (349, 357),
            (298, 330),
            (0, 330),
        ]
    )
    d.polygon(pts([(0, 123), (400, 123), (400, 290), (0, 290)]), "#15364e")
    d.polygon(pts([(0, 210), (408, 210), (407, 305), (0, 290)]), "#157ea2")
    if i == 15:
        # "bends and sinks": the slab swings down about the trench as it is said.

        bend = (1 - ease((t - 0.3) / 2.6)) * 0.5
        hx, hy = 400, 290
        ocean = [
            (x, y) if x <= hx else (
                hx + (x - hx) * cos(bend) + (y - hy) * sin(bend),
                hy - (x - hx) * sin(bend) + (y - hy) * cos(bend),
            )
            for x, y in ocean
        ]
    slab(d, ocean)
    slab(
        d,
        pts([(413, 281), (540, 201), (1280, 201), (1280, 332), (534, 332), (482, 326)]),
    )
    arrow(d, *pts([(110, 286), (253, 286)]), W, 9)
    arrow(d, *pts([(1127, 270), (994, 270)]), W, 9)
    l("Ocean", X(181), 163)
    l("Inland", X(1085), 150)
    if i == 15 and t > b:
        l("Trench", X(452), 145, (X(395), 268))
    if i == 15:
        reveal(d, pts([(327, 300), (414, 357), (714, 619)]), ease((t - c) / 2), GOLD, 7)
    if i == 15 and t > c:
        l("Sinking plate", X(285), 531, (X(567), 491))
    if i == 16:
        delay = 0
        if t >= delay:
            for k in range(4):
                p = pts([(662 + 30 * k, 479 + 26 * k), (697 + 33 * k, 407)])
                flow(s, p, t, ICE, 3, 9, 2.4)
            l("Water", X(1040), 527, (X(775), 468))
        if t > b:
            for k in range(9):
                oval(
                    s,
                    X(760 + 41 * cos(k * 2.4)),
                    378 + 17 * sin(k * 2.4),
                    13,
                    11,
                    HOT,
                    GOLD,
                    2,
                )
            l("Partial melting", X(1031), 393, (X(788), 385), True)
        if t > c:
            a = ease((t - c) / 1.6)
            reveal(
                d, pts([(760, 382), (738, 297), (760, 200)]), min(1, a / 0.8), HOT, 16
            )
            if a > 0.8:
                growth = ease((a - 0.8) * 5)
                cone(s, X(760), 201, growth)
                d.line((X(760), 202, X(760), 201 - 109 * growth), HOT, 12)
    if i == 19:
        cone(s, X(760), 201, 1)
        # Expand the overhead view from the same volcanic centre. As in the
        # section, the Pacific lies to the west (left) and the land to the east.
        a = ease(t / 2.4)
        if a > 0:
            rect = (760 - 760 * a, 201 - 200 * a, 760 + 520 * a, 201 + 520 * a)
            d.rectangle(rect, "#347368")
            d.rectangle((rect[0], rect[1], 760 - 137 * a, rect[3]), "#135579")
            p = [
                (760 - (340 + 20 * sin(k * 0.6)) * a, rect[1] + k * 35 * a)
                for k in range(22)
            ]
            d.line(p, ICE, 6)
            for k in range(6):
                x, y = 760 + 20 * sin(k * 1.7) * a, 201 + (k - 1) * 82 * a
                if k != 1 and t < b + k * 0.36:
                    continue
                d.polygon(
                    [
                        (x - 29 * a, y + 19 * a),
                        (x, y - 30 * a),
                        (x + 29 * a, y + 19 * a),
                    ],
                    ASH,
                    W,
                    3,
                )
                oval(s, x, y - 17 * a, 8 * a, 8 * a, HOT)
            if a > 0.95:
                l("Volcanic arc", 1030, 301, (785, 279))
                l("Trench", 233, 360, (421, 323))
                l("Pacific Ocean", 200, 560)
                l("South America", 1060, 560)
                l("West", 90, 150)
                l("East", 1190, 150)


titles = [
    "Iceland",
    "Giant’s Causeway  /  Antrim",
    "Where two plates meet",
    "A spreading boundary",
    "Across Iceland  /  Schematic section",
    "Ireland  /  Imagine a deep crack",
    "Is a crack enough?",
    "Watch one piece of rock",
    "No extra heat needed",
    "What makes a volcano grow?",
    "Why is Iceland above water?",
    "A ridge and a hotspot",
    "Which motion favours melting?",
    "Spreading makes space",
    "The Andes",
    "Subduction",
    "Where does the rock melt?",
    "Two ocean plates meet",
    "Why away from the trench?",
    "The Andes from above",
    "Why Iceland today?",
    "Two islands, different settings",
]


def paint(s, t, i):
    layout = Layout(s, "junior")
    l = layout.label
    b, c = s.beat(1, 3), s.beat(2, 6)
    if i < 2:
        intro(s, t, i)
    elif i == 21 and t < b:
        spread(s, t + 3, 8, l, 0.5, 1.0)
    elif i in (2, 3, 14, 20, 21) or i == 4 and t < 1.8:
        atlas(s, t, i, l, b, c)
    elif i <= 11:
        spread(s, t, i, l, b, c)
    elif i <= 13:
        compare(s, t, i, l, b)
    else:
        coast(s, t, i, l, b, c)
    if i == 4 and 1.8 <= t < 2.65:
        previous = Stage(INK)
        atlas(previous, t, 4, Layout(previous, "junior").label, b, c)
        s.hi.paste(Image.blend(previous.hi, s.hi, ease((t - 1.8) / 0.85)))
    l(titles[i], 640, 63, focus=True, size=41)
