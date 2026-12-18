"""Frame and cue checks for reusable illustrated shots."""

import unittest

from PIL import ImageColor

from kit import registry
from kit.heritage import guide, monastery
from motion import Stage
from studio import STYLES


def frame(draw, t, age="junior", **options):
    stage = Stage("white")
    stage.phrases = ((0, 1, "Look."), (3, 4, "Here."))
    draw(stage, t, age, **(registry[draw.__name__].example | options))
    return stage.image


class IllustrationTests(unittest.TestCase):
    def test_phone_frames_change_and_seek_reproducibly(self):
        for draw in (guide, monastery):
            for age in STYLES:
                with self.subTest(draw=draw.__name__, age=age):
                    poses = [
                        frame(draw, t, age).resize((390, 220)).tobytes()
                        for t in (0, 2.72, 4, 2.72)
                    ]
                    self.assertEqual(len(set(poses)), 3)
                    self.assertEqual(poses[1], poses[-1])

    def test_leader_targets_on_second_phrase(self):
        accent = ImageColor.getrgb(STYLES["junior"].accent)
        for focus, point in [
            ("roof", (779, 108)),
            ("door", (778, 403)),
            ("church", (968, 489)),
        ]:
            self.assertNotEqual(
                frame(monastery, 2, focus=focus).getpixel(point), accent
            )
            self.assertEqual(frame(monastery, 3, focus=focus).getpixel(point), accent)

    def test_hand_rises_but_word_stays_still(self):
        options = {"expression": "pleased", "text": "Go maith!"}
        start, end = (frame(guide, t, **options) for t in (2, 3))
        self.assertNotEqual(start.getpixel((678, 354)), end.getpixel((678, 354)))
        box = (726, 260, 1232, 445)
        self.assertEqual(start.crop(box), end.crop(box))

    def test_reject_invalid_directions_before_reveal(self):
        for draw, options in [
            (guide, {"expression": "other"}),
            (guide, {"text": "long " * 20}),
            (monastery, {"focus": "lake"}),
            (monastery, {"label": ""}),
        ]:
            with self.assertRaises(ValueError):
                frame(draw, 0, **options)
