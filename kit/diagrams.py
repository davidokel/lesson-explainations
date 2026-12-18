"""Content-independent visual treatments. One timed cue per reveal."""

from functools import lru_cache
from math import cos, pi, sin

from PIL import Image, ImageOps

from graphics import motion_plot, page
from motion import ease
from studio import STYLES, Layout, arrow

from . import recipe


@recipe(
    "sequence",
    "timeline chronology history stages process cycle order cause",
    {"heading": "An investigation", "items": ["Predict", "Observe", "Explain"]},
    "Check order, change of emphasis and final direction. A loop must actually repeat.",
    inputs=("graphics.py",),
)
def sequence(s, t, age, heading, items, loop=False):
    """Reveal two to five linked steps. Set loop=true for a cycle."""
    ink, accent = page(s, age, heading)
    if not isinstance(items, list) or not all(
        isinstance(item, str) and item.strip() for item in items
    ):
        raise ValueError("Provide a list of steps")
    n = len(items)
    if not 2 <= n <= 5:
        raise ValueError("Use 2–5 steps")
    coords = [
        (640 + 407 * sin(2 * pi * i / n), 362 - 174 * cos(2 * pi * i / n))
        if loop
        else (174 + 932 * i / (n - 1), 345)
        for i in range(n)
    ]
    active = sum(t >= s.beat(i, 0.68 * i) for i in range(1, n))
    layout = Layout(s, age)
    style = layout.style
    size = min(style.size, 48)
    if not loop:
        size = min(
            style.face(item, size, 406 if n == 5 else 520).size for item in items
        )
    for i, (x, y) in enumerate(coords):
        if i > active:
            break
        if i:
            a, b = coords[i - 1]
            f = ease((t - s.beat(i, i * 0.68)) / style.reveal)
            if not loop and f > 0.04:
                arrow(s.d, (a + 31, b), (a + 31 + (x - a - 62) * f, b), accent, 7)
            elif loop and f > 0.04:
                # Separate the down and return arrows in a two-step cycle.
                if n == 2:
                    a += 32
                    x_tip = a
                else:
                    x_tip = x
                arrow(
                    s.d,
                    (a + 0.32 * (x_tip - a), b + 0.32 * (y - b)),
                    (
                        a + (0.32 + 0.36 * f) * (x_tip - a),
                        b + (0.32 + 0.36 * f) * (y - b),
                    ),
                    accent,
                    6,
                )
        if not loop:
            y2 = y + (-94 if i % 2 else 94)
            s.d.line((x, y, x, y2), ink, 3)
        else:
            y2 = y
        if not loop:
            s.d.ellipse((x - 27, y - 27, x + 27, y + 27), STYLES[age].paper, accent, 5)
            s.d.text(
                (x, y),
                str(i + 1),
                anchor="mm",
                fill=ink,
                font=style.face(str(i + 1), 34),
            )
        layout.label(items[i], x, y2, focus=i == active, size=size)
    if loop and active == n - 1:
        a, b = coords[-1]
        x, y = coords[0]
        if n == 2:
            x -= 32
            a -= 32
        arrow(
            s.d,
            (a * 0.72 + x * 0.28, b * 0.72 + y * 0.28),
            (a * 0.32 + x * 0.68, b * 0.32 + y * 0.68),
            accent,
            6,
        )


@recipe(
    "evidence",
    "english source quotation language grammar poetry reading inference highlight",
    {
        "heading": "Find the metaphor",
        "text": "The sea was a mirror.",
        "focus": "mirror",
        "note": "What does it reflect?",
    },
    "Highlight the exact phrase on its spoken cue. Keep the whole sentence visible.",
    inputs=("graphics.py",),
)
def evidence(s, t, age, heading, text, focus, note):
    """Mark one word or phrase in a short quotation, then add a prompt."""
    ink, accent = page(s, age, heading)
    if not focus or text.count(focus) != 1:
        raise ValueError("Select one unique phrase")
    d = s.d
    style = STYLES[age]
    face = style.face(text, style.size + 26, 1110, 37)
    left = 640 - face.getlength(text) / 2
    start = left + face.getlength(text.partition(focus)[0])
    width = face.getlength(focus)
    d.text((left, 299), text, anchor="lm", font=face, fill=ink)
    f = ease((t - s.beat(1, 1.6)) / (style.reveal + 0.16))
    if f:
        d.rounded_rectangle(
            (start, 355, start + width * f, 365), min(5, style.radius), accent
        )
    if t >= s.beat(2, 3.2):
        Layout(s, age).label(note, 640, 500, (start + width / 2, 370), True)


