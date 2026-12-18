"""Frame-accurate playback of cached Three.js plates."""

from PIL import Image
from pathlib import Path


def plate(stage, name, count, t):
    folder = Path("out") / f"{name}-{count}"
    i = max(0, min(count - 1, round(t * 24)))
    with Image.open(folder / f"{i:04d}.jpg") as image:
        stage.image.paste(image.resize((1280, 720), Image.Resampling.BICUBIC))


def prepare(module, stats):
    """Build each 3D shot once and bind its cache identity to its consumers."""
    import subprocess

    films = getattr(module, "FILMS", {})
    uses = getattr(module, "SHOT_FILMS", {})
    keys = {scene.visual_key for scene in module.SCENES}
    if not set(uses) <= keys or set(films) != set(uses.values()):
        raise ValueError("Check FILMS and SHOT_FILMS against the visual keys")
    counts = {}
    for name, count in films.items():
        output = subprocess.check_output(
            ["node", "engines/film.mjs", name, str(count)], text=True
        )
        counts[name] = int(output.splitlines()[-1].split()[1])
    stats["frames_3d_rendered"] = counts
