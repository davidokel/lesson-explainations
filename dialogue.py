"""One speaking turn per shot. A student can prompt either the teacher or viewer."""

import re

from motion import CREAM, Scene

# Optional delivery tag at the start of a spoken phrase, e.g. "{excited} It melts!"
MOODS = ("excited", "surprised", "curious", "warm", "calm", "serious")
TAG = re.compile(r"\{(" + "|".join(MOODS) + r")\}\s*")


# A lesson explains one idea the child is stuck on. It is not the whole course.
# One question to commit to a guess and one to try the idea on a fresh case are
# enough; more turns an explanation into a quiz and breaks its flow.
MAX_QUESTIONS = 2


def plain(text):
    """The words a viewer reads: no delivery tags."""
    return TAG.sub("", text)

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
