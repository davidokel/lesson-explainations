"""A gesturing guide and a stylised lakeside monastic site."""

from functools import lru_cache
from math import cos, sin
from random import Random

from PIL import ImageDraw

from effects import gradient, oval
from motion import alternate, ease, font
from studio import STYLES

from . import recipe


def _type(age, text, width, size):
    if not isinstance(text, str) or not text.strip() or "\n" in text:
        raise ValueError("Use a short, single line of text")
    for n in range(size, 37, -1):
        face = (font if STYLES[age].rounded else alternate)(n)
        if face.getlength(text) <= width:
            return face
    raise ValueError(f"Shorten this label for mobile: {text}")


def _arm(s, lift):
    """Rotate the forearm and fingers about the elbow as one rigid unit."""
    d = s.d
    angle = 0.38 - 0.92 * lift
    skin = "#bd6142"

    def point(u, v):
        return 457 + u * cos(angle) - v * sin(angle), 508 + u * sin(angle) + v * cos(
            angle
        )

    def stroke(u, v, end, offset, r, colour):
        a, b = point(u, v), point(end, offset)
        d.line((a, b), colour, 2 * r)
        for x, y in (a, b):
            oval(s, x, y, r, r, colour)

    d.line((347, 461, 457, 508), "#c56828", 104)
    oval(s, 457, 508, 53, 53, "#c56828")
    stroke(135, 0, 212, 0, 28, skin)
    stroke(201, -18, 275, -18, 12, skin)
    stroke(185, -17, 211, -33, 10, "#e58b60")
    for j in range(3):
        stroke(204, 1 + 15 * j, 231 - 5 * j, 1 + 15 * j, 9, "#8b4338")
        stroke(204, 15 * j, 231 - 5 * j, 15 * j, 8, "#de7954")
    stroke(0, 0, 129, 0, 49, "#ef9134")
    stroke(2, -25, 103, -25, 14, "#ffb83e")
    d.polygon(
        [point(u, v) for u, v in [(116, -45), (160, -40), (160, 40), (116, 45)]],
        "#ffc952",
    )
    for u in range(126, 160, 11):
        d.line([point(u, -38), point(u, 38)], "#de8530", 4)


def _portrait(s, t, lift, curious):
    d = s.d
    hair, ink, skin = "#32233a", "#211d35", "#df8059"
    y = round(272 + 5 * sin(2 * t) + 12 * sin(3.14159 * lift))
    oval(s, 169, y - 116, 103, 100, hair)
    d.arc((84, y - 202, 254, y - 56), 184, 271, "#61364a", 10)
    oval(s, 212, y - 92, 96, 48, "#30bbaa")
    oval(s, 234, y - 15, 154, 158, hair)
    _arm(s, lift)
    d.rounded_rectangle((86, 405, 419, 877), 134, "#ffb83e")
    oval(s, 116, 663, 85, 212, "#ef9134")
    d.arc((76, 485, 183, 799), 220, 299, "#ffd567", 12)
    oval(s, 246, 428, 88, 55, "#ca642b")
    d.rounded_rectangle((189, y + 54, 307, 464), 50, "#ad503e")
    d.arc((155, 356, 337, 490), 4, 176, "#ffda6d", 14)
    oval(s, 269, y, 126, 139, skin)
    oval(s, 147, y + 24, 36, 39, skin)
    oval(s, 144, y + 24, 18, 20, "#af4c42")
    oval(s, 139, y + 58, 13, 13, "#ffe684")
    for x, h, r in [
        (143, -42, 54),
        (181, -86, 62),
        (238, -124, 53),
        (304, -132, 36),
        (355, -105, 30),
    ]:
        oval(s, x, y + h, r, r, hair)
    d.arc((122, y - 139, 235, y - 46), 193, 272, "#633749", 8)
    oval(s, 229, y + 54, 25, 12, "#d0644c")
    oval(s, 369, y + 48, 18, 10, "#d0644c")
    d.line((308, y + 19, 322, y + 41, 305, y + 44), "#a84937", 6, joint="curve")
    blink = max(0, 1 - abs((t + 1.2) % 3.9 - 2) / 0.11)
    d.line((287, y + 11, 325, y + 11), ink, 8)
    d.line((156, y - 6, 201, y + 7), ink, 8)
    for i, x in enumerate((245, 358)):
        rise = (14 if curious and not i else 4) * lift
        d.arc((x - 31, y - 56 - rise, x + 24, y - 24 - rise), 195, 335, ink, 8)
        oval(s, x, y + 10, 49 if not i else 45, 46, None, ink, 8)
        h = 17 * (1 - blink) + 2
        pupil = x + 4 + 10 * lift
        oval(s, pupil, y + 12, 12, h, ink)
        if h > 9:
            oval(s, pupil + 4, y + 6, 4, 4, "white")
    talking = s.mouth(t)
    if talking != "X":
        from kit import look

        # On screen, she is the speaker: her mouth follows the recorded voice.
        look.mouth(s, 299, y + 78, 66, talking, "#742e38", "#4A1A26")
    elif curious:
        oval(s, 301, y + 80, 13, 11 + 6 * lift, "#742e38")
    else:
        d.pieslice((255, y + 45, 341, y + 106), 0, 180, "#742e38")
        d.pieslice((262, y + 65, 334, y + 88), 0, 180, "#fff9e5")


