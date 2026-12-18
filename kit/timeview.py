"""Change just the time of day while keeping the landscape fixed."""

from functools import lru_cache

from PIL import Image

from motion import ease
from studio import Layout

from . import recipe
from .heritage import _valley


@lru_cache(1)
def daylight():
    valley = _valley(False)
    return valley, Image.blend(valley, Image.new("RGB", valley.size, "#b4e9ff"), 0.16)


@recipe(
    "daylight",
    "history evidence time comparison sky sunrise noon",
    {"first": "Sunrise", "second": "Noon"},
    "The church walls stay fixed. Time of day is a hypothesis.",
    inputs=("kit/heritage.py", "effects.py"),
)
def daylight_view(s, t, age, first, second):
    """Compare imagined times at one site. The sun path is illustrative."""
    a, b = daylight()
    f = ease((t - s.beat(1, 1.2)) / 1.5)
    s.image.paste(Image.blend(a, b, f) if 0 < f < 1 else (a if not f else b))
    x, y = 632 - 270 * f, 196 - 119 * f
    s.d.ellipse((x - 65, y - 65, x + 65, y + 65), "#fff5c0")
    layout = Layout(s, age)
    layout.label(first if f < 0.5 else second, 220, 532, focus=True)
