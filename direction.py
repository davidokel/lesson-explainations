"""Choose a brief by teaching need and capture small specialist handovers."""

import argparse
from dialogue import plain
from studio import STYLES

# speech clause, screen words, pupil action, shot treatment
AGES = {
    "early": (
        7,
        3,
        "Point to what changed. Tell someone.",
        "Use one familiar object and short spoken invitations. Hold a stable view.",
    ),
    "middle": (
        10,
        5,
        "Point to what you saw and explain it out loud.",
        "Name the real parts before symbols. Move one part at a time.",
    ),
    "senior": (
        13,
        7,
        "Trace the journey and explain each stop.",
        "Use a natural voice, detailed illustrations, a fixed key and one close-up.",
    ),
    "junior": (
        16,
        9,
        "Make a prediction and explain the evidence.",
        "Direct conversational speech, editorial typography, restrained camera. Introduce the technical term after the process.",
    ),
    "ty": (
        19,
        11,
        "Which explanation fits the evidence?",
        "Documentary narration. Attribute evidence, compare rival accounts and reveal uncertainty.",
    ),
    "leaving": (
        22,
        13,
        "Justify each step and state your assumptions.",
        "Use precise terminology, marked axes, units and exam-level independent reasoning.",
    ),
}
SUBJECTS = {
    "geography": (
        "map to cross-section",
        "Preserve orientation, locate boundaries, mark scale limits.",
        "engines/maps.py, engines/section.js",
    ),
    "biology": (
        "whole organism to inner mechanism",
        "Keep one feature marked across scales. Distinguish schematic colour from reality.",
        "engines/cell.js, lessons/heart.py",
    ),
    "maths": (
        "object to notation",
        "Conserve the whole, quantity and units across changes.",
        "engines/cake.html, visuals.py",
    ),
    "physics": (
        "motion to graph",
        "Link the object to its trace on the same clock. Check units and forces.",
        "engines/bounce.js",
    ),
    "chemistry": (
        "observation to particles",
        "Show the same amount of matter. Name model limits.",
        "lessons/diffusion.py",
    ),
    "history": (
        "source to chronological comparison",
        "Date, locate and attribute sources. Separate evidence from inference.",
        "visuals.py",
    ),
    "language": (
        "sound to phrase",
        "Link the target sound to text and meaning. Verify the voice supports this language.",
        "engines/word.jsx",
    ),
    "other": (
        "concrete example to representation",
        "Preserve a recognisable reference across the change.",
        "TOOLS.md",
    ),
}


def brief(age, subject, goal, problem=None):
    clause, words, action, style = AGES[age]
    shot, test, files = SUBJECTS[subject]
    result = [
        goal,
        style,
        f"Aim for {clause} words per clause and {words} per label.",
        action,
        shot,
        test,
        files,
    ]
    if problem:
        role = {
            "spatial": "animation",
            "accuracy": "subject",
            "access": "accessibility",
        }[problem]
        result.append(
            f"If permitted, one {role} specialist. Send the goal, one faulty crop or claim and the check above. Return one corrected component or sourced correction. No delegation or full lesson rewrite."
        )
    else:
        result.append(
            "Creator handles production. Reserve a fresh critic for the export."
        )
    return "\n".join(result)


def theme(age):
    if not age:
        return ""
    p = STYLES[age]
    contrast = p.accent if age in ("junior", "ty") else p.ink
    return f"""<style>@media screen{{
 body{{background:{p.paper};color:{p.ink}}}
 small,a,summary,.days h3,#clue,#speech{{color:{contrast}}}
 aside,.days section,.adult{{background:color-mix(in srgb,{p.ink} 8%,{p.paper});border-radius:{p.radius}px}}
 button,select,video{{border-radius:{p.radius}px}}
 #answer{{background:{p.accent};color:#142338}}
 }}</style>"""


def notes(scenes, age):
    if not age:
        return []
    cap, words, _, _ = AGES[age]
    result = []
    for i, s in enumerate(scenes, 1):
        if len(s.title.split()) > words:
            result.append(f"{i} inspect long title")
        if any(len(part.split()) > 2 * cap for part in plain(s.narration).split("|")):
            result.append(f"{i} inspect speech density")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("age", choices=AGES)
    p.add_argument("subject", choices=SUBJECTS)
    p.add_argument("goal")
    p.add_argument("--problem", choices=["spatial", "accuracy", "access"])
    print(brief(**vars(p.parse_args())))
