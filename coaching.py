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
            8,
            "Trace the marked rock upwards. Explain how the weight above it changes, then explain the melting without adding heat.",
        ),
        (
            "Where volcanoes form near a sinking plate",
            16,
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

DEMOS.update(
    {
        "fractions": [
            (
                "What makes a fair half?",
                2,
                "Draw a rectangle and split it into two unequal parts. Move the cut until each person gets the same amount.",
            ),
            (
                "Why can two names mean the same share?",
                6,
                "Fold a page in half, then in half again. Point to one half after unfolding it. How many quarters are there in that half?",
            ),
        ],
        "diffusion": [
            (
                "What makes a particle turn?",
                4,
                "Trace one particle. Would it have to know which side has less dye to change direction?",
            ),
            (
                "How do I find net movement?",
                11,
                "Draw five arrows to the left and three to the right. Cross out pairs going opposite ways. What remains?",
            ),
            (
                "Does an even colour mean no movement?",
                17,
                "Move one counter each way between two equal groups. What changed and what stayed the same?",
            ),
        ],
        "sunlight": [
            (
                "Where does the carbon come from?",
                4,
                "Imagine labelling a carbon atom in the air. How could it end up in a tomato?",
            ),
            (
                "What job does light do?",
                7,
                "Point to the two materials and the energy source. Explain why the lamp alone cannot make sugar.",
            ),
        ],
        "volcanoes": [
            (
                "How can rock melt as it rises?",
                4,
                "Trace the rock upwards. What happens to the weight pressing on it?",
            ),
            (
                "Why inland from the trench?",
                11,
                "Follow the slab down to where it releases water. Point to the mantle above it.",
            ),
        ],
        "lesson": [
            (
                "Where did the drops come from?",
                4,
                "Imagine a dry, empty metal bowl chilled in the fridge. What could supply drops on the outside?",
            ),
            (
                "What changes when a gas is squeezed?",
                2,
                "Draw the same ten gas particles before and after a piston moves in. Which distance changes?",
            ),
        ],
    }
)
