"""Build assets/geo/ireland.json from public-domain Natural Earth 1:10m and 1:50m GeoJSON.

Download from github.com/nvkelso/natural-earth-vector (geojson/), then run
    python engines/geo_ireland.py FOLDER
The output keeps county polygons for the Republic, Northern Ireland as one
region (Natural Earth splits it into local districts, not the six counties),
named lakes, the Shannon and nearby land for context. Place coordinates are
curated in kit/ireland.py rather than copied, because some source points are wrong.
"""

import json
import sys
from pathlib import Path

# Natural Earth splits several counties into administrative areas.
MERGE = {
    "Dún Laoghaire–Rathdown": "Dublin",
    "Fingal": "Dublin",
    "South Dublin": "Dublin",
    "North Tipperary": "Tipperary",
    "South Tipperary": "Tipperary",
    "Laoighis": "Laois",
}
BOX = (-11.2, 51.2, -4.6, 55.6)
EUROPE = (-27, 33, 36, 72)


def simplify(points, tolerance):
    """Douglas-Peucker on a closed or open ring of [lon, lat]."""
    if len(points) < 4:
        return points
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        a, b = stack.pop()
        (x1, y1), (x2, y2) = points[a], points[b]
        dx, dy = x2 - x1, y2 - y1
        norm = (dx * dx + dy * dy) ** 0.5
        best, index = 0, None
        for i in range(a + 1, b):
            x, y = points[i]
            # A closed ring starts and ends at one point: measure from it.
            d = (
                abs(dy * (x - x1) - dx * (y - y1)) / norm
                if norm
                else ((x - x1) ** 2 + (y - y1) ** 2) ** 0.5
            )
            if d > best:
                best, index = d, i
        if index is not None and best > tolerance:
            keep[index] = True
            stack += [(a, index), (index, b)]
    return [p for p, k in zip(points, keep) if k]


def polygons(geometry):
    if geometry["type"] == "Polygon":
        return [geometry["coordinates"]]
    if geometry["type"] == "MultiPolygon":
        return geometry["coordinates"]
    return []


def compact(rings, tolerance, box=None):
    result = []
    for ring in rings:
        if box and not any(
            box[0] <= x <= box[2] and box[1] <= y <= box[3] for x, y in ring
        ):
            continue
        ring = simplify(ring, tolerance)
        if len(ring) >= 4:
            result.append([[round(x, 3), round(y, 3)] for x, y in ring])
    return result


def outer_rings(geometry, tolerance, box=None):
    # Keep only exterior rings. Lakes are drawn separately on top.
    return compact([poly[0] for poly in polygons(geometry)], tolerance, box)


def build(folder):
    folder = Path(folder)
    load = lambda name: json.loads((folder / f"{name}.geojson").read_text())
    regions = {}
    for f in load("ne_10m_admin_1_states_provinces")["features"]:
        p = f["properties"]
        if p["adm0_a3"] == "IRL":
            name = MERGE.get(p["name"], p["name"])
        elif p["adm0_a3"] == "GBR" and p.get("region") == "Northern Ireland":
            name = "Northern Ireland"
        else:
            continue
        regions.setdefault(name, []).extend(outer_rings(f["geometry"], 0.004))
    lakes = {}
    for f in load("ne_10m_lakes")["features"]:
        name = f["properties"].get("name")
        rings = outer_rings(f["geometry"], 0.003, BOX)
        if name and rings and all(BOX[0] < x < -5.3 for r in rings for x, _ in r):
            lakes[name] = rings
    rivers = {}
    for f in load("ne_10m_rivers_lake_centerlines")["features"]:
        name = f["properties"].get("name")
        g = f["geometry"]
        lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        lines = [line for line in lines if line]
        if name and lines and all(
            BOX[0] < x < -5.3 and BOX[1] < y < BOX[3] for l in lines for x, y in l
        ):
            rivers.setdefault(name, []).extend(compact(lines, 0.003))
    neighbours = {}
    europe = {}
    for f in load("ne_10m_admin_0_countries")["features"]:
        name = f["properties"]["ADMIN"]
        if name in ("United Kingdom", "France", "Isle of Man"):
            rings = outer_rings(f["geometry"], 0.006, BOX)
            if rings:
                neighbours[name] = rings
    for f in load("ne_50m_admin_0_countries")["features"]:
        p = f["properties"]
        rings = outer_rings(f["geometry"], 0.04, EUROPE)
        if rings:
            europe[p["ADMIN"]] = rings
    return {
        "source": "Natural Earth 1:10m and 1:50m, public domain. Simplified for 1280x720 frames.",
        "regions": regions,
        "lakes": lakes,
        "rivers": rivers,
        "neighbours": neighbours,
        "europe": europe,
    }


if __name__ == "__main__":
    data = build(sys.argv[1])
    out = Path("assets/geo/ireland.json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
    print(out, out.stat().st_size, "bytes;", ", ".join(sorted(data["regions"])))
