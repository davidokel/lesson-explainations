"""Illustrated coastal environment with a stable skyline and animated water."""

from functools import lru_cache
from math import cos, sin
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from effects import gradient
from graphics import cue

from . import recipe


@lru_cache(2)
def skyline(dusk):
    rng = Random(19)
    im = gradient(
        "#383674" if dusk else "#347dc7", "#ffba77" if dusk else "#fcf4b0"
    ).resize((1280, 390))
    art = Image.new("RGB", (1280, 720))
    art.paste(im)
    d = ImageDraw.Draw(art)
    halo = Image.new("RGBA", art.size)
    ImageDraw.Draw(halo).ellipse((740, 55, 1080, 395), fill="#ffaf57df")
    art.paste(
        halo.filter(ImageFilter.GaussianBlur(64)),
        mask=halo.filter(ImageFilter.GaussianBlur(64)),
    )
    d.ellipse((829, 131, 995, 297), "#fff9c8")
    for i in range(3):
        pts = [
            (
                x,
                260
                + 35 * i
                + 33 * sin(x * 0.009 + i)
                + 12 * cos(x * 0.019)
                + rng.randrange(-4, 4),
            )
            for x in range(0, 1290, 9)
        ]
        d.polygon(pts + [(1280, 390), (0, 390)], ["#bb7e88", "#795d83", "#38436b"][i])
    for i in range(52):
        x = rng.randrange(1280)
        if 620 < x < 1070:
            continue
        y = 383 - rng.randint(26, 70)
        c = rng.choice(["#5b3c59", "#ce785f", "#b55653", "#ffd28c"])
        d.rectangle((x, y, x + 45, 390), c)
        d.polygon([(x - 4, y), (x + 21, y - 23), (x + 49, y)], "#242f57")
        for j in range(3):
            d.rectangle((x + 6 + 13 * j, y + 8, x + 12 + 13 * j, y + 19), "#ffe7a9")
    # Headland and lighthouse
    d.polygon(
        [(957, 390), (1020, 349), (1100, 335), (1280, 337), (1280, 396)], "#152f4c"
    )
    d.polygon([(1050, 342), (1069, 176), (1100, 176), (1117, 342)], "#fff0c6")
    d.polygon([(1062, 223), (1105, 223), (1110, 266), (1059, 266)], "#ce4b44")
    d.rectangle((1059, 148, 1109, 182), "#1c3052")
    d.rectangle((1066, 151, 1101, 173), "#fff4b4")
    d.polygon([(1050, 148), (1084, 122), (1118, 148)], "#cf5046")
    d.line((1084, 107, 1084, 132), "#222847", 4)
    for y in [197, 278, 312]:
        d.rectangle((1076, y, 1088, y + 16), "#23375a")
    for x, y in [(690, 175), (731, 139), (775, 184), (652, 148)]:
        d.line(
            [
                (x - 18, y - 4),
                (x - 9, y - 6),
                (x, y + 2),
                (x + 11, y - 5),
                (x + 18, y - 6),
            ],
            "#362e56",
            4,
        )
    art.paste(gradient("#315489", "#072d49").resize((1280, 330)), (0, 390))
    mirror = ImageOps.flip(art.crop((0, 60, 1280, 390)))
    art.paste(Image.blend(art.crop((0, 390, 1280, 720)), mirror, 0.62), (0, 390))
    return art


@recipe(
    "coast",
    "harbour reflection geography sea water waves mood imagery landscape metaphor",
    {"waves": 0.08, "caption": "A harbour at dusk", "heading": "Look closely"},
    "Water ripples and boat movement must agree. Keep the reflection and boat visible.",
    inputs=("graphics.py",),
)
def coast(s, t, age, waves, caption, heading, dusk=True):
    """Compare calm and choppy water using waves from 0 to 1. Illustrated, not quantified."""
    if not 0 <= waves <= 1:
        raise ValueError("Use a wave strength from 0 to 1")
    img = skyline(dusk)
    s.image.paste(img)
    d = s.d
    for y in range(391, 720, 4):
        offset = round((2 + waves * 40) * sin(y * 0.22 + t * 2.7) * cos(y * 0.047 + t))
        s.image.paste(img.crop((0, y, 1280, y + 4)), (offset, y))
    rng = Random(33)
    for _ in range(172):
        x, y = rng.randint(0, 1280), rng.randint(395, 715)
        a = t * 2 + y * 0.1
        x += 12 * sin(a)
        d.line(
            (x, y, x + rng.randrange(4, 68), y - 4 * waves * cos(a)),
            "#ffcf84" if 800 < x < 989 else "#7696aa",
            2,
        )
    for x, y, k in [(311, 486, 0.61), (776, 534, 1.05)]:
        f = t * 1.6 + x
        angle = (0.015 + waves * 0.17) * sin(f)
        y += (2 + 20 * waves) * cos(f)

        def p(u, v, x=x, y=y, k=k, angle=angle):
            return (
                x + k * (u * cos(angle) - v * sin(angle)),
                y + k * (v * cos(angle) + u * sin(angle)),
            )

        d.ellipse((x - 108 * k, y + 16 * k, x + 108 * k, y + 38 * k), "#223b5c")
        d.line([p(0, -186), p(0, 0)], "#243055", 5)
        d.polygon([p(-8, -174), p(-8, -18), p(-80, -18)], "#fff0bd")
        d.polygon([p(7, -136), p(7, -18), p(91, -18)], "#ff7854")
        d.polygon([p(0, -182), p(32, -173), p(0, -163)], "#ef5456")
        d.polygon([p(-104, 0), p(120, 0), p(80, 27), p(-82, 27)], "#142544")
        d.line([p(-103, 0), p(116, 0)], "#fff0be", 5)
        d.line([p(-88, 19), p(88, 19)], "#cf4d49", 5)
    cue(s, t, heading, caption, age=age, corner="nw", at=0.3)
