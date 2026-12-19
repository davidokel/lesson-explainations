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


STAGES = {
    "early": "infants to second class (about age 5-8)",
    "middle": "third and fourth class (about age 8-10)",
    "senior": "fifth and sixth class (about age 10-12)",
    "junior": "Junior Cycle (about age 12-15)",
    "ty": "Transition Year (about age 15-16)",
    "leaving": "Leaving Certificate (about age 16-18)",
}


def critic(movie, goal, reference):
    folder = movie.parent / (movie.stem + "-review")
    report = json.loads((folder / "build.json").read_text())
    if report["export_sha256"] != fingerprint(movie):
        raise ValueError("Stale export")
    # A failed re-render leaves the previous video in place: never review it.
    name = movie.stem.removesuffix("-voiced")
    sources = [p for p in Path("lessons").glob(name + ".*") if p.suffix in (".py", ".json")]
    if any(p.stat().st_mtime > movie.stat().st_mtime for p in sources):
        raise ValueError(f"{movie} is older than its lesson: render it again first")
    if not goal.strip() or not reference.strip() or len(goal + reference) > 600:
        raise ValueError("Use a short anonymous goal and course reference")
    stage = STAGES.get(report["age_profile"])
    if stage is None:
        raise ValueError("Set AGE in the lesson (or age in its JSON) before review")
    path = folder / "critic.txt"
    path.write_text(f"""You are the final, independent critic of a short narrated lesson for {stage}.
A child will learn from it whether or not it is right, so be the most demanding reviewer it will ever meet.
Review {movie}, its sibling HTML, VTT and ZIP and {folder} only, using QUALITY.md.
Goal: {goal}
Reference: {reference}
Check each of QUALITY.md's "Blockers reviewers keep finding" explicitly.
Inspect actual cuts, one wrong answer, timing, hints, transfer, phone layout and practice.
Ask of every shot: is this the clearest way any explainer could show it to this child?
Return up to four timestamped issues, highest learner impact first, each with a concrete fix,
then every blocker and every check you could not do. Under 180 words.
No edits, delegation, publishing or access to the family brief.""")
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
    sub = subs.add_parser("learner", help="Before rendering: a stand-in child answers each question")
    sub.add_argument("lesson")
    sub.add_argument("start", help="What the learner can already do, anonymously")
    sub.add_argument("mistake", help="What the learner currently believes")
    sub = subs.add_parser("listen", help="Before rendering: narration alone")
    sub.add_argument("lesson")
    sub = subs.add_parser("muted", help="After rendering: frames alone")
    sub.add_argument("path", type=Path)
    sub.add_argument("--at", type=float, nargs="*", default=(), help="Seconds to sample instead")
    args = p.parse_args()
    if args.mode in ("learner", "listen", "muted"):
        import rehearse

        if args.mode == "learner":
            print("Send in order to one fresh agent, one message each:")
            print("\n".join(map(str, rehearse.learner(args.lesson, args.start, args.mistake))))
        elif args.mode == "listen":
            card, found = rehearse.listen(args.lesson)
            print(card, *found, sep="\n")
        else:
            print(*rehearse.muted(args.path, at=args.at), sep="\n")
    elif args.mode == "review":
        print(critic(args.path, args.goal, args.reference))
    else:
        for row in (prepare if args.mode == "split" else handoffs)(args.path):
            print(row["card"], "->", row["output"])
