"""Frame-accurate playback of cached Three.js plates."""

from pathlib import Path

from PIL import Image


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


def previews(module):
    """Render one representative pose per 3D asset for a cheap private storyboard."""
    import subprocess
    from dataclasses import replace

    images = {}
    for name, count in module.FILMS.items():
        subprocess.run(
            ["node", "engines/film.mjs", name, str(count), str(count // 2)], check=True
        )
        with Image.open(Path("out") / f"{name}-{count}" / "preview.jpg") as im:
            images[name] = im.resize((1280, 720))
    for i, scene in enumerate(module.SCENES):
        name = module.SHOT_FILMS.get(scene.visual_key)
        if name:
            module.SCENES[i] = replace(
                scene, paint=lambda s, t, key=name: s.image.paste(images[key])
            )
