import json
import subprocess
import unittest
from pathlib import Path
from zipfile import ZipFile

from field import PUBLIC
from guided import validate


class FieldLessons(unittest.TestCase):
    def test_outputs(self):
        docs = Path("docs")
        manifest = json.loads(
            (docs / "field-data.js")
            .read_text()
            .removeprefix("const fieldData=")
            .removesuffix(";\n")
        )
        self.assertEqual(set(manifest), set(PUBLIC))
        for name, lesson in manifest.items():
            with self.subTest(name=name):
                steps = json.loads((docs / (name + ".clock.json")).read_text())
                self.assertEqual(steps, lesson["steps"])
                validate(lesson["checks"], steps[-1]["end"])
                for q in lesson["checks"]:
                    self.assertEqual(q["at"], steps[q["after"]]["end"])
                    self.assertIn(q["retry"][3], [0, 1])
                info = json.loads(
                    subprocess.check_output(
                        [
                            "ffprobe",
                            "-v",
                            "error",
                            "-show_streams",
                            "-of",
                            "json",
                            str(docs / (name + ".mp4")),
                        ]
                    )
                )
                video, audio, subtitle = info["streams"]
                self.assertEqual(
                    [s["codec_name"] for s in info["streams"]],
                    ["h264", "aac", "mov_text"],
                )
                self.assertEqual(int(video["nb_frames"]), round(steps[-1]["end"] * 24))
                self.assertLess(abs(float(audio["duration"]) - steps[-1]["end"]), 0.1)
                with ZipFile(docs / (name + ".zip")) as z:
                    html = z.read(name + ".html").decode()
                    self.assertIn((docs / "field.js").read_text(), html)
                    self.assertIn((docs / (name + ".js")).read_text(), html)
                    self.assertEqual(
                        z.read(name + ".m4a"), (docs / (name + ".m4a")).read_bytes()
                    )

    def test_continue(self):
        data = json.loads(Path("courses/field/path.json").read_text())
        for name, spec in data.items():
            if "next" in spec:
                self.assertEqual(data[spec["next"]]["previous"], name)
            self.assertNotEqual(spec["recall"][0], spec["later"][0])
