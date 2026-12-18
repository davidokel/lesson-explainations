"""Optional, private self-assessment. Map a difficulty to a chapter and a new task."""

from html import escape


def panel(items, steps):
    if not items:
        return ""
    buttons = []
    for difficulty, index, prompt in items:
        if not 0 <= index < len(steps) or steps[index]["stop"] is not None:
            raise ValueError("Choose a demonstrated step for the replay")
        buttons.append(
            f'<details><summary>{escape(difficulty)}</summary><p>{escape(prompt)}</p><button type="button" data-revisit="{index}">Replay {escape(steps[index]["title"])}</button></details>'
        )
    return (
        '<section class="coaching"><h3>What would you like to practise?</h3>'
        + "".join(buttons)
        + "</section>"
    )


DEMOS = {
    "ridge": [
        (
            "Why a crack alone is not enough",
            6,
            "Imagine a new crack in cold rock. Which part of the eruption process is still missing?",
        ),
        (
            "How rising rock can melt",
            7,
            "Trace the marked rock upwards. Explain how the weight above it changes, then explain the melting without adding heat.",
        ),
        (
            "Where volcanoes form near a sinking plate",
            15,
            "Draw the ocean to the left. Mark where water is released and where magma forms. Reverse your drawing and try again.",
        ),
    ],
    "heart": [
        (
            "What leaves the blood cell?",
            1,
            "Point to the gold ring. After the muscle gets oxygen, which part keeps moving?",
        ),
        (
            "How the heart gives blood a push",
            4,
            "Use your hand as a pump. When must you open your hand to let more blood in?",
        ),
        (
            "How to trace a whole trip",
            11,
            "Start in a toe instead of an arm. Trace your way back to the toe and name both visits to the heart.",
        ),
    ],
}
