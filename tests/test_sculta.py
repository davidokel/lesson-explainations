import os
import tempfile
from pathlib import Path
from unittest import TestCase, skipUnless
from unittest.mock import patch

from engines import sculta


class ScultaTests(TestCase):
    source = Path(sculta.__file__).with_name("sculta_plate.sculta")

    def test_missing_binary(self):
        with (
            patch.object(sculta.shutil, "which", return_value=None),
            self.assertRaisesRegex(FileNotFoundError, "SCULTA"),
        ):
            sculta.export(self.source, Path("plate.glb"))

    def test_reject_other_formats(self):
        with self.assertRaises(ValueError):
            sculta.export(self.source, Path("plate.blend"))

    @skipUnless(os.getenv("SCULTA"), "Set SCULTA for native smoke test")
    def test_plate(self):
        with tempfile.TemporaryDirectory() as work:
            output = Path(work) / "plate.glb"
            sculta.export(self.source, output)
            self.assertTrue(output.read_bytes().startswith(b"glTF"))
            self.assertTrue(
                output.with_suffix(".png").read_bytes().startswith(b"\x89PNG")
            )
