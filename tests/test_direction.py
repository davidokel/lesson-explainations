from unittest import TestCase
from companion import captions, transcript
from studio import Layout, STYLES
from motion import Stage
from lessons import ridge


class DirectionTests(TestCase):
    def test_layout(self):
        for key in STYLES:
            layout = Layout(Stage("black"), key)
            box = layout.label("Rock", 50, 534)
            other = layout.label("Water", 60, 534)
            self.assertGreaterEqual(box[0], 30)
            self.assertLess(other[3], box[1])
            with self.assertRaises(ValueError):
                layout.label("Oversized " * 10, 500, 100)

    def test_accessible_timing(self):
        data = [
            dict(
                speaker="Pupil",
                phrases=[
                    [
                        59.99,
                        64.25,
                        "Would a <crack> in the rock always lead to an eruption?",
                    ]
                ],
            )
        ]
        self.assertIn("00:00:59.990 --> 00:01:04.250", captions(data))
        self.assertIn("&lt;crack&gt;", transcript(data))

    def test_phone_frames(self):
        for scene in ridge.SCENES:
            if scene.visual_key in ridge.SHOT_FILMS:
                continue  # External shots require the separate Chromium build.
            self.assertEqual(scene.frame(scene.seconds * 0.8).size, (1280, 720))
