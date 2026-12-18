import tempfile
import unittest
from pathlib import Path

import rehearse


class RehearseTest(unittest.TestCase):
    def test_learner_cards_stop_at_each_question_without_answers(self):
        with tempfile.TemporaryDirectory() as folder:
            cards = rehearse.learner("clues", "Knows what a church is", "Thinks ruins record exact times", folder)
            module, raw = rehearse.load("clues")
            questions = sum(bool(s.pause) for s in module.SCENES)
            self.assertEqual(len(cards), questions + 1)  # plus the next-day card
            first = cards[0].read_text()
            self.assertIn("Thinks ruins record exact times", first)
            self.assertTrue(first.rstrip().endswith("then report."))
            # The explanation after the first question belongs to the next card only.
            after = rehearse.script(module, raw)
            index = next(i for i, r in enumerate(after) if r["question"])
            self.assertNotIn(after[index + 1]["words"], first)
            self.assertIn(after[index + 1]["words"], cards[1].read_text())
            self.assertNotIn("Stage:", cards[1].read_text())

    def test_python_lessons_rehearse_too(self):
        with tempfile.TemporaryDirectory() as folder:
            cards = rehearse.learner("fractions", "Can share a cake fairly", "More pieces means more cake", folder)
            self.assertGreater(len(cards), 1)

    def test_listen_flags_pointing_and_unspoken_screen_words(self):
        rows = [
            {"shot": 1, "words": "Look at this. It rises.", "screen": ["Title", "Convection loop"]},
            {"shot": 2, "words": "Warm water rises in a convection loop.", "screen": ["Title"]},
        ]
        found = rehearse.flags(rows)
        self.assertTrue(any("points at the screen" in f for f in found))
        self.assertFalse(any("on screen only" in f for f in found))
        rows[1]["words"] = "Warm water rises."
        self.assertTrue(any("Convection" in f for f in rehearse.flags(rows)))

    def test_listen_card_has_no_screen_text(self):
        with tempfile.TemporaryDirectory() as folder:
            card, _ = rehearse.listen("clues", folder)
            self.assertNotIn("[On screen", card.read_text())

    def test_muted_sheet_from_real_export(self):
        video = Path("docs/clues.mp4")
        if not video.is_file():
            self.skipTest("No sample export")
        with tempfile.TemporaryDirectory() as folder:
            card, image = rehearse.muted(video, folder)
            self.assertTrue(image.is_file())
            self.assertNotIn("monk", card.read_text().lower())


if __name__ == "__main__":
    unittest.main()
