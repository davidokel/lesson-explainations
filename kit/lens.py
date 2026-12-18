"""Trace a single feature through a magnified process or a rigid turn."""

from math import cos, hypot, isfinite, pi, radians, sin

from PIL import ImageDraw

from graphics import page
from motion import alternate, ease
from studio import STYLES, Layout, arrow

from . import recipe


def _progress(s, t, duration):
    if type(duration) not in (float, int) or not isfinite(duration) or duration <= 0:
        raise ValueError("Use a positive duration in seconds")
    return ease((t - s.beat(1, 0.5)) / duration)


def _disk(d, x, y, radius, fill, outline=None, width=3):
    d.ellipse((x - radius, y - radius, x + radius, y + radius), fill, outline, width)


def _bilayer(d, t):
    # Two leaflets. Polar heads face water and the paired tails meet inside.
    for side in (-1, 1):
        for i in range(14):
            x = 640 + side * (124 + i * 42)
            for row in (-1, 1):
                y = 360 + row * (72 + 3 * sin(i + side + t * 2))
                for offset in (-8, 8):
                    points = [
                        (
                            x + offset + k * sin(i + row + t * 2 + k * 1.7),
                            y - row * 13 * k,
                        )
                        for k in range(6)
                    ]
                    d.line(points, "#18516b", 11, joint="curve")
                    d.line(points, "#71caca", 5, joint="curve")
                _disk(d, x, y, 20, "#20879e", "#103e5f")
                _disk(d, x - 2, y - 3, 14, "#54d1ce")
                _disk(d, x - 6, y - 8, 5, "#dbfff9")

        # Opposing protein walls flare out at each channel mouth.
        for inset, colour in [(0, "#372965"), (5, "#7562ba"), (16, "#aa98ea")]:
            points = []
            for edge in (-1, 1):
                for j in range(-108, 109, 4):
                    v = j * edge
                    centre = 78 + 13 * cos(v * pi / 110)
                    half = (46 - inset) * ((1 - (v / 110) ** 2) ** 0.45)
                    points.append(
                        (
                            640 + side * (centre + edge * half),
                            360 + v * (1 - inset / 150),
                        )
                    )
            d.polygon(points, colour)
        for j in (-66, 0, 66):
            _disk(d, 640 + side * (74 if j else 91), 360 + j, 10, "#d7ccff")


def _particle(f, inward, open_channel):
    # Inside the pore the centre stays on the axis. A shut gate ends the
    # approach just short of its surface.
    if open_channel:
        y = 406 * f - 203
    else:
        y = -203 + 153 * sin(pi * f)
    x = 640 + 190 * (max(0, abs(y) - 132) / 71) ** 2 * (1 if f > 0.5 else -1)
    return x, 360 + (y if inward else -y)


@recipe(
    "membrane",
    "biology cell transport diffusion facilitated microscopic channel protein lipid bilayer particles",
    {"heading": "Through a membrane channel"},
    "Follow the ringed particle. It crosses only through an open pore and stays on its original side when closed.",
    inputs=("graphics.py",),
)
def membrane(s, t, age, heading, inward=True, open_channel=True, duration=2.6):
    """Track one particle from beat two. Reverse with inward=false or block with open_channel=false."""
    if type(inward) is not bool or type(open_channel) is not bool:
        raise ValueError("Use true or false for inward and open_channel")
    ink, accent = page(s, age, heading)
    f = _progress(s, t, duration)
    d = s.d
    _bilayer(d, t)
    if not open_channel:
        d.rounded_rectangle((576, 342, 704, 378), 17, "#af97fa", "#382966", 5)
    labels = Layout(s, age)
    labels.label("Outside", 174, 182, size=40)
    labels.label("Inside", 174, 538, size=40)
    labels.label(
        "Open channel" if open_channel else "Closed channel",
        1000,
        360,
        focus=True,
        size=38,
    )

    # The two reservoirs differ in concentration. Small lateral fluctuations
    # keep the untracked particles away from the teaching path and labels.
    for side, positions in [
        (
            -1,
            [
                (336, 207),
                (370, 135),
                (940, 138),
                (994, 209),
                (1080, 166),
                (1180, 210),
                (1200, 126),
            ],
        ),
        (1, [(366, 193), (1050, 173)]),
    ]:
        for i, (x, gap) in enumerate(positions):
            x += 13 * sin(3 * t + i) + 5 * sin(7 * t + i)
            y = 360 + side * (gap + 9 * cos(t * 3.4 + i)) * (1 if inward else -1)
            _disk(d, x, y, 18, "#ff9954", "#713a32")
            _disk(d, x - 5, y - 5, 6, "#fff2bf")
    for n in range(41):
        if n / 40 < f:
            _disk(d, *_particle(n / 40, inward, open_channel), 4, accent)
    x, y = _particle(f, inward, open_channel)
    _disk(d, x, y, 30, None, ink, 4)
    _disk(d, x, y, 20, "#ff9954", "#713a32")
    _disk(d, x - 6, y - 6, 7, "#fff2bf")


