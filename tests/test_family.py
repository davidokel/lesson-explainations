"""Small regressions for the family workflow."""

import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from dialogue import turn
from lessons import diffusion, fractions, sunlight
from motion import CREAM, Stage
from player import timeline, write_player
from speech_export import export
from visuals import Camera, graph, molecule, route, transform, wheel
from visuals import timeline as events


class Family(unittest.TestCase):
    def test_follow_up(self):
        for lesson in (fractions, diffusion, sunlight):
            page = lesson.PRACTICE.html()
            self.assertEqual(page.count("<li>"), 6)
            self.assertIn("Parent guide", page)
            self.assertIn("Next week", page)
        with self.assertRaises(ValueError):
            replace(sunlight.PRACTICE, tomorrow=())
        with self.assertRaises(ValueError):
            replace(sunlight.PRACTICE, url="javascript:alert(1)")
        self.assertIn("&lt;test&gt;", replace(sunlight.PRACTICE, goal="<test>").html())

    def test_cues_and_escaping(self):
        later = turn("Options", None, "[[A]] or [[B]]?")
        later = replace(
            later, phrases=((0.25, 1.75, "[[A]] or [[B]]?"), (2, 3, "</script>"))
        )
        steps = timeline([replace(later, seconds=4), later], 24)
        self.assertEqual(steps[1]["phrases"][0], [4.25, 5.75, "A or B?"])
        with TemporaryDirectory() as tmp:
            video = Path(tmp) / "test.mp4"
            write_player([later], video, 24, sunlight.PRACTICE)
            self.assertEqual(
                video.with_suffix(".html").read_text().count("</script>"), 1
            )
        stage = Stage(CREAM)
        stage.phrases = later.phrases
        self.assertEqual(stage.beat(1, 99), 2)
        self.assertEqual(stage.beat(2, 99), 99)

    def test_optional_voice_stays_off(self):
        with patch("speech_export.urlopen") as send:
            export(sunlight, None, "Irish", False)
            send.assert_not_called()

    def test_drawings(self):
        stage = Stage(CREAM)
        self.assertEqual(Camera(250, 300, 2).point(250, 300), (640, 360))
        self.assertEqual(route(stage, [(10, 10), (50, 10)], 0.5), (30, 10))
        self.assertEqual(
            graph(stage, [(0, 0), (2, 2)], 0.5, (0, 2, 0, 2)), (642.5, 342.5)
        )
        events(stage, [("1900", "Start"), ("1950", "End")], 2.5)
        transform(stage, ["A"], [(100, 100)], [(200, 200)], 1, 0, 2)
        molecule(stage, [(200, 200, "H", CREAM), (310, 200, "H", CREAM)], [(0, 1)])
        wheel(stage, 320, 320, 70, 0)
