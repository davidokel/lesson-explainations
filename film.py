"""Frame-accurate playback of cached Three.js plates."""

from pathlib import Path

from PIL import Image

# Sculta sources a film needs. Built on demand so a fresh clone renders them.
ASSETS = {"tower": ("engines/sculta_tower.sculta", "out/sculta/tower.glb")}

# Frame at which each film's camera comes to rest; labels wait for it.
SETTLE = {"tower": 132}

# Points a lesson may label by key: (anchor on the object, label spot, first
# frame). Each anchor sits on the object it names from that frame to the end,
# measured on the frames themselves: `python film.py tower` draws a proof sheet.
MARKS = {
    "tower": {
        "door": ((565, 492), (300, 500), 138),
        "floor": ((690, 288), (1000, 230), 138),
        # Once it has been drawn in (frame 176), the ladder leans inside the cutaway.
        "ladder": ((664, 400), (1010, 250), 180),
        # The bare wall below the sill: nothing left to climb.
        "wall": ((567, 590), (290, 610), 180),
    },
}

# Film times (s) of the moments a shot can land on a spoken phrase.
CUES = {"tower": {"pull": 5.4}}


def warp(name, cue, t, spoken):
    """Film time that reaches the cue's moment as its phrase starts."""
    at = CUES[name][cue]
    return t * at / spoken if t < spoken else at + t - spoken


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
    if labels:
        from studio import Layout

        layout = Layout(stage, age)
        for key, text in labels.items():
            anchor, spot, first = MARKS[name][key]
            if i >= first:
                layout.label(text, *spot, anchor=anchor)


def proof(name, count):
    """Draw every mark on the frame where it first appears and on the last."""
    from PIL import ImageDraw

    marks = MARKS[name]
    frames = sorted({f for _, _, f in marks.values()} | {count - 1})
    sheet = Image.new("RGB", (1280, 720 * len(frames)))
    for row, f in enumerate(frames):
        with Image.open(Path("out") / f"{name}-{count}" / f"{f:04d}.jpg") as im:
            im = im.convert("RGB").resize((1280, 720))
        d = ImageDraw.Draw(im)
        for key, ((ax, ay), (sx, sy), first) in marks.items():
            if f >= first:
                d.line([(sx, sy), (ax, ay)], fill="yellow", width=3)
                d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], outline="red", width=3)
                d.text((sx, sy - 14), key, fill="yellow")
        sheet.paste(im, (0, 720 * row))
    path = Path("out") / f"{name}-marks.jpg"
    sheet.save(path, quality=88)
    return path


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


if __name__ == "__main__":
    import subprocess
    import sys

    from story import FILMS

    film = sys.argv[1]
    ensure(film)
    subprocess.run(["node", "engines/film.mjs", film, str(FILMS[film])], check=True)
    print(proof(film, FILMS[film]))
