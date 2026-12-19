"""Rebuild Pages from approved demos in docs. Never scan family outputs."""

import json, re
from zipfile import ZipFile, BadZipFile
from pathlib import Path
from companion import captions, transcript
from player import bundle

PUBLIC = (
    "lesson",
    "fractions",
    "diffusion",
    "sunlight",
    "volcanoes",
    "ridge",
    "heart",
    "clues",
)


def unchanged(movie):
    """Avoid repackaging identical assets just because their timestamps changed."""
    try:
        with ZipFile(movie.with_suffix(".zip")) as archive:
            files = [
                movie.with_suffix(s)
                for s in (".html", ".mp4", ".vtt")
                if movie.with_suffix(s).is_file()
            ]
            return sorted(archive.namelist()) == sorted(p.name for p in files) and all(
                archive.read(p.name) == p.read_bytes() for p in files
            )
    except (BadZipFile, FileNotFoundError):
        return False


def build(root, refresh=None):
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
        support = re.search('<section class="coaching">.*?</section>', page, re.S)
        case = re.search('<section class="challenge".*?</section>', page, re.S)
        track = captions(steps)
        if refresh and name != refresh and movie.with_suffix(".vtt").exists():
            track = movie.with_suffix(".vtt").read_text()
        if len(track) > 10:
            movie.with_suffix(".vtt").write_text(track)
        if not unchanged(movie):
            bundle(movie)
        guide = re.search(
            r'<script id="guidance" type="application/json">(.*?)</script>', page
        )
        catalog[name] = dict(
            guide=json.loads(guide[1]) if guide else None,
            steps=steps,
            challenge=case[0] if case else "",
            support=support[0] if support else "",
            practice=practice[0],
            transcript=transcript(steps),
            captions=len(track) > 10,
            duration=round(steps[-1]["end"]),
        )
    from guided import chapter

    (root / "course.js").write_text("const courseMap=" + json.dumps(chapter()) + ";")
    (root / "catalog.js").write_text(
        "const catalog=" + json.dumps(catalog, ensure_ascii=False) + ";"
    )


if __name__ == "__main__":
    build(Path("docs"))
