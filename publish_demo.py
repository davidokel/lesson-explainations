"""Stage an explicitly approved generic demo locally. Never deploy or scan out/."""

import argparse
import json
import shutil
from pathlib import Path

from gate import verify
from library import PUBLIC, build
from player import bundle
from release import fingerprint


def approved(movie):
    report = json.loads(
        (movie.parent / (movie.stem + "-review") / "build.json").read_text()
    )
    review = report.get("reviewed") or {}
    if review.get("by") != "independent" or review.get("sha256") != fingerprint(movie):
        raise ValueError("An independent review of this exact export is required")
    slug = report["lesson"]
    if (
        slug not in PUBLIC
        or slug.startswith("personal_")
        or movie.name != slug + "-voiced.mp4"
    ):
        raise ValueError("Only explicitly listed narrated public demos can be staged")
    verify(movie, report, review["notes"])
    return slug


def stage(movie):
    slug = approved(movie)
    root = Path("docs")
    dest = root / (slug + ".mp4")
    for ext in [".mp4", ".vtt"]:
        shutil.copyfile(movie.with_suffix(ext), dest.with_suffix(ext))
    html = (
        movie.with_suffix(".html")
        .read_text()
        .replace('"' + movie.name + '"', '"' + dest.name + '"')
    )
    dest.with_suffix(".html").write_text(html)
    bundle(dest)
    build(root, refresh=slug)
    print("Staged locally", dest)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("movie", type=Path)
    stage(p.parse_args().movie)
