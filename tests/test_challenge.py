"""Test the pupil's path through the current shelf and future lessons."""

import json
import unittest
from dataclasses import asdict, replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import CASES
from challenge import Challenge
from lessons.fractions_practice import PRACTICE
from library import PUBLIC, unchanged
from motion import Scene
from player import write_player


def _own_challenge(name):
    path = Path("lessons") / (name + ".json")
    if not path.is_file():
        return None
    from story import load

    # Resolve replay titles exactly as the build does.
    practice = load(path).PRACTICE
    case = getattr(practice, "challenge", None)
    if isinstance(case, Challenge) or case is None:
        return case
    return Challenge(**case)


class LearningChecks(unittest.TestCase):
    def test_catalogue(self):
        data = json.loads(
            Path("docs/catalog.js")
            .read_text()
            .removeprefix("const catalog=")
            .removesuffix(";")
        )
        self.assertEqual(set(data), set(PUBLIC))
        for name, entry in data.items():
            with self.subTest(name=name):
                steps = entry["steps"]
                # A lesson rewritten since the shared cases may carry its own check.
                own = _own_challenge(name)
                self.assertEqual(entry["challenge"], (own or CASES[name]).html(steps))
                self.assertIn("Almost there", entry["practice"])
                self.assertIn("answerkey", entry["practice"])
                self.assertIn("data-revisit", entry["support"])
                self.assertTrue(unchanged(Path("docs") / (name + ".mp4")))
                for i, s in enumerate(steps):
                    if s["stop"] is None:
                        continue
                    self.assertTrue(s["prompt"] and s["hint"] and s["followup"])
                    self.assertNotEqual(s["hint"], s["followup"])
                    self.assertIsNone(steps[i + 1]["stop"])
                    self.assertLessEqual(s["phrases"][-1][1], s["stop"] + 0.05)

    def test_new_subject(self):
        case = Challenge(
            "Which is colder?",
            [["-4", "Yes. Four below zero."], ["-2", "Compare distances below zero."]],
            "Place both on a number line.",
            "What about -8 and -3?",
            "-8 < -3",
            0,
        )
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "personal_temps.mp4"
            write_player(
                [Scene("Line", 5, None)],
                path,
                24,
                replace(PRACTICE, challenge=asdict(case)),
            )
            page = path.with_suffix(".html").read_text()
            self.assertIn("Which is colder?", page)
            self.assertIn("-8 &lt; -3", page)
            self.assertIn('class="result" hidden', page)
            self.assertIn("function startChallenge", page)

    def test_wrong_answer_deserves_specific_feedback(self):
        for choice in [
            [],
            [["a", "try"], ["b", "try"]],
            [["x"], ["y"]],
            [["a", ""], ["b", "yes"]],
        ]:
            with self.assertRaises(ValueError):
                replace(CASES["lesson"], choices=choice, replay=0).html(
                    [{"stop": None}]
                )
        with self.assertRaises(ValueError):
            replace(CASES["lesson"], replay=0).html([{"stop": 3}])

    def test_pause_card(self):
        from companion import captions
        from player import timeline
        from story import compile_story

        question = {
            "show": "compare",
            "heading": "Which is colder?",
            "items": ["-2", "-4"],
            "say": "It's frosty. | Which is colder?",
            "prompt": "Which is colder?",
            "hint": "Picture a line. || Find zero.",
        }
        shot = {
            "show": "sequence",
            "heading": "Compare",
            "items": ["-4", "-2", "0"],
            "say": "Four below zero is colder.",
        }
        data = compile_story({"age": "senior", "shots": [question, shot]})
        self.assertEqual(timeline(data.SCENES, 24)[0]["prompt"], "Which is colder?")
        self.assertIn("It's frosty", captions([{"phrases": [(0, 1, "It's frosty.")]}]))
