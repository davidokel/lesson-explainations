"""Every registered recipe supplies its own deterministic, content-free smoke fixture."""

import json
import tempfile
import unittest
from pathlib import Path

from kit import registry
from kit.jobs import split
from story import check, compile_story


class Components(unittest.TestCase):
    def test_private_handoffs(self):
        with tempfile.TemporaryDirectory() as root:
            source = Path(root) / "brief.json"
            job = {
                "name": "layers",
                "kind": "2d",
                "goal": "Compare two edges",
                "check": "Ends stay visible",
            }
            data = {"age": "junior", "shots": [{"say": "PRIVATE"}], "jobs": [job]}
            source.write_text(json.dumps(data))
            (card,) = split(source, root)
            self.assertNotIn("PRIVATE", card.read_text())
            self.assertIn("kit/layers.py", card.read_text())
            data["jobs"].append(job)
            source.write_text(json.dumps(data))
            with self.assertRaises(ValueError):
                split(source, root)

    def test_gallery(self):
        for name, recipe in registry.items():
            for age in ("middle", "junior"):
                with self.subTest(name=name, age=age):
                    mod = compile_story(
                        {
                            "age": age,
                            "shots": [
                                dict(
                                    show=name,
                                    say="One. | Two. | Three.",
                                    **recipe.example,
                                )
                            ],
                        }
                    )
                    check(mod)
                    scene = mod.SCENES[0]
                    self.assertEqual(
                        scene.frame(3.9).tobytes(), scene.frame(3.9).tobytes()
                    )

    def test_reuse(self):
        artwork = {
            "show": "coast",
            "heading": "Observe",
            "waves": 0.15,
            "caption": "Light",
        }
        shots = [
            dict(**artwork, say=line) for line in ("A story.", "A science lesson.")
        ]
        shared = compile_story({"age": "junior", "shots": shots})
        self.assertEqual(shared.SCENES[0].visual_key, shared.SCENES[1].visual_key)
        shots[1]["waves"] = 0.9
        changed = compile_story({"age": "junior", "shots": shots})
        self.assertNotEqual(changed.SCENES[0].visual_key, changed.SCENES[1].visual_key)