@recipe(
    "guide",
    "human character person gesture pointing teacher dialogue expression vocabulary",
    {"heading": "Which word suggests sound?", "text": "whispered"},
    "The gaze and fingertip should settle on the readable word on beat two.",
    inputs=("effects.py", "studio.py"),
)
def guide(s, t, age, heading, text, expression="curious"):
    """Point to a word or short phrase with a curious or pleased expression."""
    if expression not in ("curious", "pleased"):
        raise ValueError("Choose curious or pleased")
    p = STYLES[age]
    s.image.paste(gradient("#12596a", "#092340"))
    oval(s, 249, 396, 357, 363, "#206f78")
    oval(s, 249, 396, 308, 312, "#31898a")
    lift = ease((t - s.beat(1, 1.32) + 0.55) / 0.55)
    _portrait(s, t, lift, expression == "curious")
    s.d.text(
        (836, 140),
        heading,
        font=_type(age, heading, 766, p.size + 6),
        fill="white",
        anchor="mm",
    )
    s.d.rounded_rectangle((726, 260, 1232, 445), p.radius, p.paper)
    s.d.text(
        (979, 351),
        text,
        font=_type(age, text, 454, p.size + 28),
        fill=p.ink,
        anchor="mm",
    )
    if lift:
        s.d.rounded_rectangle((762, 465, 762 + 433 * lift, 477), 6, p.accent)


