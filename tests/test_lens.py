"""Analytic motion and phone-sized checks for the two feature traces."""

import itertools
import unittest
from math import dist, hypot

from kit import registry
from kit.lens import _particle, _turn
from motion import Stage


class FeatureTraces(unittest.TestCase):
    def test_closed_gate_and_open_path_both_directions(self):
        for inward in (True, False):
            for opened in (True, False):
                path = [_particle(i / 240, inward, opened) for i in range(241)]
                sign = 1 if inward else -1
                self.assertLess(sign * (path[0][1] - 360), 0)
                self.assertEqual(sign * (path[-1][1] - 360) > 0, opened)
                for x, y in path:
                    if abs(y - 360) <= 132:
                        self.assertEqual(x, 640)
                    if not opened:
                        self.assertLessEqual(sign * (y - 360), -50)
                self.assertLess(
                    max(dist(a, b) for a, b in itertools.pairwise(path)), 12
                )

    def test_triangle_is_rigid(self):
        for p in [(3, 2), (-2, 3)]:
            for a in range(-360, 361, 3):
                vertex = _turn(p, a)
                foot = _turn((p[0], 0), a)
                self.assertAlmostEqual(hypot(*vertex), hypot(*p))
                self.assertAlmostEqual(hypot(*foot), abs(p[0]))
                self.assertAlmostEqual(dist(vertex, foot), abs(p[1]))
        self.assertAlmostEqual(dist(_turn((3, 2), 90), (-2, 3)), 0)

    def test_phone_motion_and_repeatability(self):
        for name, other in [
            ("membrane", {"inward": False, "open_channel": False}),
            ("rotation", {"degrees": -135, "point": [-2, 3]}),
        ]:
            r = registry[name]
            for age, overrides in [("junior", {}), ("middle", other)]:
                frames = []
                for t in (0, 1.8, 3.5, 1.8):
                    stage = Stage("white")
                    r.draw(stage, t, age, **(r.example | overrides))
                    frames.append(stage.image.resize((390, 219)).tobytes())
                self.assertEqual(len(set(frames)), 3)
                self.assertEqual(frames[1], frames[3])

    def test_bad_settings(self):
        for name, params in [
            ("membrane", {"inward": "no"}),
            ("rotation", {"point": [3, 3]}),
            ("rotation", {"degrees": True}),
            ("membrane", {"duration": 0}),
        ]:
            with self.assertRaises(ValueError):
                registry[name].draw(Stage("white"), 0, "junior", "Inspect", **params)
