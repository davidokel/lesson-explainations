from itertools import combinations
from math import dist
from unittest import TestCase

from lessons import diffusion, fractions
from motion import GOLD, MINT, Stage, tween


class Lessons(TestCase):
    def test_easing_clamps(self):
        self.assertEqual(
            [tween(t, 1, 3, 8, 4) for t in (0, 1, 2, 3, 4)], [8, 8, 6, 4, 4]
        )

    def test_examples(self):
        for lesson in [fractions, diffusion]:
            for scene in lesson.SCENES:
                self.assertTrue(0 <= scene.pause < scene.seconds)
                for t in (0, scene.seconds / 2, scene.seconds - 0.01):
                    frame = scene.frame(t)
                    self.assertEqual(frame.size, (1280, 720))

    def test_diffusion(self):
        # Three cross right and one crosses left, leaving an uneven 6 and 4.
        start = [diffusion.place(j, 0) for j in range(10)]
        end = [diffusion.place(j, 1) for j in range(10)]
        self.assertEqual(sum(x < 640 < X for (x, _), (X, _) in zip(start, end)), 3)
        self.assertEqual(sum(x > 640 > X for (x, _), (X, _) in zip(start, end)), 1)
        self.assertEqual(sum(x < 640 for x, _ in end), 6)
        for step in range(101):
            for pts in (
                [diffusion.place(j, step / 100) for j in range(10)],
                [diffusion.place(j, 1, step / 100) for j in range(10)],
            ):
                self.assertGreater(min(dist(a, b) for a, b in combinations(pts, 2)), 64)

    def test_whole_and_gold_edge(self):
        for parts, shaded in [(2, 1), (3, 2)]:
            for cut in (0, 0.5, 1):
                s = Stage(MINT)
                fractions.bar(s, 200, parts, shaded, cut)
                gold = tuple(bytes.fromhex(GOLD[1:]))
                edge = 208 + 864 * shaded // parts
                self.assertEqual(s.image.getpixel((edge - 10, 230)), gold)
                self.assertNotEqual(s.image.getpixel((edge + 10, 230)), gold)

    def test_guard(self):
        with self.assertRaises(ValueError):
            Stage(MINT).text(640, 100, "Too long " * 30)
