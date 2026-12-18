import unittest

from motion import Stage
from kit.ireland import PLACES, PROVINCES, IRISH, Projection, expand, geo, ireland_map, mask


class IrelandMapTest(unittest.TestCase):
    def test_every_curated_place_lies_in_its_county(self):
        project = Projection("island")
        for name, (lat, lon, county) in PLACES.items():
            x, y = project(lon, lat)
            area = mask("island", (county,))
            # Allow coastal landmarks a few pixels (about 2 km) of simplified coast.
            hit = any(
                area.getpixel((round(x) + dx, round(y) + dy))
                for dx in range(-3, 4)
                for dy in range(-3, 4)
            )
            with self.subTest(name):
                self.assertTrue(hit, f"{name} is not in {county}")

    def test_counties_and_provinces_are_complete(self):
        regions = set(geo()["regions"])
        self.assertEqual(len(regions), 27)  # 26 counties and Northern Ireland
        members = [c for group in PROVINCES.values() for c in group]
        self.assertEqual(sorted(members), sorted(regions))
        self.assertTrue(set(regions) <= set(IRISH))

    def test_orientation_and_scale(self):
        p = Projection("island")
        dublin, galway = p(-6.26, 53.35), p(-9.057, 53.271)
        derry, cork = p(-7.309, 54.997), p(-8.476, 51.898)
        self.assertLess(galway[0], dublin[0])  # west is left
        self.assertLess(derry[1], cork[1])  # north is up
        # Dublin to Galway is about 186 km on the ground.
        dx = (dublin[0] - galway[0]) / p.km(1)
        dy = (dublin[1] - galway[1]) / p.km(1)
        self.assertAlmostEqual((dx * dx + dy * dy) ** 0.5, 186, delta=6)

    def test_unknown_names_fail_loudly(self):
        with self.assertRaises(ValueError):
            expand(["Atlantis"])
        s = Stage("#000")
        with self.assertRaises(ValueError):
            ireland_map(s, 3, "junior", places=["Nowhere"])

    def test_renders_every_age_and_view(self):
        for age in ("early", "middle", "senior", "junior", "ty", "leaving"):
            s = Stage("#000")
            ireland_map(s, 5, age, highlight=["Connacht"], places=["Galway"], lang="ga")
            s = Stage("#000")
            ireland_map(s, 5, age, view="europe", highlight=["Ireland"])


if __name__ == "__main__":
    unittest.main()
