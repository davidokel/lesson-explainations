import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dialogue import LEARNER, TEACHER, plain
from voice import MOOD_STYLE, PARTNERS, delivery, gap


class MoodTags(unittest.TestCase):
    def test_tags_never_reach_captions(self):
        self.assertEqual(plain("{excited} It erupted overnight!"), "It erupted overnight!")
        self.assertEqual(plain("No tag here."), "No tag here.")

    def test_tag_sets_mood_and_defaults_follow_punctuation(self):
        self.assertEqual(delivery("{calm} Breathe.", TEACHER)[0], "calm")
        self.assertEqual(delivery("Look at that!", TEACHER)[0], "excited")
        self.assertEqual(delivery("Why is it hot?", LEARNER)[0], "curious")
        self.assertIsNone(delivery("It cools.", TEACHER)[0])

    def test_unknown_mood_fails_loudly(self):
        with self.assertRaises(ValueError):
            delivery("{furious} No.", TEACHER)

    def test_every_mood_has_a_partner_voice_when_blended(self):
        for pace, weight, kind in MOOD_STYLE.values():
            self.assertTrue(0.8 <= pace <= 1.2)
            if weight:
                for voices in PARTNERS.values():
                    self.assertIn(kind, voices)

    def test_pauses_follow_punctuation(self):
        self.assertGreater(gap("Really?"), gap("Then,"))
        self.assertGreater(gap("It stops."), gap("and then"))


class QuestionCap(unittest.TestCase):
    def test_story_refuses_a_quiz(self):
        import json

        from story import compile_story

        data = json.loads(Path("lessons/clues.json").read_text())
        ask = {"show": "compare", "heading": "Which?", "items": ["A", "B"],
               "say": "Which one?", "think": 4, "hint": "Look again."}
        answer = {"show": "compare", "heading": "Which?", "items": ["A", "B"],
                  "answer": 0, "say": "This one."}
        data["shots"][2:2] = [ask, answer]
        with self.assertRaisesRegex(ValueError, "not a quiz"):
            compile_story(data)

    def test_demo_lessons_ask_at_most_two(self):
        import importlib

        from dialogue import MAX_QUESTIONS

        for name in ("sunlight", "heart", "ridge", "fractions", "diffusion"):
            scenes = importlib.import_module("lessons." + name).SCENES
            self.assertLessEqual(sum(bool(s.pause) for s in scenes), MAX_QUESTIONS, name)


if __name__ == "__main__":
    unittest.main()
