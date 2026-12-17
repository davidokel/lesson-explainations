"""Regressions for the quantities a pupil needs to be able to trust."""

import unittest

from lessons import cake, diffusion, fractions
from motion import LILAC, Stage


class VisualChecks(unittest.TestCase):
    def test_each_slice_keeps_its_strawberries(self):
        from unittest.mock import patch

        # Rotating a wedge across zero radians must not lose toppings.
        for pieces in (2, 4):
            with patch("lessons.cake.berry") as berry:
                cake.cake(Stage(LILAC), 640, 307, 207, pieces, 20, True)
                self.assertEqual(berry.call_count, 8)
                self.assertEqual(
                    sum(call.args[1] < 640 for call in berry.call_args_list), 4
                )

    def test_thinking_time_is_stable(self):
        for lesson in (fractions, diffusion):
            for scene in lesson.SCENES:
                if scene.pause:
                    before = scene.frame(scene.seconds - scene.pause + 0.5)
                    after = scene.frame(scene.seconds - 0.01)
                    # Counting prompts may have subtle motion inside the diagram.
                    self.assertEqual(
                        before.crop((0, 535, 1280, 637)),
                        after.crop((0, 535, 1280, 637)),
                        scene.title,
                    )

    def test_countdown_shrinks(self):
        from PIL import ImageColor

        from motion import INK

        def width(t):
            stage = Stage(LILAC)
            stage.pause(t, 4)
            return sum(
                stage.image.getpixel((x, 665)) == ImageColor.getrgb(INK)
                for x in range(380, 903)
            )

        self.assertEqual(width(-1), 0)
        self.assertGreater(width(0), width(2))
        self.assertGreater(width(2), width(3.9))
        self.assertEqual(width(4), 0)

    def test_letter_a_is_distinct_from_article(self):
        from voice import phonemes

        class Tokenizer:
            def phonemize(self, part, language):
                return part

        self.assertEqual(
            phonemes(Tokenizer(), "A cake in [[A]] or [[B]]"), "A cake in ˈeɪ or B"
        )

    def test_maths_and_irish_glyphs(self):
        stage = Stage(LILAC)
        stage.text(640, 300, "ÁÉÍÓÚ áéíóú")
        stage.text(640, 400, "π ≈ 3.14")
        with self.assertRaisesRegex(ValueError, "Missing glyph"):
            stage.text(640, 500, chr(0xFFFF))
