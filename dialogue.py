"""One speaking turn per shot. A student can prompt either the teacher or viewer."""

from motion import CREAM, Scene

TEACHER = "af_heart"
LEARNER = "am_fenrir"


def turn(
    title,
    paint,
    text,
    *,
    learner=False,
    think=0,
    hint="",
    cue="",
    background=CREAM,
    full_bleed=False,
    seconds=None,
    speed=None,
    visual_key="",
    prompt="",
):
    if speed is not None and not 0.5 <= speed <= 2:
        raise ValueError("Choose a speech speed between 0.5 and 2")
    if think and not hint.strip():
        raise ValueError("Give the viewer a hint for " + title)
    if seconds is None:
        seconds = max(4, len(text.split()) / 2.5 + 0.7) + think
    return Scene(
        title,
        seconds,
        paint,
        background,
        text,
        think,
        hint,
        LEARNER if learner else TEACHER,
        cue,
        full_bleed,
        speed,
        visual_key,
        prompt=prompt,
    )
