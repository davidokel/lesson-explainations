"""Draw a single idea per frame. All coordinates use a 1280 × 720 stage."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from math import ceil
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
    face = ImageFont.truetype(str(Path(__file__).parent / "assets/Fredoka.ttf"), size)
    face.set_variation_by_axes([610, 100])
    return face


@lru_cache(128)
def text_face(size, label):
    """Keep Irish and maths text legible, catch missing glyphs before export."""
    primary = font(size)
    for face in (primary, alternate(size)):
        missing = bytes(face.getmask(chr(0xFFFF)))
        if all(
            bytes(face.getmask(c)) != missing for c in set(label) if not c.isascii()
        ):
            return face
    raise ValueError(
        f"Missing glyph in {label!r}. Draw the symbol or use another font."
    )


@lru_cache(None)
def alternate(size):
    return ImageFont.truetype(
        str(Path(__file__).parent / "assets/OpenSans-Bold.ttf"), size
    )


class Stage:
    def __init__(self, background):
        self.image = Image.new("RGB", (1280, 720), background)
        self.d = ImageDraw.Draw(self.image)

    def text(self, x, y, s, size=44, colour=INK):
        face = text_face(size, s)
        bounds = self.d.textbbox((x, y), s, font=face, anchor="mm")
        if bounds[0] < 30 or bounds[2] > 1250 or bounds[1] < 20 or bounds[3] > 700:
            raise ValueError(f"Text outside safe area: {s}")
        self.d.text((x, y), s, font=face, anchor="mm", fill=colour)

    def panel(self, x, y, w, h, colour, r=26, stroke=5):
        self.d.rounded_rectangle((x, y, x + w, y + h), r, colour, INK, stroke)

    def badge(self, x, y, s, colour=GOLD):
        width = text_face(32, s).getlength(s) + 60
        self.panel(x - width / 2 + 3, y - 26, width, 66, INK, 33)
        self.panel(x - width / 2, y - 32, width, 66, colour, 33)
        self.text(x, y - 1, s, 32)

    def dot(self, x, y, r, colour):
        self.d.ellipse((x - r, y - r, x + r, y + r), colour, INK, 4)

    phrases = ()

    def beat(self, index, fallback):
        """Start of a zero-based spoken phrase, with silent timing fallback."""
        return self.phrases[index][0] if 0 <= index < len(self.phrases) else fallback

    def pause(self, t, seconds):
        """Count down only the quiet interval after the question."""
        if 0 <= t < seconds:
            self.d.rounded_rectangle((218,632,1062,700),22,CREAM)
            self.text(298, 666, "Think", 30)
            self.panel(374, 653, 534, 27, WHITE, 13, 3)
            width = round(522 * (1 - t / seconds))
            if width:
                self.d.rounded_rectangle((380, 659, 380 + width, 674), 7, INK)
            self.text(970, 666, f"{ceil(seconds - t)} s", 30)


@dataclass(frozen=True)
class Scene:
    title: str
    seconds: float
    paint: Callable[[Stage, float], None]
    background: str = CREAM
    narration: str = ""
    pause: float = 0
    hint: str = ""
    speaker: str = "af_heart"
    cue: str = ""
    full_bleed: bool = False
    speed: float | None = None

    visual_key: str = ""
    # Elapsed seconds for each spoken phrase, excluding the quiet countdown.
    phrases: tuple[tuple[float, float, str], ...] = ()
    prompt: str = ""

    def frame(self, t):
        stage = Stage(self.background)
        stage.phrases = self.phrases
        if not self.full_bleed:
            # One short title entrance, followed by a stable reading position.
            stage.text(640, 88 + tween(t, 0, 0.36, -17, 0), self.title, 62)
        self.paint(stage, t)
        stage.pause(t - self.seconds + self.pause, self.pause)
        return stage.image
