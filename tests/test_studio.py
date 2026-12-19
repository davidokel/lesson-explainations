import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from audit import checks
from dialogue import LEARNER, TEACHER, turn
from effects import along
from lessons.sunlight import SCENES


class Studio(unittest.TestCase):
    def test_motion_path(self):
        points = [(0, 0), (0, 0), (3, 0), (3, 1)]
        self.assertEqual(along(points, 0.5), (2, 0))
        self.assertEqual(along(points, 1.1), (3, 1))
        self.assertEqual(along(points, -0.2), (0, 0))

    def test_roles_and_prompts(self):
        self.assertEqual({s.speaker for s in SCENES}, {LEARNER, TEACHER})
        self.assertEqual(checks(SCENES), [])
        for i, s in enumerate(SCENES):
            if s.pause:
                self.assertEqual(SCENES[i + 1].speaker, TEACHER)
                self.assertFalse(SCENES[i + 1].pause)
            for t in (0, 3.9, 8.2):
                self.assertEqual(s.frame(t).size, (1280, 720))

    def test_review_flags(self):
        with self.assertRaises(ValueError):
            turn("Question", None, "Why?", think=4)
        s = turn("Question", None, "Why?", think=12, hint="Look")
        self.assertEqual(len(checks([s])), 3)

    @unittest.skipUnless(
        importlib.util.find_spec("kokoro_onnx"), "optional voice dependencies"
    )
    def test_speech_cache(self):
        import numpy as np

        from voice import speak

        with tempfile.TemporaryDirectory() as tmp, patch("kokoro_onnx.Kokoro") as model:
            folder = Path(tmp)
            for f in ["model.onnx", "voices.bin"]:
                (folder / f).write_bytes(b"stub")
            synth = model.return_value.create
            model.return_value.tokenizer.phonemize.return_value = "test"
            synth.return_value = (np.ones(800), 24000)
            scenes = [turn("a", None, "Why?", learner=True), turn("b", None, "Why?")]
            for _ in range(2):
                speak(scenes, folder, folder / "voice.wav", 24)
            self.assertEqual(synth.call_count, 2)
            speak(
                [scenes[0], turn("b", None, "Water.")], folder, folder / "voice.wav", 24
            )
            self.assertEqual(synth.call_count, 3)
            (folder / "voices.bin").write_bytes(b"changed")
            speak(scenes, folder, folder / "voice.wav", 24)
            self.assertEqual(synth.call_count, 5)

    def test_pronunciation_and_pace(self):
        from voice import spoken_form

        self.assertEqual(
            spoken_form(
                "CO2 and 5 m, not cm", {"CO2": "carbon dioxide", "m": "metres"}
            ),
            "carbon dioxide and 5 metres, not cm",
        )
        self.assertEqual(turn("Slow", None, "Two", speed=0.8).speed, 0.8)
        with self.assertRaises(ValueError):
            turn("Invalid", None, "Two", speed=0)

    @unittest.skipUnless(
        importlib.util.find_spec("numpy") and shutil.which("ffmpeg"),
        "optional recorded speech",
    )
    def test_recorded_audio(self):
        import wave

        from voice import recorded

        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            with wave.open(str(folder / "001.wav"), "wb") as w:
                w.setparams((1, 2, 12000, 0, "NONE", ""))
                w.writeframes(b"\x00\x10" * 12000)
            scenes = recorded(
                [turn("First", None, "Ready?", think=4, hint="Think")],
                folder,
                folder / "mixed.wav",
                24,
            )
            self.assertAlmostEqual(scenes[0].seconds, 5.5)

    @unittest.skipUnless(shutil.which("ffmpeg"), "movie export")
    def test_decoded_review_packet(self):
        from PIL import Image

        from audit import packet
        from render import movie

        scenes = [turn("Water", lambda s, t: None, "A question", seconds=1)]
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "lesson.mp4"
            movie(scenes, video)
            out = packet(scenes, video, 24, voiced=False)
            with Image.open(out / "page-1.jpg") as page:
                self.assertEqual(page.size, (768, 166))
            self.assertIn("A question", (out / "script.txt").read_text())


class Promises(unittest.TestCase):
    def test_spoken_motion_needs_visible_motion(self):
        from audit import still_actions

        steps = [{"phrases": [[0, 2, "Now slide them back together."], [2, 4, "Two halves."]]}]
        self.assertEqual(len(still_actions(steps, [])), 1)
        self.assertEqual(still_actions(steps, [1.0]), [])

    def test_answer_on_screen_before_the_answer(self):
        from motion import Scene
        from preflight import leaks

        q = Scene("t", 9, lambda s, t: None, narration="Where will volcanoes form? At the trench, or further inland?", pause=5, hint="x")
        a = Scene("t", 5, lambda s, t: None, narration="Inland, not at the trench.")
        self.assertTrue(leaks(q, a, ["Inland, not at the trench"]))
        self.assertFalse(leaks(q, a, ["Where will volcanoes form?", "Trench"]))
        q = Scene("t", 9, lambda s, t: None, narration="Where does more oxygen come from?", pause=5, hint="x")
        a = Scene("t", 5, lambda s, t: None, narration="From the lungs.")
        self.assertEqual(leaks(q, a, ["Lungs"]), ["lungs"])

    def test_no_delivery_tags_in_players(self):
        import re
        from pathlib import Path

        for page in [*Path("docs").glob("*.html"), Path("docs/catalog.js")]:
            text = page.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\{(excited|surprised|curious|warm|calm|serious)\}", text), page)


class FilmLabels(unittest.TestCase):
    def test_marks_wait_for_the_camera_and_stay_on_screen(self):
        from film import MARKS, SETTLE

        for name, marks in MARKS.items():
            for key, (anchor, spot, first) in marks.items():
                with self.subTest(name=name, key=key):
                    self.assertGreaterEqual(first, SETTLE[name])
                    for x, y in (anchor, spot):
                        self.assertTrue(0 < x < 1280 and 0 < y < 720)

    def test_a_cue_lands_its_moment_on_the_phrase(self):
        from film import warp

        self.assertAlmostEqual(warp("tower", "pull", 2.5, 2.5), 5.4)
        self.assertAlmostEqual(warp("tower", "pull", 3.5, 2.5), 6.4)
        self.assertEqual(warp("tower", "pull", 0, 2.5), 0)

    def test_unknown_cues_are_refused(self):
        from story import compile_story

        shot = {"show": "film", "name": "tower", "cue": {"jump": 1}, "say": "Look."}
        with self.assertRaises(ValueError):
            compile_story({"age": "middle", "shots": [shot]})


class Replays(unittest.TestCase):
    def test_a_replay_named_by_title_survives_a_new_shot(self):
        import json

        from story import compile_story

        data = json.load(open("lessons/clues.json"))
        before = compile_story(data).COACHING[2][1]
        data["shots"].insert(1, {"show": "guide", "heading": "Hello", "text": "hi", "say": "Hello there."})
        after = compile_story(data).COACHING[2][1]
        self.assertEqual(after, before + 1)

    def test_an_unknown_replay_title_is_refused(self):
        import json

        from story import compile_story

        data = json.load(open("lessons/clues.json"))
        data["coaching"][0][1] = "No such shot"
        with self.assertRaises(ValueError):
            compile_story(data)
