"""Use external renders as ordinary scene painters, with optional overlays."""

import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageOps

DEFAULT_BOX = (64, 150, 1216, 620)


class Visual:
    """A still or a time-indexed sequence, positioned without stretching."""

    def __init__(self, paths, fps, box):
        self.paths = tuple(paths)
        if not self.paths or fps <= 0:
            raise ValueError("Provide at least one image and a positive frame rate")
        x, y, right, bottom = box
        if not (0 <= x < right <= 1280 and 0 <= y < bottom <= 720):
            raise ValueError("Box must fit within the stage")
        self.fps, self.box = fps, box

    @classmethod
    def still(cls, path, box=DEFAULT_BOX):
        return cls([Path(path)], 1, box)

    @classmethod
    def sequence(cls, folder, fps=24, box=DEFAULT_BOX):
        """Read zero-padded PNGs in filename order, including transparent frames."""
        return cls(sorted(Path(folder).glob("*.png")), fps, box)

    @classmethod
    def clip(cls, path, box=DEFAULT_BOX):
        """Decode one short local shot. Temporary frames live as long as this painter."""
        source = Path(path).resolve(strict=True)
        x, y, right, bottom = box
        visual = cls([source], 24, box)
        visual._cache = tempfile.TemporaryDirectory(prefix="lesson-clip-")
        target = Path(visual._cache.name)
        try:
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-xerror",
                    "-nostdin",
                    "-protocol_whitelist",
                    "file",
                    "-i",
                    str(source),
                    "-map",
                    "0:v:0",
                    "-an",
                    "-vf",
                    f"fps=24,scale={right - x}:{bottom - y}:force_original_aspect_ratio=decrease",
                    str(target / "%07d.png"),
                ],
                check=True,
            )
            visual.paths = tuple(sorted(target.glob("*.png")))
            if not visual.paths:
                raise ValueError(f"No video frames in {source}")
        except Exception:
            visual._cache.cleanup()
            raise
        return visual

    def __call__(self, stage, t):
        x, y, right, bottom = self.box
        index = min(len(self.paths) - 1, max(0, int(t * self.fps)))
        frame = _load(self.paths[index], (right - x, bottom - y))
        stage.image.paste(
            frame,
            ((x + right - frame.width) // 2, (y + bottom - frame.height) // 2),
            frame,
        )


@lru_cache(maxsize=2)
def _load(path, size):
    with Image.open(path) as image:
        return ImageOps.contain(
            ImageOps.exif_transpose(image).convert("RGBA"),
            size,
            Image.Resampling.LANCZOS,
        )
