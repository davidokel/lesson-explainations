"""Record a review against the actual export, and index private lessons locally."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile


def fingerprint(movie):
    digest = sha256()
    for ext in (".mp4", ".html", ".zip"):
        with movie.with_suffix(ext).open("rb") as f:
            for data in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(data)
    return digest.hexdigest()


def record(movie, reviewer, notes):
    folder = movie.parent / (movie.stem + "-review")
    path = folder / "build.json"
    report = json.loads(path.read_text())
    with ZipFile(movie.with_suffix(".zip")) as z:
        if z.testzip() or not {movie.name, movie.with_suffix(".html").name} <= set(
            z.namelist()
        ):
            raise ValueError("Incomplete portable pack")
    if not notes.strip():
        raise ValueError("Record evidence and remaining limitations")
    report["reviewed"] = {"by": reviewer, "sha256": fingerprint(movie), "notes": notes}
    path.write_text(json.dumps(report, indent=2) + "\n")
    items = []
    for build in sorted(movie.parent.glob("*-review/build.json")):
        item = json.loads(build.read_text())
        reviewed = item.get("reviewed")
        if not reviewed:
            continue
        stem = build.parent.name.removesuffix("-review")
        source = movie.parent / (stem + ".mp4")
        if all(
            source.with_suffix(ext).exists() for ext in (".mp4", ".html", ".zip")
        ) and reviewed["sha256"] == fingerprint(source):
            items.append(
                dict(
                    movie=source.name,
                    player=stem + ".html",
                    age=item.get("age_profile"),
                    seconds=item.get("runtime_seconds"),
                )
            )
    (movie.parent / "library.json").write_text(json.dumps(items, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("movie", type=Path)
    p.add_argument("--reviewer", choices=["independent", "self"], required=True)
    p.add_argument("--notes", required=True)
    args = p.parse_args()
    record(args.movie, args.reviewer, args.notes)
