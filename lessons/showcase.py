"""Silent sampler of reusable components across age groups."""

from dataclasses import replace

from kit import registry
from story import compile_story

SCENES = []
FILMS = {}
SHOT_FILMS = {}
SHOT_INPUTS = {}
DRAWING_INPUTS = ["studio.py", "story.py"]
for name, age in [
    ("gears", "senior"),
    ("guide", "middle"),
    ("monastery", "middle"),
    ("membrane", "junior"),
    ("rotation", "leaving"),
    ("pendulum", "junior"),
]:
    shot = (
        dict(show=name, **registry[name].example)
        if name in registry
        else {"show": "film", "name": name}
    )
    m = compile_story({"age": age, "shots": [dict(**shot, say="Watch the movement.")]})
    SCENES.append(replace(m.SCENES[0], seconds=5 if name == "pendulum" else 4))
    FILMS.update(m.FILMS)
    SHOT_FILMS.update(m.SHOT_FILMS)
    SHOT_INPUTS.update(m.SHOT_INPUTS)
