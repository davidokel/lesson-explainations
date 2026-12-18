"""Author-facing checks for declarative lesson shots."""

import unittest

from story import check, compile_story

CHOICES = {
    "show": "compare",
    "heading": "Which came first?",
    "items": ["Ruling lines", "Copying text"],
    "say": "Which came first?",
}


def preview(*shots):
    module = compile_story({"age": "junior", "shots": list(shots)})
    check(module)
    return module.SCENES


class RecipeAuthoring(unittest.TestCase):
    def test_question_holds_both_choices_until_feedback(self):
        question = dict(CHOICES, hint="Look at the order.")
        feedback = dict(CHOICES, say="Rule lines before copying.", answer=0)
        ask, explain = preview(question, feedback)
        self.assertEqual(ask.pause, 4)
        self.assertFalse(explain.pause)
        self.assertNotEqual(ask.visual_key, explain.visual_key)
        with self.assertRaisesRegex(ValueError, "Shot 1"):
            preview(dict(question, answer=0), feedback)

    def test_question_requires_feedback(self):
        question = dict(CHOICES, hint="Look at the order.")
        with self.assertRaises(ValueError):
            preview(question)
        with self.assertRaises(ValueError):
            preview(question, question, CHOICES)

    def test_mistakes_identify_the_shot(self):
        for error in (
            {"show": "comapre"},
            {"say": "  "},
            {"voice": "narrator"},
            {"think": 4, "hint": ""},
            {"think": 2, "hint": "Look at the order."},
            {"answer": 2},
            {"say": None},
            {"items": "AB"},
            {"answer": True},
            {"items": ["One"]},
            {"items": ["One", "Too long " * 20]},
            {"heading": "Too long " * 20},
            {"answers": 1},
        ):
            with (
                self.subTest(error=error),
                self.assertRaisesRegex(ValueError, "Shot 2"),
            ):
                preview(CHOICES, dict(CHOICES, **error), CHOICES)

    def test_highlight_requires_exactly_one_match(self):
        for focus in ("", "ink", "line"):
            with (
                self.subTest(focus=focus),
                self.assertRaisesRegex(ValueError, "Shot 1"),
            ):
                preview(
                    {
                        "show": "evidence",
                        "heading": "Look for repetition",
                        "text": "One line after another line.",
                        "focus": focus,
                        "note": "Which word appears twice?",
                        "say": "Which word appears twice?",
                    }
                )

    def test_personal_media_must_stay_in_approved_folders(self):
        with self.assertRaisesRegex(ValueError, "Shot 1"):
            compile_story(
                {
                    "age": "junior",
                    "shots": [
                        {
                            "show": "detail",
                            "asset": "assets/../story.py",
                            "point": [0.2, 0.5],
                            "label": "A detail",
                            "say": "Look here.",
                        }
                    ],
                }
            )
