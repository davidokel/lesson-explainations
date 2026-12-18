"""Inspect both clues with a delayed narration cue."""

import unittest

from kit.artifact import artifact
from motion import Stage
from studio import STYLES


def preview(item, t, age="middle"):
    s = Stage("white")
    s.phrases = ((0, 2, "Look."), (3, 4, "What changed?"))
    artifact(
        s,
        t,
        age,
        "Look closely",
        item,
        "Kitchen scraps" if item == "bones" else "At sunrise",
    )
    return s.image.resize((390, 220))


class ArtifactTests(unittest.TestCase):
    def test_magnify_only_on_second_phrase_then_hold(self):
        for age in STYLES:
            for item in ("bones", "rule"):
                with self.subTest(age=age, item=item):
                    start, middle, end = (preview(item, t, age) for t in (0, 3.36, 4))
                    self.assertEqual(start, preview(item, 2.9, age))
                    self.assertNotEqual(start, middle)
                    self.assertNotEqual(middle, end)
                    self.assertEqual(end, preview(item, 7, age))
                    if item == "rule":
                        line = (78, 57, 310, 87)
                        self.assertEqual(start.crop(line), end.crop(line))

    def test_invalid_item(self):
        with self.assertRaises(ValueError):
            preview("stone", 0)
