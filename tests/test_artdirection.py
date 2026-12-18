"""Phone-scale invariants shared across ages and lessons."""

from unittest import TestCase

from PIL import ImageColor

from graphics import cue
from kit import registry
from motion import Stage
from studio import STYLES


def luminance(colour):
    def linear(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    r, g, b = map(linear, ImageColor.getrgb(colour))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


class ArtDirection(TestCase):
    def test_contrast(self):
        for age, p in STYLES.items():
            for fg, bg in (
                (p.mark, p.paper),
                (p.mark, p.wash),
                (p.ink, p.paper),
                (p.ink, p.wash),
                ("#101c2b", p.accent),
            ):
                low, high = sorted((luminance(fg), luminance(bg)))
                with self.subTest(age=age, fg=fg, bg=bg):
                    self.assertGreaterEqual((high + 0.05) / (low + 0.05), 4.5)

    def test_cue_settles_and_leaves_timer_clear(self):
        for age, p in STYLES.items():

            def draw(t, age=age):
                s = Stage("black")
                cue(s, t, "One mark", "Every second", age=age, corner="sc")
                self.assertIsNone(s.image.crop((0, 632, 1280, 720)).getbbox())
                return s.image.resize((390, 219)).tobytes()

            end = draw(p.reveal)
            self.assertNotEqual(end, draw(p.reveal / 2))
            self.assertEqual(end, draw(3))

    def test_feedback_only_changes_on_beat(self):
        recipe = registry["compare"]
        for age in STYLES:

            def draw(t, answer, age=age):
                s = Stage("black")
                s.phrases = ((0, 1), (2, 3))
                recipe.draw(s, t, age, **recipe.example, answer=answer)
                return s.image.resize((390, 219)).tobytes()

            self.assertEqual(draw(1, 0), draw(1, 1))
            self.assertNotEqual(draw(2.1, 0), draw(2.1, 1))

    def test_reject_overflowing_plot_notes(self):
        r = registry["path"]
        with self.assertRaisesRegex(ValueError, "Shorten"):
            r.draw(Stage("black"), 1, "early", **dict(r.example, note="Too long " * 25))