@lru_cache(2)
def _valley(sun=True):
    """Distant ridges, sheltered lake, stone church and tapering round tower."""
    im = gradient("#518ea9", "#ffe0ac").resize((1280, 420))
    art = gradient("#72b3bb", "#204872").copy()
    art.paste(im)
    d = ImageDraw.Draw(art)
    rng = Random(93)
    if sun:
        d.ellipse((551, 115, 713, 277), "#fff4bd")
    for i, c in enumerate(("#94a9ac", "#598695", "#295768")):
        edge = [
            (
                x,
                260
                + i * 60
                + 46 * sin(0.009 * x + i)
                + 14 * cos(0.025 * x)
                + rng.uniform(-5, 5),
            )
            for x in range(0, 1290, 8)
        ]
        d.polygon(edge + [(1280, 436), (0, 436)], c)
    for _ in range(130):
        x, y = rng.randrange(880), rng.randrange(438, 720)
        d.line(
            (x, y, x + rng.randrange(15, 110), y),
            "#ffe199" if abs(x - 602) < 73 else "#90c4c4",
            2,
        )
    d.polygon([(0, 518), (275, 524), (441, 570), (0, 590)], "#1a4c52")
    d.polygon([(195, 720), (560, 553), (760, 479), (1280, 420), (1280, 720)], "#95af58")
    for x in range(583, 1281, 21):
        y = round(536 - (x - 583) * 0.135)
        r = rng.randrange(14, 53)
        d.ellipse(
            (x - r, y - 2 * r, x + r, y + 15),
            rng.choice(("#25554e", "#447556", "#508059")),
        )
    # Warm western face, cooler courses on the shaded side.
    d.polygon([(744, 530), (767, 158), (856, 158), (878, 530)], "#bd9465")
    d.polygon([(826, 158), (856, 158), (878, 530), (835, 530)], "#7c695e")
    for y in range(172, 524, 16):
        left = 767 - (y - 158) * 0.06
        d.line((left, y, 1623 - left, y), "#866958", 2)
        for x in range(round(left) + rng.randrange(7, 27), round(1603 - left), 31):
            d.rectangle(
                (x, y + 2, x + 17, y + 13),
                rng.choice(("#d2ab79", "#e4c48c", "#cda471")) if x < 814 else "#90776a",
            )
    d.polygon([(755, 164), (811, 46), (867, 164)], "#40516a")
    d.polygon([(755, 164), (811, 46), (806, 164)], "#65727b")
    d.line((757, 163, 865, 163), "#34394b", 8)
    for x, y, w, h in [
        (782, 181, 15, 32),
        (820, 181, 16, 32),
        (811, 267, 10, 22),
        (780, 376, 41, 65),
    ]:
        d.rounded_rectangle((x - 6, y - 7, x + w + 6, y + h + 5), w // 2, "#eed4a2")
        d.rounded_rectangle((x, y, x + w, y + h), w // 2, "#252938")
        d.rectangle((x, y + h // 2, x + w, y + h), "#252938")
    d.polygon(
        [(930, 512), (930, 379), (1008, 279), (1086, 379), (1086, 512)], "#ebcb93"
    )
    d.rectangle((1086, 379, 1241, 512), "#a88363")
    d.polygon([(1008, 279), (1165, 279), (1254, 389), (1081, 389)], "#37435a")
    d.line([(917, 392), (1008, 271), (1091, 386)], "#fff0cd", 13)
    for x in (1111, 1160, 1207):
        d.rounded_rectangle((x, 411, x + 16, 466), 8, "#303446")
    d.rectangle((982, 422, 1033, 512), "#3c3440")
    d.rectangle((999, 350, 1016, 387), "#493d44")
    d.line((1008, 282, 1008, 228), "#494753", 9)
    d.line((987, 244, 1029, 244), "#494753", 9)
    d.polygon(
        [(969, 512), (1040, 512), (849, 607), (731, 720), (399, 720), (774, 583)],
        "#e2c27e",
    )
    for i, c in enumerate(("#47774f", "#24574a", "#143e40")):
        pts = [
            (x, 572 + i * 59 + 39 * cos(x * 0.006 + i) + 19 * sin(x * 0.013))
            for x in range(0, 1290, 9)
        ]
        d.polygon(pts + [(1280, 720), (0, 720)], c)
        for x, y in pts:
            h = rng.randrange(5, 28)
            d.line((x, y + h, x - 7, y - h), c, 4)
            if rng.random() < 0.14:
                d.ellipse((x - 13, y - h - 6, x - 2, y - h + 5), "#eab45f")
    return art


def _blaze(s, t):
    """Fire in the tower's windows with smoke streaming from its top."""
    from math import sin as _sin

    from kit import look

    g = min(1.0, t / 1.2)
    for k in range(7):
        r = (20 + 16 * k) * g
        y = 160 - 38 * k * g - 8 * t
        x = 812 + 26 * k * g + 6 * _sin(t * 1.3 + k)
        s.d.ellipse((x - r, y - r * 0.8, x + r, y + r * 0.8), (72 + 6 * k, 70 + 6 * k, 78 + 6 * k))
    for wx, wy, size in [(789, 200, 1.0), (827, 197, 1.0), (815, 285, 0.8), (778, 405, 1.3)]:
        look.glow(s, wx, wy, 60 * size * g, "#FF8A2A", 0.9)
        for j in range(3):
            h = (42 + 12 * _sin(t * 9 + j * 2 + wx)) * size * g
            w = 11 * size * g
            fx = wx + (j - 1) * 6 * size
            s.d.polygon([(fx - w, wy + 8 * size), (fx, wy + 8 * size - h), (fx + w, wy + 8 * size)], ["#FFB12E", "#FF6A1F", "#FFD54A"][j])


def _longship(s, t):
    """A Viking longship rowing up the lake from the left, from t = 0."""
    from math import sin as _sin

    if t <= 0:
        return
    x = -160 + 120 * min(t, 4.5)
    y = 478 + 3 * _sin(t * 2.2)
    d = s.d
    for k in range(6):
        ox = x - 70 + 28 * k
        dip = 8 * _sin(t * 5 + k)
        d.line((ox, y - 4, ox - 14, y + 22 + dip), "#4A3424", 3)
    d.polygon([(x - 110, y - 26), (x - 90, y + 4), (x + 90, y + 4), (x + 112, y - 26), (x + 92, y - 6), (x - 92, y - 6)], "#5C3D26")
    d.line((x - 100, y - 12, x + 100, y - 12), "#8A6040", 3)
    d.line((x, y - 8, x, y - 112), "#3E2A1A", 4)
    for j in range(4):
        d.rectangle((x - 44 + 22 * j, y - 104, x - 22 + 22 * j, y - 30), ["#C8323A", "#F4E7D0"][j % 2])
    d.polygon([(x + 110, y - 26), (x + 122, y - 44), (x + 112, y - 24)], "#5C3D26")


@recipe(
    "monastery",
    "history ireland medieval irish architecture landscape round tower church settlement",
    {
        "heading": "An Irish monastery",
        "label": "Raised doorway",
        "focus": "door",
        "bell": 0,
        "caption": "",
        "point": 1,
        "raiders": 0,
        "fire": 0,
    },
    "The leader must reach the selected feature and leave its shape readable."
    " bell: the spoken phrase (1+) on which a bell rings from the top windows;"
    " caption: shown from the phrase after it. point: the phrase on which the"
    " leader appears. raiders: the phrase on which a longship sails up the lake."
    " fire: the phrase on which the tower burns. A door focus puts a monk under"
    " the door for scale.",
    inputs=("effects.py", "studio.py"),
)
def monastery(s, t, age, heading, label, focus, bell=0, caption="", point=1, raiders=0, fire=0):
    """Identify the raised door, bell windows, roof or church in an illustrative lakeside monastery."""
    targets = {
        "door": (778, 403),
        "roof": (779, 108),
        "church": (968, 489),
        "windows": (789, 200),
    }
    if focus not in targets:
        raise ValueError("Choose door, roof, church or windows")
    p = STYLES[age]
    s.image.paste(_valley())
    d = s.d
    for j in range(3):
        x = 470 + 41 * j + 110 * sin(0.42 * t)
        y = 204 - 14 * j + 11 * cos(0.9 * t + j)
        wing = 9 * sin(5 * t + j)
        d.line(
            [
                (x - 19, y + wing),
                (x - 7, y - 4),
                (x, y + 2),
                (x + 7, y - 4),
                (x + 19, y + wing),
            ],
            "#233852",
            4,
        )
    if bell:
        from kit import look

        # The bell swings in the top window and its sound spreads over the fields.
        ring = t - s.beat(bell, 2.0)
        bx, by = 827, 197  # the right-hand top window; the leader takes the left
        if ring > 0:
            for k in range(4):
                r = ((ring * 0.75 + k / 4) % 1) * 520
                if r < 30:
                    continue
                w = max(1, round(7 * (1 - r / 520)))
                d.arc((bx - r, by - r * 0.62, bx + r, by + r * 0.62), 150, 390, "#fff3c8", w)
            look.bell(s, bx, by - 8, 18, sin(ring * 7.5))
        if caption and t >= s.beat(bell + 1, s.beat(bell, 2.0) + 6):
            look.pill(s, 860, 640, caption, size=34)
    if raiders:
        _longship(s, t - s.beat(raiders, 1.0))
    if fire and t > s.beat(fire, 3.0):
        _blaze(s, t - s.beat(fire, 3.0))
    if focus == "door":
        from kit import look

        # A monk for scale: even reaching up, he is far below the door.
        look.figure(s, 800, 518, 46, robe="#ECE6D8", reach=ease((t - s.beat(point, 1.35)) / 0.8))
    d.rounded_rectangle((40, 42, 546, 140), p.radius, p.paper)
    d.text(
        (293, 89),
        heading,
        font=_type(age, heading, 465, p.size + 5),
        fill=p.ink,
        anchor="mm",
    )
    f = ease((t - s.beat(bell or point, 1.35) + 0.55) / 0.55)
    face = _type(age, label, 465, p.size + 4)
    if f:
        x, y = targets[focus]
        origin = 552 if focus == "church" else 330
        # Approach the church near the base of the tower, clear of its raised entrance.
        u, v = 546 + (x - 546) * f, origin + (y - origin) * f
        for colour, w in [("#112138", 12), (p.accent, 6)]:
            d.line((546, origin, u, v), colour, w)
        oval(s, u, v, 12, 12, p.accent, "#112138", 4)
        d.rounded_rectangle((40, origin - 46, 546, origin + 46), p.radius, p.accent)
        d.text((293, origin), label, font=face, fill="#112138", anchor="mm")
