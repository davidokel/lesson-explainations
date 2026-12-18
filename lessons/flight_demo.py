"""Unvoiced graphics study. Generate with python render.py flight_demo --silent."""

from json import loads
from pathlib import Path

from film import plate
from graphics import cue, motion_plot
from motion import Scene

AGE = "junior"
FILMS = {"flight_demo": 97}
SHOT_FILMS = {"flight": "flight_demo"}
DRAWING_INPUTS = ["studio.py", "graphics.py", "engines/flight_demo.json"]
cfg = loads(Path("engines/flight_demo.json").read_text())
times = [i * cfg["duration"] / cfg["marks"] for i in range(cfg["marks"] + 1)]
vx, vy, _ = cfg["velocity"]
points = [(vx * t, vy * t - 4.905 * t * t) for t in times]


def watch(s, t):
    plate(s, "flight_demo", 97, t)
    if t >= 4:
        cue(
            s,
            t,
            "Slow motion",
            "Does the ball stop",
            "at the top?",
            age=AGE,
            at=4,
            corner="sc",
        )


def trace(s, t):
    motion_plot(
        s,
        points,
        min(1, t / 4),
        "One mark every 0.08 seconds",
        "Follow the ball from the side."
        if t < 2
        else "At the top it still moves sideways.",
        focus=5,
    )


SCENES = [
    Scene("Flight", 7, watch, full_bleed=True, visual_key="flight"),
    Scene("Side view", 7, trace, full_bleed=True, visual_key="diagram"),
]
