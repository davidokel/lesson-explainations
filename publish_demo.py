"""Stage an explicitly approved generic demo locally. Never deploy or scan out/."""

import argparse
import json
import shutil
from pathlib import Path

from gate import verify
from library import PUBLIC, build
from player import bundle
from release import fingerprint


def approved(movie, waiver=""):
    path = movie.parent / (movie.stem + "-review") / "build.json"
    report = json.loads(path.read_text())
    review = report.get("reviewed") or {}
    if review.get("sha256") != fingerprint(movie):
        raise ValueError("Record a review of this exact export first (release.py)")
    if review.get("by") != "independent":
        # The owner may waive a second independent review, for example after a
        # re-render that changes no teaching content. The waiver is recorded as
        # such; it never counts as an independent review.
        if len(waiver.split()) < 6:
            raise ValueError(
                "An independent review of this exact export is required,"
                " or the owner's recorded waiver (--owner-waiver, six words or more)"
            )
        review["owner_waiver"] = waiver
        path.write_text(json.dumps(report, indent=2) + "\n")
    slug = report["lesson"]
    if (
        slug not in PUBLIC
        or slug.startswith("personal_")
        or movie.name != slug + "-voiced.mp4"
    ):
        raise ValueError("Only explicitly listed narrated public demos can be staged")
    verify(movie, report, review["notes"])
    return slug


def stage(movie, waiver=""):
    slug = approved(movie, waiver)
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
    p.add_argument(
        "--owner-waiver",
        default="",
        help="Only when the owner has explicitly waived independent review: why, in their terms",
    )
    args = p.parse_args()
    stage(args.movie, args.owner_waiver)
