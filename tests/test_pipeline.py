import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from factory import handoffs, prepare
from gate import verify
from meter import measure
from motion import Scene, font
from player import bundle
from preflight import inspect_frame
from release import fingerprint


class Pipeline(unittest.TestCase):
    def test_probe(self):
        def draw(s, t):
            s.d.text((240, 640), "Alpha", font=font(32))
            s.d.text((246, 640), "Beta", font=font(32))
            s.d.text((-27, 0), "Edge", font=font(32))

        s = Scene("Question", 7, draw, pause=4)
        self.assertEqual(
            inspect_frame(s, 5),
            {"timer covers text", "check overlapping text", "clipped text"},
        )
        self.assertNotIn("timer covers text", inspect_frame(s, 2))

    def test_usage(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "turns"
            line = json.dumps(
                {
                    "type": "turn.completed",
                    "usage": {
                        "input_tokens": 1000,
                        "cached_input_tokens": 600,
                        "output_tokens": 200,
                    },
                }
            )
            p.write_text(line + "\n" + line)
            result = measure([p], ["2", "1", "10"])
            self.assertEqual(result["estimated_cost"], 0.0068)
            self.assertEqual(result["codex_tokens"], 2400)
            self.assertIsNone(result["cost"])
            with self.assertRaises(ValueError):
                measure([p, p])
            p.write_text("{}")
            with self.assertRaises(ValueError):
                measure([p])

    def test_block_swap(self):
        with TemporaryDirectory() as tmp:
            movie = Path(tmp) / "test.mp4"
            movie.write_bytes(b"first")
            movie.with_suffix(".html").write_text("demo")
            bundle(movie)
            report = {"export_sha256": fingerprint(movie)}
            movie.write_bytes(b"second")
            with self.assertRaisesRegex(ValueError, "changed"):
                verify(movie, report, "0:01 Checked a new clip on mobile")

    def test_education(self):
        from unittest.mock import patch

        import factory

        with TemporaryDirectory() as tmp, patch.object(factory, "ROOT", Path(tmp)):
            src = Path(tmp) / "demo.json"
            src.write_text(
                json.dumps(
                    {
                        "age": "middle",
                        "jobs": [
                            {
                                "kind": "education",
                                "name": "proof",
                                "goal": "Evidence",
                                "check": "Try a wrong answer.",
                            }
                        ],
                    }
                )
            )
            items = prepare(src)
            folder = Path(tmp) / "demo-jobs"
            with self.assertRaises(ValueError):
                handoffs(folder)
            Path(items[0]["output"]).write_text("A date on the artefact matters.")
            self.assertEqual(handoffs(folder), items)
            prepare(src)
            with self.assertRaisesRegex(ValueError, "Unchanged"):
                handoffs(folder)

    def test_caption_orphan(self):
        from companion import groups

        words = (
            "Tomorrow, try this new mystery. Imagine a rule saying, read after dinner."
        )
        parts = list(groups(words))
        self.assertEqual(len(parts), 2)
        self.assertEqual(
            parts[1].replace("\n", " "), "Imagine a rule saying, read after dinner."
        )

    def test_new_rules(self):
        from kit.artifact import artifact
        from motion import Stage

        def draw(words):
            s = Stage("white")
            artifact(s, 3, "middle", "A clue", "rule", "Evidence", words)
            return s.image.tobytes()

        self.assertNotEqual(
            draw(["A rule", "Meet at noon"]), draw(["A rule", "Come at dusk"])
        )
        with self.assertRaises(ValueError):
            draw(["Too few"])
