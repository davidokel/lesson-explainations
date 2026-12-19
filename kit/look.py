"""Clean, lit 2D parts: the polish layer every illustrated lesson builds on.

The house look is outline-free shapes lit from the top left: soft gradients,
a gentle drop shadow under anything that floats, glossy highlights on round
things and a vignette that pulls the eye to the centre. Everything is drawn at
the stage's supersampled size, cached as a sprite and composited, so frames
stay fast. Coordinates are 1280 x 720 stage units like the rest of the kit.
"""

from functools import lru_cache

import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter

from motion import SS


def _rgb(colour):
    if isinstance(colour, str):
        colour = ImageColor.getrgb(colour)
    return np.array(colour[:3], dtype=np.float32)


def _mix(a, b, f):
    return a + (b - a) * f


def blit(s, sprite, x, y):
    """Composite a supersampled RGBA sprite with its centre at stage (x, y)."""
    left = round(x * SS - sprite.width / 2)
    top = round(y * SS - sprite.height / 2)
    s.hi.paste(sprite, (left, top), sprite)


@lru_cache(64)
def _backdrop(top, bottom, glow, vignette):
    w, h = 1280 * SS, 720 * SS
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = (yy / h)[..., None]
    img = _mix(_rgb(top), _rgb(bottom), v)
    if glow:
        gx, gy, colour, strength = glow
        d = np.hypot((xx - gx * SS) / w, (yy - gy * SS) / h)
        img = _mix(img, _rgb(colour), (strength * np.exp(-(d / 0.32) ** 2))[..., None])
    if vignette:
        d = np.hypot(xx / w - 0.5, (yy / h - 0.5) * 0.8)
        img *= (1 - vignette * np.clip((d - 0.25) / 0.45, 0, 1) ** 1.6)[..., None]
    # A whisper of grain stops large gradients from banding after compression.
    img += np.random.default_rng(3).normal(0, 1.2, img.shape[:2])[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def backdrop(s, top, bottom, glow=None, vignette=0.35):
    """Vertical gradient with an optional soft light pool (x, y, colour, 0-1)."""
    s.hi.paste(_backdrop(top, bottom, glow, vignette))


@lru_cache(256)
def _sphere(r, colour, light):
    """A glossy ball lit from the top left, with a soft contact shadow."""
    R = r * SS
    pad = int(R * 0.6)
    size = 2 * (R + pad)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = cy = size / 2
    nx, ny = (xx - cx) / R, (yy - cy) / R
    rr = np.hypot(nx, ny)
    inside = np.clip((1 - rr) * R / 1.2, 0, 1)
    nz = np.sqrt(np.clip(1 - rr**2, 0, 1))
    lx, ly, lz = -0.45, -0.6, 0.66
    diffuse = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
    base = _rgb(colour)
    dark = base * 0.55
    lit = _mix(base, np.array([255.0, 255.0, 255.0]), 0.28)
    rgb = _mix(dark, lit, (diffuse**0.9)[..., None])
    # Bounce light along the lower rim keeps the shadow side from going dead.
    rim = np.clip((rr - 0.72) / 0.28, 0, 1) * np.clip(ny, 0, 1)
    rgb = _mix(rgb, _mix(base, np.array([255.0, 255.0, 255.0]), 0.35), (0.45 * rim)[..., None])
    if light:
        spec = np.exp(-(((nx + 0.38) ** 2 + (ny + 0.42) ** 2) / 0.035))
        rgb = _mix(rgb, np.array([255.0, 255.0, 255.0]), (0.85 * spec)[..., None])
    alpha = inside * 255
    ball = np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8)
    sprite = Image.new("RGBA", (size, size))
    shadow = Image.new("L", (size, size))
    ImageDraw.Draw(shadow).ellipse(
        (cx - R * 0.95, cy + R * 0.55, cx + R * 0.95, cy + R * 1.15), 70
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(R * 0.22))
    sprite.paste((10, 20, 40, 255), (0, 0), shadow)
    sprite.alpha_composite(Image.fromarray(ball, "RGBA"))
    return sprite


