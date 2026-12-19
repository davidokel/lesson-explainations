"""Short declarative lessons backed by trusted reusable renderers."""

import hashlib
import inspect
import itertools
import json
import re
from functools import partial
from pathlib import Path
from types import SimpleNamespace

from dialogue import MAX_QUESTIONS, turn
from direction import AGES
from film import CUES, MARKS, plate, warp
from kit import find, registry
from practice import Practice
from studio import STYLES

FILMS = {
    "kick": 96,
    "cell": 120,
    "lava": 240,
    "section": 144,
    "flight_demo": 97,
    "gears": 96,
    "pendulum": 120,
    "tower": 240,
}


def paint(fn, age, params, s, t):
    fn(s, t, age, **params)


def compile_story(data):
    age = data["age"]
    if age not in AGES:
        raise ValueError("Choose a stage from " + ", ".join(AGES))
    scenes = []
    uses = {}
    films = {}
    deps = {}
    if not isinstance(data["shots"], list):
        raise TypeError("Provide a list of shots")
    for i, raw in enumerate(data["shots"]):
        try:
            row = dict(raw)
            kind = row.pop("show")
            speech = row.pop("say")
            title = row.pop("title", row.get("heading", kind.title()))
            role = row.pop("voice", "teacher")
            if role not in ("teacher", "learner"):
                raise ValueError("Use teacher or learner")
            hint = row.pop("hint", "")
            pause = row.pop("think", 4 if hint else 0)
            prompt = row.pop("prompt", "")
            if not isinstance(prompt, str) or (prompt and not pause):
                raise ValueError("A pause prompt belongs on a thinking question")
            if pause and pause not in (3, 4, 5):
                raise ValueError("Think time must be 3, 4 or 5")
            if pause and row.get("answer") is not None:
                raise ValueError("Reveal answers only after the pause")
            if not isinstance(speech, str) or not speech.strip():
                raise ValueError("Write the spoken line")
            if kind in ("compare", "sequence"):
                items = row.get("items")
                if not isinstance(items, list) or not all(
                    isinstance(item, str) and item.strip() for item in items
                ):
                    raise ValueError("Use a list of nonempty text items")
                if (
                    kind == "compare"
                    and "answer" in row
                    and (type(row["answer"]) != int or row["answer"] not in (0, 1))
                ):
                    raise ValueError("Answer must be 0 or 1")
            key = hashlib.sha256(
                json.dumps([age, kind, row], sort_keys=True).encode()
            ).hexdigest()
            if kind == "model":
                slug = row.pop("name")
                if row or not re.fullmatch("[a-z][a-z0-9_]*", slug):
                    raise ValueError("Provide a simple model name")
                asset = Path("out/sculta") / (slug + ".glb")
                if not asset.is_file():
                    raise ValueError(f"Missing {asset}")
                name = "model_" + slug
                uses[key] = name
                films[name] = 96

                def draw(s, t, name=name):
                    plate(s, name, 96, t)
            elif kind == "film":
                name = row.pop("name")
                labels = row.pop("labels", {})
                cue = row.pop("cue", None)
                if row or name not in FILMS:
                    raise ValueError("Use a known film name")
                if not isinstance(labels, dict) or not set(labels) <= set(
                    MARKS.get(name, {})
                ):
                    raise ValueError(
                        f"Label only these points on {name}: "
                        + (", ".join(MARKS.get(name, {})) or "none")
                    )
                if cue is not None and not (
                    isinstance(cue, dict)
                    and len(cue) == 1
                    and set(cue) <= set(CUES.get(name, {}))
                    and all(type(v) is int and v > 0 for v in cue.values())
                ):
                    raise ValueError(
                        f"Cue one moment of {name} to a spoken phrase, e.g."
                        f' {{"{next(iter(CUES.get(name, {"moment": 0})))}": 1}}'
                    )
                uses[key] = name
                films[name] = FILMS[name]

                def draw(s, t, name=name, labels=labels, cue=cue):
                    if cue:
                        [(moment, phrase)] = cue.items()
                        t = warp(name, moment, t, s.beat(phrase, CUES[name][moment]))
                    plate(s, name, FILMS[name], t, labels, age)
            else:
                if kind not in registry:
                    raise ValueError("Unknown recipe " + kind)
                r = registry[kind]
                inspect.signature(r.draw).bind(None, 0, age, **row)
                deps[key] = list(r.inputs)
                if kind == "detail":
                    path = Path(row["asset"]).resolve(strict=True)
                    if not any(
                        path.is_relative_to(Path(root).resolve())
                        for root in ("assets", "out")
                    ):
                        raise ValueError(
                            "Keep personal media in out, public art in assets"
                        )
                    deps[key].append(path)
                draw = partial(paint, r.draw, age, row)
            scenes.append(
                turn(
                    title,
                    draw,
                    speech,
                    learner=role == "learner",
                    think=pause,
                    prompt=prompt,
                    hint=hint,
                    full_bleed=True,
                    background=STYLES[age].paper,
                    visual_key=key,
                )
            )
        except (ValueError, TypeError, KeyError, OSError) as e:
            raise ValueError(f"Shot {i + 1}: {e}") from e
    if not scenes or scenes[-1].pause:
        raise ValueError("End with a demonstration or explanation")
    asked = sum(bool(s.pause) for s in scenes)
    if asked > MAX_QUESTIONS:
        raise ValueError(
            f"{asked} questions. This is an explanation, not a quiz:"
            f" ask at most {MAX_QUESTIONS} and teach through the rest"
        )
    for a, b in itertools.pairwise(scenes):
        if a.pause and b.pause:
            raise ValueError("Give feedback after a question")
    def step(ref):
        """A replay names its scene by title, so adding a shot cannot shift it."""
        if not isinstance(ref, str):
            return ref
        found = [i for i, sc in enumerate(scenes) if sc.title == ref and not sc.pause]
        if len(found) != 1:
            raise ValueError(f"Replay {ref!r}: name one explaining shot by its heading or title")
        return found[0]

    practice = data.get("practice")
    if practice and isinstance(practice.get("challenge"), dict):
        practice = {**practice, "challenge": {**practice["challenge"], "replay": step(practice["challenge"].get("replay"))}}
    coaching = [[q, step(ref), *rest] for q, ref, *rest in data.get("coaching", [])]
    return SimpleNamespace(
        __file__=__file__,
        AGE=age,
        SCENES=scenes,
        FILMS=films,
        SHOT_FILMS=uses,
        SHOT_INPUTS=deps,
        DRAWING_INPUTS=["studio.py"],
        PRACTICE=Practice(**practice) if practice else None,
        COACHING=coaching,
        PRONUNCIATIONS=data.get("pronunciations", {}),
    )


