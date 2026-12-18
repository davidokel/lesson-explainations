"""Accurate maps of Ireland and Europe from public-domain Natural Earth outlines.

Use these instead of drawing Ireland by hand. Every curated place is tested to
lie on land in the right county. Coordinates are WGS84 degrees. The map uses an
equirectangular projection scaled for the latitude of the view, so shapes and
the scale bar stay honest at this size.
"""

import json
from functools import lru_cache
from math import cos, radians

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from motion import ease
from studio import STYLES, Layout

from . import recipe

DATA = "assets/geo/ireland.json"

PROVINCES = {
    "Leinster": (
        "Carlow Dublin Kildare Kilkenny Laois Longford Louth Meath Offaly"
        " Westmeath Wexford Wicklow"
    ).split(),
    "Munster": "Clare Cork Kerry Limerick Tipperary Waterford".split(),
    "Connacht": "Galway Leitrim Mayo Roscommon Sligo".split(),
    # Natural Earth has no county lines inside Northern Ireland. All of it is in Ulster.
    "Ulster": ["Cavan", "Donegal", "Monaghan", "Northern Ireland"],
}

IRISH = {
    "Carlow": "Ceatharlach", "Cavan": "An Cabhán", "Clare": "An Clár",
    "Cork": "Corcaigh", "Donegal": "Dún na nGall", "Dublin": "Baile Átha Cliath",
    "Galway": "Gaillimh", "Kerry": "Ciarraí", "Kildare": "Cill Dara",
    "Kilkenny": "Cill Chainnigh", "Laois": "Laois", "Leitrim": "Liatroim",
    "Limerick": "Luimneach", "Longford": "An Longfort", "Louth": "Lú",
    "Mayo": "Maigh Eo", "Meath": "An Mhí", "Monaghan": "Muineachán",
    "Offaly": "Uíbh Fhailí", "Roscommon": "Ros Comáin", "Sligo": "Sligeach",
    "Tipperary": "Tiobraid Árann", "Waterford": "Port Láirge",
    "Westmeath": "An Iarmhí", "Wexford": "Loch Garman",
    "Wicklow": "Cill Mhantáin", "Northern Ireland": "Tuaisceart Éireann",
    "Leinster": "Laighin", "Munster": "An Mhumhain", "Connacht": "Connacht",
    "Ulster": "Ulaidh", "Belfast": "Béal Feirste", "Derry": "Doire",
    "Athlone": "Baile Átha Luain", "Killarney": "Cill Airne", "Tralee": "Trá Lí",
    "Drogheda": "Droichead Átha", "Dundalk": "Dún Dealgan",
    "Letterkenny": "Leitir Ceanainn", "Ennis": "Inis",
    "Castlebar": "Caisleán an Bharraigh", "Armagh": "Ard Mhacha",
    "Enniskillen": "Inis Ceithleann", "Shannon": "An tSionainn",
    "Lough Neagh": "Loch nEathach", "Lough Derg": "Loch Deirgeirt",
    "Lough Ree": "Loch Rí",
}

# name: (latitude, longitude, county). Curated, not copied from Natural Earth's
# populated places, which misplace at least one town. Tests check the county.
PLACES = {
    "Dublin": (53.350, -6.260, "Dublin"),
    "Cork": (51.898, -8.476, "Cork"),
    "Galway": (53.271, -9.057, "Galway"),
    "Limerick": (52.664, -8.627, "Limerick"),
    "Waterford": (52.259, -7.110, "Waterford"),
    "Kilkenny": (52.654, -7.245, "Kilkenny"),
    "Sligo": (54.277, -8.476, "Sligo"),
    "Athlone": (53.424, -7.941, "Westmeath"),
    "Killarney": (52.060, -9.504, "Kerry"),
    "Tralee": (52.271, -9.700, "Kerry"),
    "Drogheda": (53.718, -6.356, "Louth"),
    "Dundalk": (54.009, -6.405, "Louth"),
    "Letterkenny": (54.956, -7.734, "Donegal"),
    "Wexford": (52.337, -6.463, "Wexford"),
    "Ennis": (52.844, -8.986, "Clare"),
    "Castlebar": (53.855, -9.299, "Mayo"),
    "Belfast": (54.597, -5.930, "Northern Ireland"),
    "Derry": (54.997, -7.309, "Northern Ireland"),
    "Armagh": (54.350, -6.653, "Northern Ireland"),
    "Enniskillen": (54.344, -7.632, "Northern Ireland"),
    "Newgrange": (53.695, -6.476, "Meath"),
    "Glendalough": (53.010, -6.328, "Wicklow"),
    "Clonmacnoise": (53.326, -7.986, "Offaly"),
    "Rock of Cashel": (52.520, -7.891, "Tipperary"),
    "Céide Fields": (54.307, -9.457, "Mayo"),
    "Cliffs of Moher": (52.972, -9.426, "Clare"),
    "Giant's Causeway": (55.241, -6.512, "Northern Ireland"),
    "Carrauntoohil": (51.999, -9.743, "Kerry"),
    "Lugnaquilla": (52.967, -6.465, "Wicklow"),
    "Croagh Patrick": (53.760, -9.659, "Mayo"),
    "Slieve Donard": (54.180, -5.921, "Northern Ireland"),
    "Errigal": (55.035, -8.113, "Donegal"),
    "Benbulben": (54.368, -8.473, "Sligo"),
}