def sphere(s, x, y, r, colour, light=True):
    """Draw a lit ball of radius r: particles, cells, molecules, planets."""
    if not isinstance(colour, str):
        colour = "#%02x%02x%02x" % tuple(colour[:3])
    blit(s, _sphere(max(1, round(r)), colour, light), x, y)


@lru_cache(64)
def _glow(r, colour, strength):
    R = r * SS
    size = 2 * R
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    d = np.hypot(xx - R, yy - R) / R
    a = np.clip(1 - d, 0, 1) ** 2 * 255 * strength
    rgb = np.broadcast_to(_rgb(colour), (size, size, 3))
    return Image.fromarray(np.dstack([rgb, a]).astype(np.uint8), "RGBA")


def glow(s, x, y, r, colour, strength=0.6):
    """A soft halo to mark the thing being followed."""
    blit(s, _glow(round(r), colour, strength), x, y)


@lru_cache(128)
def _card(w, h, radius, fill, shade, lift):
    W, H, R = w * SS, h * SS, radius * SS
    pad = int(lift * SS * 2.2) + 2
    sprite = Image.new("RGBA", (W + 2 * pad, H + 2 * pad))
    if lift:
        shadow = Image.new("L", sprite.size)
        ImageDraw.Draw(shadow).rounded_rectangle(
            (pad, pad + lift * SS * 0.6, pad + W, pad + H + lift * SS * 0.6), R, 85
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(lift * SS * 0.7))
        sprite.paste((8, 16, 36, 255), (0, 0), shadow)
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), R, 255)
    v = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top = _mix(_rgb(fill), np.array([255.0, 255.0, 255.0]), shade)
    body = _mix(top, _rgb(fill), np.clip(v * 1.6, 0, 1))
    body = np.broadcast_to(body, (H, W, 3))
    face = Image.fromarray(np.clip(body, 0, 255).astype(np.uint8), "RGB")
    sprite.paste(face, (pad, pad), mask)
    # A thin light edge along the top reads as a bevel without a black outline.
    edge = Image.new("L", (W, H))
    ImageDraw.Draw(edge).rounded_rectangle((0, 0, W - 1, H - 1), R, None, 70, 2 * SS)
    edge.paste(0, (0, H // 3, W, H))
    sprite.paste((255, 255, 255, 255), (pad, pad), edge)
    return sprite


def card(s, box, fill, radius=24, shade=0.12, lift=10):
    """A floating rounded panel: gradient face, light top edge, soft shadow."""
    l, t, r, b = (round(v) for v in box)
    blit(s, _card(r - l, b - t, radius, fill, shade, lift), (l + r) / 2, (t + b) / 2)


@lru_cache(16)
def _tank(w, h, water_top, water_bottom):
    """A glass tank seen face-on: water gradient, back-wall depth, glass glints."""
    W, H = w * SS, h * SS
    pad = 22 * SS
    sprite = Image.new("RGBA", (W + 2 * pad, H + 2 * pad))
    shadow = Image.new("L", sprite.size)
    ImageDraw.Draw(shadow).rounded_rectangle(
        (pad + 10 * SS, pad + H - 6 * SS, pad + W - 10 * SS, pad + H + 16 * SS), 20 * SS, 120
    )
    sprite.paste((5, 12, 28, 255), (0, 0), shadow.filter(ImageFilter.GaussianBlur(12 * SS)))
    R = 30 * SS
    mask = Image.new("L", (W, H))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), R, 255)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    water = _mix(_rgb(water_top), _rgb(water_bottom), (yy / H)[..., None])
    # Brighter in the middle, darker at the ends: the water has depth.
    water *= (1.04 - 0.16 * ((xx / W - 0.5) * 2) ** 2)[..., None]
    caustic = 0.5 + 0.5 * np.sin(xx / (38 * SS) + 2.2 * np.sin(yy / (60 * SS)))
    water += (caustic * 7 * (1 - yy / H))[..., None]
    body = Image.fromarray(np.clip(water, 0, 255).astype(np.uint8), "RGB")
    sprite.paste(body, (pad, pad), mask)
    d = ImageDraw.Draw(sprite)
    d.rounded_rectangle((pad, pad, pad + W - 1, pad + H - 1), R, None, (220, 240, 255, 150), 3 * SS)
    d.rounded_rectangle(
        (pad + 5 * SS, pad + 5 * SS, pad + W - 6 * SS, pad + H - 6 * SS), R - 5 * SS, None,
        (255, 255, 255, 40), 2 * SS,
    )
    glint = Image.new("L", sprite.size)
    g = ImageDraw.Draw(glint)
    g.rounded_rectangle((pad + 26 * SS, pad + 18 * SS, pad + 34 * SS, pad + H * 0.55), 4 * SS, 70)
    g.rounded_rectangle((pad + 44 * SS, pad + 18 * SS, pad + 48 * SS, pad + H * 0.35), 2 * SS, 45)
    sprite.paste((255, 255, 255, 255), (0, 0), glint.filter(ImageFilter.GaussianBlur(1.5 * SS)))
    return sprite