@recipe(
    "compare",
    "contrast before after two examples alternatives distractor",
    {"heading": "Compare the verbs", "items": ["walked", "stumbled"]},
    "Show both options with identical emphasis until the answer.",
    inputs=("graphics.py",),
)
def compare(s, t, age, heading, items, answer=None):
    """Compare two short alternatives. Only set answer=0 or 1 during feedback."""
    ink, accent = page(s, age, heading)
    if (
        not isinstance(items, list)
        or len(items) != 2
        or not all(isinstance(item, str) and item.strip() for item in items)
        or (answer is not None and (type(answer) != int or answer not in (0, 1)))
    ):
        raise ValueError("Supply two choices")
    p = STYLES[age]
    # Both options must have equal weight, even if one needs smaller type.
    size = min(p.face(item, p.size + 7, 476, 40).size for item in items)
    d = s.d
    for i, label in enumerate(items):
        x = 345 + 590 * i
        active = answer == i and t > s.beat(1, 0.6)
        y = 348 + round(p.radius * (1 - ease(t / p.reveal)))
        box = (x - 265, y - 146, x + 265, y + 146)
        if p.rounded:
            d.rounded_rectangle(
                (box[0], box[1] + 10, box[2], box[3] + 10), p.radius, ink
            )
        d.rounded_rectangle(
            box, p.radius, p.paper, accent if active else ink, 7 if active else 3
        )
        badge = (x - 38, y - 103, x + 38, y - 27)
        d.rounded_rectangle(
            badge,
            38 if p.rounded else p.radius,
            p.accent if active else p.paper,
            accent,
            4,
        )
        d.text(
            (x, y - 66),
            chr(65 + i),
            fill="#101c2b" if active else accent,
            anchor="mm",
            font=p.face(chr(65 + i), p.size),
        )
        if active:
            d.line(
                [(x + 60, y - 64), (x + 74, y - 50), (x + 100, y - 82)],
                accent,
                8,
                joint="curve",
            )
        d.text((x, y + 40), label, fill=ink, anchor="mm", font=p.face(label, size))


@recipe(
    "path",
    "maths physics data coordinates graph path projectile movement",
    {
        "heading": "Equal time steps",
        "points": [[0, 0], [1, 2], [2, 3], [3, 2], [4, 0]],
        "note": "Follow the highlighted point.",
    },
    "Both axes use the same unit and every point represents the same time step.",
    inputs=("graphics.py",),
)
def path(s, t, age, heading, points, note, seconds=4):
    """Draw a side view from equally spaced time samples."""
    if seconds <= 0:
        raise ValueError("Use a positive duration")
    motion_plot(s, points, t / seconds, heading, note, age=age)


@lru_cache(4)
def load_asset(asset):
    with Image.open(asset) as im:
        return ImageOps.contain(ImageOps.exif_transpose(im).convert("RGB"), (1280, 720))


@recipe(
    "detail",
    "photograph art object map anatomy close zoom geography image",
    {"asset": "assets/atlantic.png", "point": [0.47, 0.26], "label": "Iceland"},
    "Inspect the leader on the source at both zoom limits. Do not obscure evidence.",
)
def detail(s, t, age, asset, point, label):
    """Zoom towards a point [x,y] in image fractions and attach a tracking label."""
    im = load_asset(asset)
    if len(point) != 2 or not all(0 <= v <= 1 for v in point):
        raise ValueError("Use coordinates 0 to 1")
    z = 1 + 0.28 * ease(t / (2 + 3 * STYLES[age].reveal))
    w, h = round(im.width * z), round(im.height * z)
    x, y = [
        round((extent - size) / 2 + (z - 1) * original * (0.5 - p))
        for extent, size, original, p in zip((1280, 720), (w, h), im.size, point)
    ]
    s.image.paste(im.resize((w, h)), (x, y))
    u, v = x + w * point[0], y + h * point[1]
    if t > s.beat(1, 1):
        Layout(s, age).label(
            label, 945 if u < 640 else 335, 490 if v < 350 else 155, (u, v)
        )
