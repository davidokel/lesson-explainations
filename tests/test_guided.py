import json
import tempfile
import unittest
from pathlib import Path

from guided import chapter, embed, read, validate


class GuidedTests(unittest.TestCase):
    def test_chapter_and_catalog(self):
        catalog = json.loads(Path("docs/catalog.js").read_text()[14:-1])
        for step in chapter()["path"]:
            self.assertTrue(catalog[step["id"]]["guide"])
        for name, questions in read("checks").items():
            entry = catalog[name]
            validate(questions, entry["steps"][-1]["end"])
            self.assertEqual(entry["guide"]["checks"], questions)
            self.assertEqual(entry["guide"]["recall"], read("recall")[name])

    def test_malformed(self):
        q = read("checks")["lesson"][0]
        for patch in (
            {"at": 0},
            {"correct": -1},
            {"correct": True},
            {"choices": [["a", "one"], ["A", "two"]]},
            {"hint": ""},
        ):
            with self.assertRaises(ValueError):
                validate([{**q, **patch}], 50)
        with self.assertRaises(ValueError):
            validate([q, q], 50)

    def test_private_guide(self):
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "personal_weather-voiced.mp4"
            spec = {
                "checks": read("checks")["lesson"][:1],
                "recall": ["</script>", "Answer"],
            }
            video.with_suffix(".guide.json").write_text(json.dumps(spec))
            html = embed(video, [{"end": 60}], "<style></style>")
            self.assertIn("Start guided lesson", html)
            self.assertNotIn('["</script>', html)
            self.assertNotIn("window.glassWorkshop =", html)