def _turn(point, degrees):
    x, y = point
    a = radians(degrees)
    return x * cos(a) - y * sin(a), x * sin(a) + y * cos(a)


@recipe(
    "rotation",
    "maths geometry transformation rotate triangle angle coordinates pivot grid clockwise anticlockwise",
    {"heading": "Turn about the origin", "degrees": 90, "point": [3, 2]},
    "The origin stays fixed. Both moving vertices preserve radius and the readout matches the plotted point.",
    inputs=("graphics.py",),
)
def rotation(s, t, age, heading, degrees=90, point=(3, 2), duration=2.6):
    """Rotate a right triangle on beat two. Negative degrees turn clockwise. Use whole coordinates within radius four."""
    if type(degrees) is not int or not 1 <= abs(degrees) <= 360:
        raise ValueError("Choose a signed whole angle from 1 to 360 degrees")
    if not (
        isinstance(point, (list, tuple))
        and len(point) == 2
        and all(type(x) is int and 0 < abs(x) <= 4 for x in point)
        and hypot(*point) <= 4
    ):
        raise ValueError("Use two nonzero whole coordinates within radius four")
    ink, accent = page(s, age, heading)
    a = degrees * _progress(s, t, duration)
    live = _turn(point, a)
    d = s.d
    dark = age in ("junior", "ty")
    base = "#80d7ff" if dark else ("#963e32" if age == "leaving" else "#2566ac")
    grid = "#35556d" if dark else "#bfd4d6"

    def xy(p):
        return 370 + 55 * p[0], 365 - 55 * p[1]

    origin = xy((0, 0))
    for i in range(-4, 5):
        d.line([xy((i, -4)), xy((i, 4))], grid, 3)
        d.line([xy((-4, i)), xy((4, i))], grid, 3)
    arrow(d, xy((-4.35, 0)), xy((4.45, 0)), ink, 5)
    arrow(d, xy((0, -4.35)), xy((0, 4.43)), ink, 5)
    for i in (-4, -2, 2, 4):
        d.text((370 + 55 * i, 619), str(i), anchor="mm", fill=ink, font=alternate(30))
        d.text((108, 365 - 55 * i), str(i), anchor="mm", fill=ink, font=alternate(30))
    for label, pos in [("x", (644, 365)), ("y", (415, 144))]:
        d.text(pos, label, anchor="mm", fill=ink, font=alternate(34))

    overlay = ImageDraw.Draw(s.image, "RGBA")
    for angle, colour in ((0, base), (a, accent)):
        foot = xy(_turn((point[0], 0), angle))
        vertex = xy(_turn(point, angle))
        triangle = [origin, foot, vertex]
        overlay.polygon(triangle, colour + "39")
        d.line(triangle + [origin], colour, 7, joint="curve")
        _disk(d, *foot, 8, colour)
        _disk(d, *vertex, 15, colour, ink)
    for step in range(4, int(abs(a)), 4):
        _disk(d, *xy(_turn(point, step if a > 0 else -step)), 4, accent)
    _disk(d, *origin, 13, STYLES[age].paper, ink, 5)

    d.line((704, 146, 704, 587), grid, 3)
    direction = "Anticlockwise" if degrees > 0 else "Clockwise"
    d.text((966, 175), direction, anchor="mm", font=alternate(42), fill=ink)
    d.text(
        (966, 267),
        f"{round(abs(a), 1):g}°",
        anchor="mm",
        font=alternate(84),
        fill=accent,
    )
    for y, label, p, colour in [
        (390, "Start", point, base),
        (495, "Now", live, accent),
    ]:
        _disk(d, 783, y, 14, colour, ink)
        d.text((816, y), label, anchor="lm", font=alternate(37), fill=ink)
        x1, y1 = (round(v, 2) or 0 for v in p)
        d.text(
            (1212, y), f"({x1:g}, {y1:g})", anchor="rm", font=alternate(37), fill=colour
        )
