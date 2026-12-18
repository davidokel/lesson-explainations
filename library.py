"""Rebuild Pages from approved demos in docs. Never scan family outputs."""

import json, re
from pathlib import Path
from companion import captions, transcript
from player import bundle

PUBLIC = ("fractions", "diffusion", "sunlight", "volcanoes", "ridge", "heart")


def build(root):
    catalog = {}
    for name in PUBLIC:
        movie = root / (name + ".mp4")
        page = movie.with_suffix(".html").read_text()
        if f'src="{movie.name}"' not in page:
            raise ValueError(movie)
        steps = json.loads(re.search(r"const steps=(.*);", page)[1])
        practice = re.search('<article id="practice">.*?</article>', page, re.S)
        if not practice:
            raise ValueError("Missing practice for " + name)
        track = captions(steps)
        if len(track) > 10:
            movie.with_suffix(".vtt").write_text(track)
        bundle(movie)
        catalog[name] = dict(
            steps=steps,
            practice=practice[0],
            transcript=transcript(steps),
            captions=len(track) > 10,
            duration=round(steps[-1]["end"]),
        )
    (root / "catalog.js").write_text(
        "const catalog=" + json.dumps(catalog, ensure_ascii=False) + ";"
    )


if __name__ == "__main__":
    build(Path("docs"))
