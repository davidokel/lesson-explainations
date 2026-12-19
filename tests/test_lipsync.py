import unittest

import numpy as np

from lipsync import CODES, fallback, track
from motion import Scene, Stage


class LipSync(unittest.TestCase):
    def setUp(self):
        rate = 24000
        t = np.arange(rate * 2) / rate
        # Half a second of quiet, a second of "speech" that swells and fades,
        # then quiet again.
        voice = np.zeros_like(t)
        on = (t >= 0.5) & (t < 1.5)
        voice[on] = np.sin(2 * np.pi * 180 * t[on]) * np.sin(np.pi * (t[on] - 0.5)) * 0.4
        self.codes = track(voice, rate, 24)

    def test_one_shape_per_frame(self):
        self.assertEqual(len(self.codes), 48)
        self.assertTrue(set(self.codes) <= set(CODES))

    def test_closed_in_silence_and_moving_in_speech(self):
        self.assertEqual(set(self.codes[:10]), {"X"})
        self.assertEqual(set(self.codes[-10:]), {"X"})
        self.assertGreater(len(set(self.codes[14:34]) - {"X"}), 1)

    def test_shapes_are_held_on_twos(self):
        runs = [len(r) for r in "".join(c if c == p else " " + c for c, p in zip(self.codes, " " + self.codes)).split()]
        self.assertGreaterEqual(min(runs[1:-1] or [2]), 2)

    def test_the_stage_reads_the_scene_track(self):
        seen = []
        scene = Scene("T", 1, lambda s, t: seen.append(s.mouth(t)), mouths=(24, "XXAAOO" + "X" * 18))
        scene.frame(3 / 24)
        self.assertEqual(seen, ["A"])

    def test_silent_previews_still_talk_during_phrases(self):
        self.assertNotEqual(fallback(((0.2, 1.0, "hi"),), 0.5), "X")
        self.assertEqual(fallback(((0.2, 1.0, "hi"),), 1.5), "X")
        self.assertEqual(Stage("#ffffff").mouth(0.5), "X")