def load(path):
    return compile_story(json.loads(Path(path).read_text()))


def check(module):
    for i, s in enumerate(module.SCENES):
        if s.visual_key in module.SHOT_FILMS:
            continue
        try:
            for time in sorted(
                {min(t, s.seconds - 0.05) for t in (0, 1.9, 3.6, s.seconds - 0.05)}
            ):
                s.frame(time)
        except Exception as e:
            raise ValueError(f"Shot {i + 1} ({s.title}): {e}") from e


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("terms", nargs="*")
    p.add_argument("--check", type=Path)
    p.add_argument(
        "--sheet", action="store_true", help="Make a 2D board for --check under out/"
    )
    p.add_argument(
        "--jobs",
        type=Path,
        help="Write small briefs for independent specialist requests",
    )
    args = p.parse_args()
    if args.jobs:
        from kit.jobs import split

        for path in split(args.jobs, Path("out") / (args.jobs.stem + "-jobs")):
            print(path)
        raise SystemExit
    if args.check:
        m = load(args.check)
        check(m)
        if args.sheet:
            from render import sheet

            if m.FILMS:
                from film import previews

                previews(m)
            Path("out").mkdir(exist_ok=True)
            sheet(m.SCENES, Path("out") / (args.check.stem + ".jpg"))
        print(
            len(m.SCENES),
            "shots checked. 3D and speech deferred. Practice:",
            bool(m.PRACTICE),
        )
    else:
        print('Create {"age":"junior","shots":[...]} with entries like these')
        for name, r in find(" ".join(args.terms)):
            print(
                r.draw.__doc__,
                json.dumps(
                    dict(show=name, say="Explain this change.", **r.example),
                    ensure_ascii=False,
                ),
            )
        print(
            "3D",
            json.dumps({"show": "film", "name": "kick"}),
            "available:",
            ", ".join(FILMS),
            "• gears: opposite rotation and 2:1 ratio • pendulum: swing and equilibrium"
            " • tower: lit cutaway of an Irish round tower; add"
            ' "labels": {"door": "...", "floor": "..."} for the settled pose',
        )
        print(
            'Orbit any self-contained out/sculta/NAME.glb with {"show":"model","name":"NAME","say":"..."}'
        )
