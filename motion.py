"""Draw a single idea per frame. All coordinates use a 1280 × 720 stage."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

INK = "#192046"
CREAM = "#FFF8E9"
MINT = "#AFF1D5"
GOLD = "#FFD55E"
BLUE = "#9DDCFF"
ROSE = "#FF8399"
LILAC = "#DAD1FF"
WHITE = "#FFFFFF"


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def tween(t, start, end, a, b):
    return a + (b - a) * ease((t - start) / (end - start))


@lru_cache(None)
def font(size):
    return ImageFont.truetype(
        str(Path(__file__).parent / "assets/OpenSans-Bold.ttf"), size
    )


class Stage:
    def __init__(self, background):
        self.image = Image.new("RGB", (1280, 720), background)
        self.d = ImageDraw.Draw(self.image)

    def text(self, x, y, s, size=44, colour=INK):
        face = font(size)
        bounds = self.d.textbbox((x, y), s, font=face, anchor="mm")
        if bounds[0] < 30 or bounds[2] > 1250 or bounds[1] < 20 or bounds[3] > 700:
            raise ValueError(f"Text outside safe area: {s}")
        self.d.text((x, y), s, font=face, anchor="mm", fill=colour)

    def panel(self, x, y, w, h, colour, r=26, stroke=5):
        self.d.rounded_rectangle((x, y, x + w, y + h), r, colour, INK, stroke)

    def badge(self, x, y, s, colour=GOLD):
        width = font(32).getlength(s) + 60
        self.panel(x - width / 2 + 3, y - 26, width, 66, INK, 33)
        self.panel(x - width / 2, y - 32, width, 66, colour, 33)
        self.text(x, y - 1, s, 32)

    def dot(self, x, y, r, colour):
        self.d.ellipse((x - r, y - r, x + r, y + r), colour, INK, 4)

    def pause(self, t, seconds):
        """A shrinking time cue, separate from the question."""
        if 0 <= t < seconds:
            self.d.line((440, 676, 840, 676), WHITE, 12)
            self.d.line((440, 676, 840 - 400 * t / seconds, 676), INK, 12)


@dataclass(frozen=True)
class Scene:
    title: str
    seconds: float
    paint: Callable[[Stage, float], None]
    background: str = CREAM
    narration: str = ""
    pause: float = 0

    def frame(self, t):
        stage = Stage(self.background)
        stage.text(640, 92, self.title, 57)
        self.paint(stage, t)
        stage.pause(t - self.seconds + self.pause, self.pause)
        return stage.image
