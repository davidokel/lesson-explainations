"""Draw a single idea per frame. All coordinates use a 1280 × 720 stage."""

from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
import inspect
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


# Every stage is drawn at twice the size and box-filtered down, so edges, curves
# and strokes come out smooth. Painters keep using 1280 x 720 coordinates: the
# proxies below scale geometry, line widths, radii and fonts on the way in.
SS = 2


def _scaled(value):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value * SS
    if isinstance(value, (list, tuple)):
        return type(value)(_scaled(v) for v in value)
    return value


@lru_cache(None)
def _big(face):
    """The same face at the supersampled size, keeping Fredoka's weight axis."""
    path = str(getattr(face, "path", ""))
    if path.endswith("Fredoka.ttf"):
        return font(face.size * SS)
    if path.endswith("OpenSans-Bold.ttf"):
        return alternate(face.size * SS)
    return face.font_variant(size=face.size * SS)


_MEASURE = ImageDraw.Draw(Image.new("RGB", (1, 1)))
_SCALE = {"xy", "radius", "width", "stroke_width", "spacing", "bounding_circle"}


class Draw:
    """ImageDraw in stage coordinates, drawing on the supersampled canvas."""

    def __init__(self, image, mode=None):
        self._d = ImageDraw.Draw(image, mode)

    def _call(self, name, *args, **kw):
        method = getattr(ImageDraw.ImageDraw, name)
        bound = inspect.signature(method).bind(self._d, *args, **kw)
        bound.apply_defaults()
        a = bound.arguments
        for key in _SCALE & a.keys():
            if key == "width":
                a[key] = max(a[key], 1) * SS if name == "line" else a[key] * SS
            else:
                a[key] = _scaled(a[key])
        if a.get("font") is not None:
            a["font"] = _big(a["font"])
        if name == "point":
            for x, y in _points(a["xy"]):
                self._d.rectangle((x, y, x + SS - 1, y + SS - 1), a.get("fill"))
            return None
        return method(*bound.args, **bound.kwargs)

    def textbbox(self, xy, text, font=None, *args, **kw):
        return _MEASURE.textbbox(xy, text, font, *args, **kw)

    def textlength(self, text, font=None, *args, **kw):
        return _MEASURE.textlength(text, font, *args, **kw)

    def __getattr__(self, name):
        if name in {"line", "ellipse", "rectangle", "rounded_rectangle", "polygon",
                    "arc", "pieslice", "chord", "regular_polygon", "text", "point"}:
            return lambda *args, **kw: self._call(name, *args, **kw)
        raise AttributeError(name)


def _points(xy):
    flat = list(xy)
    if flat and isinstance(flat[0], (int, float)):
        return list(zip(flat[0::2], flat[1::2]))
    return [tuple(p) for p in flat]


class Canvas:
    """The stage image. Pasted art is upscaled; reads see the finished frame."""

    def __init__(self, hi):
        self.hi = hi
        self.size = (hi.width // SS, hi.height // SS)
        self.width, self.height = self.size
        self._cache = {}

    def _up(self, im, resample=Image.Resampling.BICUBIC):
        if isinstance(im, Canvas):
            return im.hi  # another stage: already at full resolution
        if not isinstance(im, Image.Image):
            return im
        key = id(im)
        hit = self._cache.get(key)
        if hit is None or hit[0] is not im:
            hit = (im, im.resize((im.width * SS, im.height * SS), resample))
            self._cache[key] = hit
        return hit[1]

    def paste(self, im, box=None, mask=None):
        self.hi.paste(
            self._up(im),
            _scaled(box) if box is not None else None,
            self._up(mask, Image.Resampling.BILINEAR) if mask is not None else None,
        )

    def final(self):
        return self.hi.reduce(SS)

    def __getattr__(self, name):
        return getattr(self.final(), name)


# Plain background colours are drawn as a soft gradient of the same hue.
LIT = True
# White and black stay flat: they are canvases for footage, stills and keys.
FLAT = {"#ffffff", "white", "#000000", "black"}


class Stage:
    def __init__(self, background):
        # A background is a colour or a painter, such as a lit kit.look backdrop.
        flat = WHITE if callable(background) else background
        self.hi = Image.new("RGB", (1280 * SS, 720 * SS), flat)
        self.image = Canvas(self.hi)
        self.d = Draw(self.hi)
        if callable(background):
            background(self)
        elif LIT and str(background).lower() not in FLAT:
            from kit import look

            self.hi.paste(look._backdrop(*look.tinted(background)))

    def overlay(self):
        """A translucent drawing layer in stage coordinates."""
        return Draw(self.hi, "RGBA")

    def text(self, x, y, s, size=44, colour=INK):
        face = text_face(size, s)
        bounds = self.d.textbbox((x, y), s, font=face, anchor="mm")
        if bounds[0] < 30 or bounds[2] > 1250 or bounds[1] < 20 or bounds[3] > 700:
            raise ValueError(f"Text outside safe area: {s}")
        self.d.text((x, y), s, font=face, anchor="mm", fill=colour)

    def panel(self, x, y, w, h, colour, r=26, stroke=5):
        """A rounded card. Outlined panels are drawn lit: a soft shadow and a
        fine tonal edge replace the old heavy ink outline; an ink panel, once
        a hand-drawn shadow, becomes a real soft one."""
        from kit import look

        box = (x, y, x + w, y + h)
        if not stroke:
            self.d.rounded_rectangle(box, r, colour)
        elif colour == INK:
            look.shadow(self, box, r)
        else:
            look.shadow(self, (x, y + 3, x + w, y + h + 3), r, 0.55)
            self.d.rounded_rectangle(box, r, colour, look.edge(colour), 2)

    def badge(self, x, y, s, colour=GOLD):
        from kit import look

        look.pill(self, x, y - 1, s, colour, 32)

    def dot(self, x, y, r, colour):
        from kit import look

        look.sphere(self, x, y, r, colour)

    phrases = ()
    # (fps, codes): one mouth shape per frame, read from this scene's speech.
    mouths = ()

    def mouth(self, t):
        """The speaker's mouth shape at t (see lipsync.py), or "X" at rest."""
        from lipsync import fallback

        if self.mouths:
            fps, codes = self.mouths
            i = int(t * fps)
            return codes[i] if 0 <= i < len(codes) else "X"
        return fallback(self.phrases, t)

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
    mouths: tuple = ()

    def frame(self, t):
        stage = Stage(self.background)
        stage.phrases = self.phrases
        stage.mouths = self.mouths
        if not self.full_bleed:
            # One short title entrance, followed by a stable reading position.
            stage.text(640, 88 + tween(t, 0, 0.36, -17, 0), self.title, 62)
        self.paint(stage, t)
        stage.pause(t - self.seconds + self.pause, self.pause)
        return stage.image.final()
