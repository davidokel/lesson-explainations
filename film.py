"""Frame-accurate playback of cached Three.js plates."""

from pathlib import Path

from PIL import Image

# Sculta sources a film needs. Built on demand so a fresh clone renders them.
ASSETS = {"tower": ("engines/sculta_tower.sculta", "out/sculta/tower.glb")}

# Frame at which each film's camera comes to rest; labels wait for it.
SETTLE = {"tower": 132}

# Points on the settled final pose (1280x720) that a lesson may label by key.
# Measured on the last frame; labels appear only once the camera has stopped.
MARKS = {
    "tower": {"door": ((565, 492), (300, 500)), "floor": ((690, 288), (1000, 230))},
}


def ensure(name):
    """Build the Sculta model behind a film if this clone has not made it yet."""
    import subprocess
    import sys

    if name in ASSETS and not Path(ASSETS[name][1]).is_file():
        subprocess.run(
            [sys.executable, "engines/sculta.py", *ASSETS[name]],
            check=True,
            capture_output=True,
        )


def plate(stage, name, count, t, labels=None, age="middle"):
    folder = Path("out") / f"{name}-{count}"
    i = max(0, min(count - 1, round(t * 24)))
    with Image.open(folder / f"{i:04d}.jpg") as image:
        # Straight onto the supersampled canvas: one resize, no double blur.
        size = stage.hi.size
        stage.hi.paste(image.convert("RGB").resize(size, Image.Resampling.LANCZOS))
    if labels and t * 24 >= SETTLE.get(name, count - 1) + 6:
        from studio import Layout

        layout = Layout(stage, age)
        for key, text in labels.items():
            anchor, spot = MARKS[name][key]
            layout.label(text, *spot, anchor=anchor)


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
        ensure(name)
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
        ensure(name)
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
