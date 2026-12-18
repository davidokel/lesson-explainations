"""Generate isolated cards, check handoffs and prepare a blind review."""

import argparse
import json
from pathlib import Path

from kit.jobs import split, version
from release import fingerprint

ROOT = Path("out")


def prepare(source):
    folder = ROOT / (source.stem + "-jobs")
    split(source, folder)
    return json.loads((folder / "assignments.json").read_text())


def handoffs(folder):
    items = json.loads((folder / "assignments.json").read_text())
    for row in items:
        path = Path(row["output"])
        if not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing handoff {path}")
        if row["before"] == version(path):
            raise ValueError(f"Unchanged handoff {path}. Check the new assignment.")
    return items


def critic(movie, goal, reference):
    folder = movie.parent / (movie.stem + "-review")
    report = json.loads((folder / "build.json").read_text())
    if report["export_sha256"] != fingerprint(movie):
        raise ValueError("Stale export")
    if not goal.strip() or not reference.strip() or len(goal + reference) > 600:
        raise ValueError("Use a short anonymous goal and course reference")
    path = folder / "critic.txt"
    path.write_text(f"""Review {movie}, its sibling HTML, VTT and ZIP and {folder} only, using QUALITY.md. Stage {report["age_profile"]}.
Goal: {goal}
Reference: {reference}
Inspect actual cuts, one wrong answer, timing, hints, transfer, phone layout and practice.
Return up to four timestamped issues with fixes, include all blockers and unverified checks.
Under 180 words. No edits, delegation, publishing or access to the family brief.""")
    return path


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="mode", required=True)
    for mode in ("split", "join", "review"):
        sub = subs.add_parser(mode)
        sub.add_argument("path", type=Path)
        if mode == "review":
            sub.add_argument("goal")
            sub.add_argument("reference")
    args = p.parse_args()
    if args.mode == "review":
        print(critic(args.path, args.goal, args.reference))
    else:
        for row in (prepare if args.mode == "split" else handoffs)(args.path):
            print(row["card"], "->", row["output"])
