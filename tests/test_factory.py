import unittest
import tempfile
from pathlib import Path
from types import SimpleNamespace
from clips import drawing_version
from direction import AGES, brief, theme
from dialogue import turn
from player import timeline
from studio import STYLES


class FactoryTests(unittest.TestCase):
    def test_shot_specific_changes(self):
        with tempfile.TemporaryDirectory() as base:
            source = Path(base) / "scene.py"
            source.write_text("SCENES=[]")
            art = Path(base) / "asset"
            art.write_bytes(b"first")
            mod = SimpleNamespace(
                __file__=source,
                DRAWING_INPUTS=[],
                SHOT_INPUTS={"one": [art]},
                SCENES=[SimpleNamespace(visual_key="one")],
            )
            first = drawing_version(mod, 24)
            art.write_bytes(b"next")
            second = drawing_version(mod, 24)
            self.assertNotEqual(first["one"], second["one"])
            self.assertEqual(first[""], second[""])

    def test_direction(self):
        self.assertEqual(set(AGES), set(STYLES))
        for age in AGES:
            self.assertIn(STYLES[age].paper, theme(age))
        self.assertIn(
            "animation specialist", brief("junior", "geography", "Trace", "spatial")
        )
        self.assertNotIn("specialist", brief("early", "maths", "Count"))

    def test_hints(self):
        step = timeline(
            [turn("Which?", None, "Pick one", hint="Compare || Count", think=4)], 24
        )[0]
        self.assertEqual((step["hint"], step["followup"]), ("Compare", "Count"))

    def test_replay_and_stage(self):
        from coaching import panel
        from player import write_player

        steps = [dict(stop=None, title="A & B"), dict(stop=3, title="Quiz")]
        with self.assertRaises(ValueError):
            panel([("Try this", 1, "Task")], steps)
        self.assertIn('data-revisit="0"', panel([("Trace", 0, "Try again")], steps))
        with tempfile.TemporaryDirectory() as root:
            movie = Path(root) / "example.mp4"
            write_player(
                [turn("Look", None, "Watch.")],
                movie,
                24,
                age="junior",
                coaching=[("Look", 0, "Trace the path")],
            )
            html = movie.with_suffix(".html").read_text()
            self.assertIn("Trace the path", html)
            self.assertIn(STYLES["junior"].paper, html)

    def test_archive_reuse(self):
        from library import unchanged
        from player import bundle

        with tempfile.TemporaryDirectory() as root:
            movie = Path(root) / "demo.mp4"
            movie.write_bytes(b"original")
            movie.with_suffix(".html").write_text("example")
            self.assertFalse(unchanged(movie))
            bundle(movie)
            self.assertTrue(unchanged(movie))
            movie.write_bytes(b"changed")
            self.assertFalse(unchanged(movie))
