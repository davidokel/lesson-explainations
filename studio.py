"""Shared, phone-first art direction for full-bleed scenes."""

from dataclasses import dataclass
from math import atan2, cos, sin

from motion import alternate, font, text_face

__all__ = ["STYLES", "Layout", "Style", "arrow", "camera", "font"]


@dataclass(frozen=True)
class Style:
    paper: str
    ink: str
    accent: str
    size: int
    radius: int
    rounded: bool = False
    wash: str = "#e0ebe9"
    mark: str = "#006b66"  # high contrast on paper, unlike the highlight fill
    reveal: float = 0.34

    def face(self, text, size, width=None, minimum=36):
        """Preserve the type hierarchy until a line needs fitting for mobile."""
        for pts in range(size, min(size, minimum) - 1, -1):
            face = text_face(pts, text) if self.rounded else alternate(pts)
            if width is None or face.getlength(text) <= width:
                return face
        raise ValueError("Shorten this line for phone: " + text)


STYLES = {
    "early": Style(
        "#fff7df", "#252649", "#ffd642", 54, 28, True, "#ffdda5", "#803d72", 0.50
    ),
    "middle": Style(
        "#fff7ed", "#202647", "#ffbc59", 48, 22, True, "#ffded1", "#913627", 0.44
    ),
    "senior": Style(
        "#effafa", "#113552", "#6cdcd2", 43, 14, False, "#cceae7", "#006b66", 0.38
    ),
    "junior": Style(
        "#0a1927", "#f5fcff", "#ffda76", 39, 6, False, "#193754", "#ffda76", 0.32
    ),
    "ty": Style(
        "#16212e", "#ffffff", "#92e7db", 38, 4, False, "#193d42", "#92e7db", 0.30
    ),
    "leaving": Style(
        "#f6f8fb", "#0d243b", "#6ad5cf", 38, 2, False, "#e4eaf3", "#254ea3", 0.26
    ),
}


def arrow(d, a, b, colour, width=7):
    angle = atan2(b[1] - a[1], b[0] - a[0])
    d.line([a, b], colour, width)
    d.polygon(
        [b]
        + [
            (b[0] - width * 3 * cos(angle + t), b[1] - width * 3 * sin(angle + t))
            for t in (-0.55, 0.55)
        ],
        colour,
    )


def camera(image, centre, zoom):
    """Crop around a tracked point without exposing the edges."""
    w, h = image.size
    if zoom < 1:
        raise ValueError("Zoom must be >= 1")
    x, y = [
        max(0, min(n - n / zoom, c - n / (2 * zoom)))
        for n, c in zip(image.size, centre)
    ]
    return image.resize((1280, 720), box=(x, y, x + w / zoom, y + h / zoom))


class Layout:
    def __init__(self, stage, age):
        self.s = stage
        self.style = STYLES[age]
        self.boxes = []

    def label(self, text, x, y, anchor=None, focus=False, size=None):
        p = self.style
        face = p.face(text, size or p.size)
        w = face.getlength(text) / 2 + 19
        h = face.size * 0.78
        x = max(32 + w, min(1248 - w, x))
        for offset in (0, 1, -1, 2, -2, 3, -3):
            cy = y + offset * (2 * h + 12)
            box = (x - w, cy - h, x + w, cy + h)
            l, t, r, b = box
            if (
                l < 30
                or r > 1250
                or t < 20
                or b > 616
                or any(
                    l < R + 6 and r > L - 6 and t < B + 6 and b > T - 6
                    for L, T, R, B in self.boxes
                )
            ):
                continue
            self.boxes.append(box)
            d = self.s.d
            if anchor:
                u, v = anchor
                end = (max(l, min(r, u)), max(t, min(b, v)))
                d.line([anchor, end], "#102135", 9)
                d.line([anchor, end], p.accent, 4)
                radius = 12 if p.rounded else 9
                d.ellipse(
                    (u - radius, v - radius, u + radius, v + radius),
                    p.accent,
                    "#102135",
                    3,
                )
            d.rounded_rectangle(
                box,
                p.radius,
                p.accent if focus else p.paper,
                "#102135" if focus else p.mark,
                3 if p.rounded else 2,
            )
            d.text(
                (x, cy),
                text,
                fill="#101c2b" if focus else p.ink,
                font=face,
                anchor="mm",
            )
            return box
        raise ValueError("Recompose label for phone: " + text)
