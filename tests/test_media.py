import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from media import Visual
from motion import WHITE, Scene, Stage


class MediaTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        for j, colour in enumerate(["red", "blue"]):
            Image.new("RGB", (64, 32), colour).save(self.folder / f"{j:03}.png")

    def test_sequence_timing(self):
        scene = Scene("Test", 10, Visual.sequence(self.folder, 2), WHITE)
        for t, colour in [
            (0.49, (255, 0, 0)),
            (0.5, (0, 0, 255)),
            (9, (0, 0, 255)),
            (0, (255, 0, 0)),
        ]:
            self.assertEqual(scene.frame(t).getpixel((640, 370)), colour)

    def test_transparent_still(self):
        p = self.folder / "sprite.png"
        Image.new("RGBA", (12, 12), (255, 0, 0, 0)).save(p)
        s = Stage(WHITE)
        Visual.still(p)(s, 0)
        self.assertEqual(s.image.getpixel((640, 375)), (255, 255, 255))

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs FFmpeg")
    def test_movie(self):
        source = self.folder / "test.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-framerate",
                "2",
                "-i",
                str(self.folder / "%03d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(source),
            ],
            check=True,
        )
        clip = Visual.clip(source, (540, 270, 740, 470))
        self.addCleanup(clip._cache.cleanup)
        self.assertEqual(len(clip.paths), 24)
        scene = Scene("Mixed media", 4, clip, WHITE)
        self.assertGreater(scene.frame(0).getpixel((640, 370))[0], 240)
        self.assertGreater(scene.frame(3).getpixel((640, 370))[2], 240)
        self.assertEqual(scene.frame(0).getpixel((640, 275)), (255, 255, 255))
