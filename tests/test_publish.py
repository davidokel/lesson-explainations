import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import publish_demo


class OwnerWaiver(unittest.TestCase):
    def _report(self, by):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp)
        movie = tmp / "clues-voiced.mp4"
        (tmp / "clues-voiced-review").mkdir()
        report = {"lesson": "clues", "reviewed": {"by": by, "sha256": "abc", "notes": "n"}}
        (tmp / "clues-voiced-review" / "build.json").write_text(json.dumps(report))
        return movie

    def test_a_self_review_needs_the_owners_recorded_waiver(self):
        movie = self._report("self")
        with mock.patch.object(publish_demo, "fingerprint", return_value="abc"), mock.patch.object(publish_demo, "verify"):
            with self.assertRaises(ValueError):
                publish_demo.approved(movie)
            self.assertEqual(publish_demo.approved(movie, "Owner waived review for a lip-sync re-render"), "clues")
        saved = json.loads((movie.parent / "clues-voiced-review" / "build.json").read_text())
        self.assertEqual(saved["reviewed"]["by"], "self")
        self.assertIn("lip-sync", saved["reviewed"]["owner_waiver"])

    def test_any_review_must_match_this_export(self):
        movie = self._report("independent")
        with mock.patch.object(publish_demo, "fingerprint", return_value="other"):
            with self.assertRaises(ValueError):
                publish_demo.approved(movie)
