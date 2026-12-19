import math
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from dialogue import MAX_QUESTIONS
from lessons import diffusion, fractions
from motion import Scene
from player import bundle, timeline, write_player


class PlayerTests(unittest.TestCase):
    def test_questions_have_help_and_followup(self):
        for scenes in (fractions.SCENES, diffusion.SCENES):
            steps = timeline(scenes, 24)
            questions = [i for i, step in enumerate(steps) if step["stop"] is not None]
            # An explanation asks a guess and a fresh case, not a quiz.
            self.assertTrue(1 <= len(questions) <= MAX_QUESTIONS)
            for i in questions:
                self.assertTrue(steps[i]["hint"])
                self.assertTrue(2.99 <= steps[i]["end"] - steps[i]["stop"] <= 5.01)
                self.assertIsNone(steps[i + 1]["stop"])

    def test_frame_alignment(self):
        steps = timeline([Scene("a", 3.03, None, pause=1), Scene("b", 2.9, None)], 24)
        self.assertEqual(steps[0]["end"], math.ceil(3.03 * 24) / 24)
        self.assertEqual(steps[1]["start"], steps[0]["end"])

    def test_local_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "example.mp4"
            write_player([Scene("</script>", 4, None)], video, 24)
            page = video.with_suffix(".html").read_text()
            self.assertEqual(page.count("</script>"), 1)
            self.assertIn('src="example.mp4"', page)

    def test_random_walk_in_view(self):
        for t in range(80):
            for j in range(20):
                x, y = diffusion.random_path(t, j)
                self.assertTrue(160 <= x <= 1120 and 240 <= y <= 477)

    def test_bundle_includes_only_the_player_and_its_movie(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            video = folder / "demo.mp4"
            video.write_bytes(b"video")
            (folder / "notes.txt").write_text("private")
            write_player([Scene("Greetings", 4, None)], video, 24)
            bundle(video)
            with ZipFile(video.with_suffix(".zip")) as archive:
                self.assertEqual(set(archive.namelist()), {"demo.html", "demo.mp4"})
                self.assertEqual(archive.read("demo.mp4"), video.read_bytes())
