"""Project public-domain Natural Earth 1:50m land polygons onto regional maps.
Run with ne_50m_land.geojson from naturalearthdata.com.
"""

from PIL import Image, ImageDraw, ImageFilter
import sys, json


def project(lon, lat, west, north, sx, sy):
    return (lon - west) * sx, (north - lat) * sy


def region(dataset, bounds):
    mask = Image.new("L", (1280, 720))
    d = ImageDraw.Draw(mask)
    for f in dataset["features"]:
        g = f["geometry"]
        for rings in (
            g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        ):
            for i, points in enumerate(rings):
                d.polygon([project(x, y, *bounds) for x, y in points], 0 if i else 255)
    water = Image.new("RGB", mask.size, "#092337")
    for r, c in [(50, "#104158"), (17, "#15627a"), (5, "#458e97")]:
        water.paste(c, (0, 0, 1280, 720), mask.filter(ImageFilter.GaussianBlur(r)))
    water.paste("#79ac9e", (0, 0, 1280, 720), mask)
    return water


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    for name, box in [("atlantic", (-44, 71, 26, 29)), ("andes", (-121, 15, 11, 10))]:
        region(data, box).save("assets/" + name + ".png")