# west, south, east, north, frame box (left, top, right, bottom)
VIEWS = {
    "island": ((-10.75, 51.35, -5.35, 55.45), (420, 34, 860, 604)),
    "europe": ((-25.0, 34.0, 32.0, 67.5), (60, 34, 1220, 604)),
}


@lru_cache(1)
def geo():
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


class Projection:
    """Fit a lon/lat box into a frame rectangle without stretching either axis."""

    def __init__(self, view):
        (w, s, e, n), (l, t, r, b) = VIEWS[view]
        self.k = cos(radians((s + n) / 2))
        scale = min((r - l) / ((e - w) * self.k), (b - t) / (n - s))
        self.scale = scale
        self.x0 = (l + r) / 2 - (w + e) / 2 * self.k * scale
        self.y0 = (t + b) / 2 + (s + n) / 2 * scale

    def __call__(self, lon, lat):
        return (self.x0 + lon * self.k * self.scale, self.y0 - lat * self.scale)

    def km(self, distance):
        """Pixels for a ground distance in kilometres at the view's mid-latitude."""
        return distance / 111.2 * self.scale


def _rings(view):
    data = geo()
    if view == "europe":
        return data["europe"]
    return {**data["regions"], **{f"~{k}": v for k, v in data["neighbours"].items()}}


@lru_cache(64)
def mask(view, names):
    """Raster union of named regions. Shared borders vanish, so provinces dissolve."""
    project = Projection(view)
    m = Image.new("L", (1280, 720))
    d = ImageDraw.Draw(m)
    shapes = _rings(view)
    for name in names:
        for ring in shapes[name]:
            d.polygon([project(x, y) for x, y in ring], 255)
    return m


@lru_cache(1)
def lakes():
    project = Projection("island")
    m = Image.new("L", (1280, 720))
    d = ImageDraw.Draw(m)
    for rings in geo()["lakes"].values():
        for ring in rings:
            d.polygon([project(x, y) for x, y in ring], 255)
    return m


def expand(names, view="island"):
    """Accept counties, provinces, 'Ireland' or country names. Raise on anything else."""
    shapes = _rings(view)
    result = []
    for name in names:
        if view == "island" and name in PROVINCES:
            result += PROVINCES[name]
        elif view == "island" and name in ("Ireland", "Island of Ireland"):
            result += [k for k in shapes if not k.startswith("~")]
        elif view == "island" and name == "Republic of Ireland":
            result += [k for k in shapes if not k.startswith("~") and k != "Northern Ireland"]
        elif name in shapes and not name.startswith("~"):
            result.append(name)
        else:
            raise ValueError(f"Unknown region {name}. Use a county, province or country")
    return tuple(sorted(set(result)))


def palette(age):
    p = STYLES[age]
    dark = age in ("junior", "ty")
    return {
        "sea": "#0d2a40" if dark else "#d3e8ef",
        "shelf": "#16405a" if dark else "#e4f2f4",
        "land": "#2c4a5e" if dark else "#f7f0dc",
        "far": "#203a4d" if dark else "#e8e3d3",
        "line": "#58809b" if dark else "#a9a08a",
        "coast": "#9fc3d6" if dark else "#5d6f78",
        "water": "#3f86b0" if dark else "#7fb7d4",
        "focus": p.accent,
        "ink": p.ink,
        "mark": p.mark,
    }


@lru_cache(12)
def base(age, view):
    """The fixed map: sea, shallow-water halo, land, borders, lakes and river."""
    c = palette(age)
    data = geo()
    project = Projection(view)
    image = Image.new("RGB", (1280, 720), c["sea"])
    if view == "europe":
        land = mask(view, tuple(data["europe"]))
        image.paste(c["shelf"], mask=land.filter(ImageFilter.GaussianBlur(9)))
        image.paste(c["land"], mask=land)
        d = ImageDraw.Draw(image)
        for rings in data["europe"].values():
            for ring in rings:
                d.line([project(x, y) for x, y in ring], c["line"], 1)
        return image
    near = mask(view, tuple(k for k in _rings(view) if k.startswith("~")))
    island = mask(view, expand(["Ireland"]))
    shelf = ImageChops.lighter(near, island).filter(ImageFilter.GaussianBlur(14))
    image.paste(c["shelf"], mask=shelf)
    image.paste(c["far"], mask=near)
    image.paste(c["land"], mask=island)
    d = ImageDraw.Draw(image)
    for name, rings in data["regions"].items():
        for ring in rings:
            d.line([project(x, y) for x, y in ring], c["line"], 1)
    edge = ImageChops.subtract(island, island.filter(ImageFilter.MinFilter(3)))
    image.paste(c["coast"], mask=edge)
    for rings in data["lakes"].values():
        for ring in rings:
            d.polygon([project(x, y) for x, y in ring], c["water"])
    for lines in data["rivers"].values():
        for line in lines:
            d.line([project(x, y) for x, y in line], c["water"], 3, joint="curve")
    return image


