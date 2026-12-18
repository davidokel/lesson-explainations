"""Content-independent visual treatments. One timed cue per reveal."""

from functools import lru_cache
from math import cos, pi, sin

from PIL import Image, ImageOps

from effects import gradient
from graphics import motion_plot
from motion import alternate, ease
from studio import STYLES, Layout, arrow, font

from . import recipe


def page(s, age, title):
    style = STYLES[age]
    dark = age in ("junior", "ty")
    s.image.paste(gradient(style.paper, "#193754" if dark else "#e0ebe9"))
    face = (font if style.rounded else alternate)(47)
    if face.getlength(title) > 1160:
        raise ValueError("Shorten the scene heading")
    s.d.text((640, 72), title, anchor="mm", fill=style.ink, font=face)
    return style.ink, ("#ffda76" if dark else "#006b66")


@recipe(
    "sequence",
    "timeline chronology history stages process cycle order cause",
    {"heading": "An investigation", "items": ["Predict", "Observe", "Explain"]},
    "Check order, change of emphasis and final direction. A loop must actually repeat.",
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
    for i, (x, y) in enumerate(coords):
        if i > active:
            break
        if i:
            a, b = coords[i - 1]
            f = ease((t - s.beat(i, i * 0.68)) / 0.42)
            if not loop and f > 0.04:
                arrow(s.d, (a + 31, b), (a + 31 + (x - a - 62) * f, b), accent, 7)
            elif loop and f > 0.04:
                arrow(
                    s.d,
                    (a + 0.32 * (x - a), b + 0.32 * (y - b)),
                    (a + (0.32 + 0.36 * f) * (x - a), b + (0.32 + 0.36 * f) * (y - b)),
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
            s.d.text((x, y), str(i + 1), anchor="mm", fill=ink, font=alternate(30))
        layout.label(items[i], x, y2, focus=i == active, size=36)
    if loop and active == n - 1:
        a, b = coords[-1]
        x, y = coords[0]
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
)
def evidence(s, t, age, heading, text, focus, note):
    """Mark one word or phrase in a short quotation, then add a prompt."""
    ink, accent = page(s, age, heading)
    if not focus or text.count(focus) != 1:
        raise ValueError("Select one unique phrase")
    d = s.d
    face = next(
        (
            alternate(i)
            for i in range(65, 36, -2)
            if alternate(i).getlength(text) < 1110
        ),
        None,
    )
    if not face:
        raise ValueError("Shorten the excerpt or split it at the phrase boundary")
    left = 640 - face.getlength(text) / 2
    start = left + face.getlength(text.partition(focus)[0])
    width = face.getlength(focus)
    d.text((left, 299), text, anchor="lm", font=face, fill=ink)
    f = ease((t - s.beat(1, 1.6)) / 0.6)
    if f:
        d.rounded_rectangle((start, 355, start + width * f, 365), 5, accent)
    if t >= s.beat(2, 3.2):
        Layout(s, age).label(note, 640, 500, (start + width / 2, 370), True)


@recipe(
    "compare",
    "contrast before after two examples alternatives distractor",
    {"heading": "Compare the verbs", "items": ["walked", "stumbled"]},
    "Show both options with identical emphasis until the answer.",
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
    for i, label in enumerate(items):
        x = 345 + 590 * i
        active = answer == i and t > s.beat(1, 0.6)
        y = 348 + round(32 * (1 - ease((t - i * 0.16) / 0.48)))
        f = alternate(45)
        if f.getlength(label) > 476:
            raise ValueError("Shorten choice " + str(i + 1))
        s.d.rounded_rectangle(
            (x - 265, y - 146, x + 265, y + 146),
            26,
            STYLES[age].paper,
            accent if active else ink,
            7 if active else 2,
        )
        s.d.text((x, y - 64), chr(65 + i), fill=accent, anchor="mm", font=alternate(34))
        s.d.text((x, y + 24), label, fill=ink, anchor="mm", font=f)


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
    z = 1 + 0.28 * ease(t / 3)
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