def tank(s, box, water_top="#5cc4ea", water_bottom="#1f6fa8"):
    """Glass tank of water filling box (left, top, right, bottom)."""
    l, t, r, b = (round(v) for v in box)
    blit(s, _tank(r - l, b - t, water_top, water_bottom), (l + r) / 2, (t + b) / 2)


def arrow(s, a, b, colour="#ffffff", width=8, head=22):
    """A clean arrow with a rounded tail and a sharp head."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / n, dy / n
    bx, by = x1 - ux * head, y1 - uy * head
    s.d.line((x0, y0, bx, by), colour, width)
    s.d.ellipse((x0 - width / 2, y0 - width / 2, x0 + width / 2, y0 + width / 2), colour)
    px, py = -uy, ux
    s.d.polygon(
        [(x1, y1), (bx + px * head * 0.62, by + py * head * 0.62),
         (bx - px * head * 0.62, by - py * head * 0.62)],
        colour,
    )


def pill(s, x, y, label, fill="#FFFFFF", size=32, colour=None, lift=6):
    """A floating label: soft card sized to its text. No black outline."""
    from motion import INK, text_face

    width = text_face(size, label).getlength(label) + size * 1.6
    height = size * 1.75
    card(s, (x - width / 2, y - height / 2, x + width / 2, y + height / 2), fill,
         radius=height / 2, shade=0.25, lift=lift)
    s.text(x, y - 1, label, size, colour or INK)


def caption(s, label, y=596, size=38):
    """The on-screen sentence, on a frosted strip so it reads over any scene."""
    pill(s, 640, y, label, "#FFFFFF", size, lift=8)


def sky(top="#F3F9FF", bottom="#CFE3F4", glow=(640, 360, "#FFFFFF", 0.55), vignette=0.22):
    """A Scene background painter: airy studio gradient with a pool of light."""

    def paint(s):
        backdrop(s, top, bottom, glow, vignette)

    paint.__name__ = f"sky_{top}_{bottom}"
    return paint


STUDIO = sky()
WARM = sky("#FFF8EC", "#F3DFC4", (640, 380, "#FFFFFF", 0.5))


def edge(colour):
    """A fine edge a little darker than the fill: definition without an outline."""
    return tuple(int(v * 0.78) for v in _rgb(colour))


@lru_cache(256)
def _shadow(w, h, r, strength):
    blur = 9 * SS
    pad = 3 * blur
    W, H = w * SS, h * SS
    mask = Image.new("L", (W + 2 * pad, H + 2 * pad))
    ImageDraw.Draw(mask).rounded_rectangle(
        (pad, pad + 6 * SS, pad + W, pad + H + 6 * SS), r * SS, round(95 * strength)
    )
    mask = mask.filter(ImageFilter.GaussianBlur(blur))
    sprite = Image.new("RGBA", mask.size, (10, 18, 40, 0))
    sprite.putalpha(mask)
    return sprite


def shadow(s, box, r=24, strength=1.0):
    """A soft drop shadow under the rounded box (left, top, right, bottom)."""
    l, t, rr, b = (round(v) for v in box)
    if rr - l < 2 or b - t < 2:
        return
    blit(s, _shadow(rr - l, b - t, round(min(r, (rr - l) / 2, (b - t) / 2)), strength),
         (l + rr) / 2, (t + b) / 2)


@lru_cache(256)
def _disc(r, colour, shade, lift):
    R = r * SS
    pad = int(lift * SS * 2.5) + 2
    size = 2 * (R + pad)
    c = size / 2
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    d = np.hypot(xx - c, yy - c) / R
    # Brighter towards the top left, like the spheres, but nearly flat.
    light = np.clip(1 - ((xx - c + R * 0.5) ** 2 + (yy - c + R * 0.6) ** 2) ** 0.5 / (2.2 * R), 0, 1)
    base = _rgb(colour)
    rgb = _mix(base * (1 - shade * 0.6), _mix(base, np.array([255.0] * 3), shade), light[..., None])
    alpha = np.clip((1 - d) * R / 1.2, 0, 1) * 255
    face = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha]).astype(np.uint8), "RGBA")
    sprite = Image.new("RGBA", (size, size))
    if lift:
        m = Image.new("L", (size, size))
        o = lift * SS * 0.6
        ImageDraw.Draw(m).ellipse((c - R, c - R + o, c + R, c + R + o), 90)
        m = m.filter(ImageFilter.GaussianBlur(lift * SS * 0.8))
        sprite.paste((10, 18, 40, 255), (0, 0), m)
    sprite.alpha_composite(face)
    return sprite


def disc(s, x, y, r, colour, shade=0.18, lift=0):
    """A flat round shape with a whisper of light: plates, pizzas, cakes, cells."""
    if not isinstance(colour, str):
        colour = "#%02x%02x%02x" % tuple(colour[:3])
    blit(s, _disc(max(1, round(r)), colour, shade, lift), x, y)


def lighten(colour, f):
    return tuple(int(v) for v in _mix(_rgb(colour), np.array([255.0] * 3), f))


def darken(colour, f):
    return tuple(int(v) for v in _rgb(colour) * (1 - f))


def tinted(colour):
    """Turn a flat background colour into a softly lit one of the same hue.
    Light colours get a bright pool of light; dark ones only a faint lift,
    so night scenes stay deep instead of turning grey."""
    r, g, b = _rgb(colour)
    luma = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
    lift = 0.35 if luma > 0.45 else 0.06
    pool = 0.35 if luma > 0.45 else 0.05
    top = "#%02x%02x%02x" % lighten(colour, lift)
    bottom = "#%02x%02x%02x" % darken(colour, 0.05 if luma > 0.45 else 0.25)
    glow = "#FFFFFF" if luma > 0.45 else "#%02x%02x%02x" % lighten(colour, 0.3)
    return (top, bottom, (640, 300, glow, pool), 0.2 if luma > 0.45 else 0.35)


def figure(s, x, foot, height, robe="#6B4A32", skin="#E0A988", reach=0.0):
    """A person for scale: robed, hooded, one arm raised by reach (0-1).

    Put one beside anything whose size matters ("way above my head")."""
    d, h = s.d, height
    shadow(s, (x - 0.3 * h, foot - 0.05 * h, x + 0.3 * h, foot + 0.05 * h), 0.05 * h, 0.8)
    # Robe: a lit front and a shaded right side.
    body = [(x - 0.2 * h, foot), (x - 0.09 * h, foot - 0.78 * h), (x + 0.09 * h, foot - 0.78 * h), (x + 0.2 * h, foot)]
    d.polygon(body, robe)
    d.polygon([(x + 0.05 * h, foot), (x + 0.06 * h, foot - 0.78 * h), (x + 0.09 * h, foot - 0.78 * h), (x + 0.2 * h, foot)], darken(robe, 0.25))
    d.line((x - 0.12 * h, foot - 0.42 * h, x + 0.12 * h, foot - 0.42 * h), darken(robe, 0.35), max(2, round(0.03 * h)))
    # The raised arm swings up from the shoulder.
    sx, sy = x - 0.08 * h, foot - 0.7 * h
    hx, hy = sx - 0.2 * h * (1 - reach), sy + 0.25 * h * (1 - reach) - 0.42 * h * reach
    d.line((sx, sy, hx, hy), robe, max(3, round(0.08 * h)))
    d.ellipse((hx - 0.045 * h, hy - 0.045 * h, hx + 0.045 * h, hy + 0.045 * h), skin)
    # Hood and face.
    d.ellipse((x - 0.12 * h, foot - h, x + 0.12 * h, foot - 0.76 * h), darken(robe, 0.1))
    d.ellipse((x - 0.075 * h, foot - 0.95 * h, x + 0.075 * h, foot - 0.8 * h), skin)
    return hx, hy


def bell(s, x, y, size, swing=0.0, colour="#E3A93A"):
    """A hand bell hanging at (x, y), tipped by swing (-1 to 1)."""
    from math import cos, sin

    a = 0.5 * swing
    rot = lambda px, py: (x + px * cos(a) - py * sin(a), y + px * sin(a) + py * cos(a))
    w, h = size * 0.5, size
    d = s.d
    d.line([rot(0, -0.35 * h), rot(0, 0)], darken(colour, 0.4), max(2, round(size * 0.08)))
    d.polygon([rot(-0.28 * w, 0), rot(0.28 * w, 0), rot(w, 0.85 * h), rot(-w, 0.85 * h)], colour)
    d.polygon([rot(0.1 * w, 0), rot(0.28 * w, 0), rot(w, 0.85 * h), rot(0.5 * w, 0.85 * h)], darken(colour, 0.2))
    d.polygon([rot(-1.1 * w, 0.8 * h), rot(1.1 * w, 0.8 * h), rot(1.1 * w, h), rot(-1.1 * w, h)], darken(colour, 0.1))
    cx, cy = rot(0.25 * w * swing, 1.08 * h)
    d.ellipse((cx - 0.15 * size, cy - 0.15 * size, cx + 0.15 * size, cy + 0.15 * size), darken(colour, 0.45))


def mouth(s, x, y, w, code, lip="#742E38", inside="#3A1420", teeth="#FFF8EC", tongue="#E8707E"):
    """Draw a speaking mouth of width w centred at (x, y) for a lipsync code.

    X rest, M lips pressed, S teeth, E wide, A open, O round. Pair it with
    s.mouth(t) so the shape follows the actual speech."""
    d = s.d
    if code == "X":
        d.arc((x - w / 2, y - w * 0.22, x + w / 2, y + w * 0.12), 20, 160, lip, max(3, round(w / 12)))
        return
    if code == "M":
        d.line((x - w * 0.38, y, x + w * 0.38, y), lip, max(4, round(w / 9)))
        return
    sizes = {"S": (0.5, 0.13), "E": (0.52, 0.2), "A": (0.4, 0.34), "O": (0.24, 0.3)}
    rx, ry = (w * v for v in sizes[code])
    blit(s, _mouth_sprite(code, round(rx * SS), round(ry * SS), max(3, round(w / 14)) * SS, lip, inside, teeth, tongue), x, y)


@lru_cache(maxsize=256)
def _mouth_sprite(code, rx, ry, rim, lip, inside, teeth, tongue):
    """The opening, clipped to its lip line: teeth across the top, tongue below."""
    W, H = 2 * rx + rim, 2 * ry + rim
    art = Image.new("RGBA", (W, H), inside)
    d = ImageDraw.Draw(art)
    o = rim // 2
    if code == "S":
        d.rectangle((0, 0, W, H), teeth)
        d.line((o, H // 2, W - o, H // 2), darken(teeth, 0.25), max(1, rim // 3))
    elif code in ("E", "A"):
        d.rectangle((0, 0, W, o + ry * (0.75 if code == "E" else 0.5)), teeth)
    if code in ("A", "O"):
        d.ellipse((W / 2 - rx * 0.62, o + ry * 1.15, W / 2 + rx * 0.62, o + ry * 2.3), tongue)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((o, o, W - o, H - o), 255)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(art, (0, 0), mask)
    ImageDraw.Draw(out).ellipse((o, o, W - o, H - o), outline=lip, width=rim)
    return out