def locate(place):
    """A curated name, or [label, latitude, longitude] supplied by the lesson."""
    if isinstance(place, str):
        if place not in PLACES:
            raise ValueError(f"Unknown place {place}. Give [label, latitude, longitude]")
        lat, lon, _ = PLACES[place]
        return place, lat, lon
    label, lat, lon = place
    return label, float(lat), float(lon)


def place_label(layout, text, x, y, side, age):
    """Keep leaders short: try both sides of the pin before moving up or down."""
    size = STYLES[age].size - 8
    face = STYLES[age].face(text, size)
    w, h = face.getlength(text) / 2 + 19, face.size * 0.78
    for dy in (0, -1, 1, -2, 2):
        for sx in (side, -side):
            cx, cy = x + sx * (w + 30), y + dy * (2 * h + 8)
            l, t, r, b = cx - w, cy - h, cx + w, cy + h
            if l < 30 or r > 1250 or t < 20 or b > 616:
                continue
            if any(l < R + 6 and r > L - 6 and t < B + 6 and b > T - 6 for L, T, R, B in layout.boxes):
                continue
            return layout.label(text, cx, cy, anchor=(x, y), size=size)
    raise ValueError("Too many places close together. Zoom or label fewer: " + text)


def scale_bar(s, project, age, km=100):
    c = palette(age)
    px = project.km(km)
    x, y = 1180 - px, 572
    s.d.rectangle((x, y, x + px, y + 7), c["ink"])
    s.d.rectangle((x + px / 2, y + 2, x + px, y + 5), c["sea"])
    face = STYLES[age].face(f"{km} km", 28, minimum=24)
    s.d.text((x + px / 2, y - 8), f"{km} km", fill=c["ink"], font=face, anchor="md")
    s.d.polygon([(1214, 470), (1201, 506), (1227, 506)], c["ink"])
    s.d.text((1214, 518), "N", fill=c["ink"], font=face, anchor="mt")


@recipe(
    "ireland",
    "geography history map ireland county province europe location route journey place irish scale",
    {"highlight": ["Munster"], "places": ["Cork", "Limerick"], "route": []},
    "Outlines are Natural Earth. Places are curated and tested to lie in their county. North is up.",
    inputs=(DATA, "studio.py"),
)
def ireland_map(
    s, t, age, highlight=(), places=(), route=(), view="island", lang="en", scale=True
):
    """Accurate map of Ireland or Europe. Highlight counties, provinces or countries,
    pin curated places or [label, lat, lon], and trace a route on the second phrase."""
    if view not in VIEWS or lang not in ("en", "ga"):
        raise ValueError("Use view island or europe and lang en or ga")
    project = Projection(view)
    c = palette(age)
    s.image.paste(base(age, view))
    start = s.beat(1, 1.0)
    if highlight:
        f = ease((t - 0.3) / STYLES[age].reveal / 2)
        area = mask(view, expand(highlight, view))
        if f > 0:
            if view == "island":
                area = ImageChops.subtract(area, lakes())
            tint = Image.new("RGB", (1280, 720), c["focus"])
            s.image.paste(tint, mask=area.point(lambda v: round(v * 0.62 * f)))
            edge = ImageChops.subtract(area, area.filter(ImageFilter.MinFilter(5)))
            s.image.paste(c["mark"], mask=edge.point(lambda v: round(v * f)))
    name = lambda n: IRISH.get(n, n) if lang == "ga" else n
    layout = Layout(s, age)
    points = [locate(p) for p in route]
    if points:
        f = max(0.0, min(1.0, (t - start) / 2.5))
        xy = [project(lon, lat) for _, lat, lon in points]
        legs = len(xy) - 1
        shown = xy[: 1 + int(f * legs)]
        if f < 1 and legs:
            i = int(f * legs)
            u = f * legs - i
            (x1, y1), (x2, y2) = xy[i], xy[i + 1]
            shown.append((x1 + (x2 - x1) * u, y1 + (y2 - y1) * u))
        if len(shown) > 1:
            s.d.line(shown, "#102135", 11, joint="curve")
            s.d.line(shown, c["focus"], 6, joint="curve")
            x, y = shown[-1]
            s.d.ellipse((x - 7, y - 7, x + 7, y + 7), c["focus"], "#102135", 2)
    pins = [locate(p) for p in places]
    shown = [project(lon, lat) for _, lat, lon in pins][: max(0, int((t - 0.4) / 0.35) + 1)]
    for x, y in shown:
        r = 9
        s.d.ellipse((x - r, y - r, x + r, y + r), c["focus"], "#102135", 3)
        layout.boxes.append((x - r, y - r, x + r, y + r))
    middle = (VIEWS[view][1][0] + VIEWS[view][1][2]) / 2
    for (label, _, _), (x, y) in zip(pins, shown):
        place_label(layout, name(label), x, y, -1 if x < middle else 1, age)
    if scale and age != "early":
        scale_bar(s, project, age, 100 if view == "island" else 500)
