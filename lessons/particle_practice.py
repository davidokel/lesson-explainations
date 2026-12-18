"""The first public film predates the chapter format. Preserve its measured timings."""

from pathlib import Path

from practice import Practice

PRACTICE = Practice(
    "Use particle motion and spacing to explain what you can see.",
    "Junior Cycle Science · Chemical World · Particle model of matter",
    "https://www.curriculumonline.ie/junior-cycle/junior-cycle-subjects/science/",
    (
        (
            "A sealed syringe contains air. Push the plunger in. What changes?",
            "The particles are closer together. Their size and number stay the same.",
        ),
        (
            "Where do droplets on the outside of a cold bottle come from?",
            "Water vapour in nearby air cools and condenses on the surface.",
        ),
        (
            "When dye is evenly spread, has each particle stopped?",
            "No. Particles still move randomly. Opposite crossings balance on average.",
        ),
    ),
    (
        (
            "A wet towel dries without boiling. Explain how.",
            "Some water molecules escape from its surface into the air. This is evaporation.",
        ),
        (
            "A sealed bag contains 40 g of ice. It melts. What mass of water is there?",
            "40 g. The particles can move past each other now but none has left the bag.",
        ),
        (
            "A cold mirror mists over in a bathroom. Would a warmer mirror mist as easily?",
            "No. The colder mirror is more likely to cool the nearby air enough for water vapour to condense.",
        ),
    ),
    "Saying that the container leaks or that cold turns air itself into water.",
    "Draw the water molecules before and after the drops appear. Where were they at first?",
    "Water vapour is already in the air. Near a sufficiently cold surface it cools and becomes liquid. The water molecules remain water molecules.",
    "“It happened because the can was cold.” Ask where the water was before it became a drop.",
)


def steps(path):
    def seconds(value):
        m, s = value.split(":")
        return 60 * int(m) + float(s)

    phrases = []
    for cue in Path(path).read_text().strip().split("\n\n")[1:]:
        line, *words = cue.splitlines()
        a, b = line.split(" --> ")
        phrases.append([seconds(a), seconds(b), " ".join(words)])
    chapters = [
        (0, "The cold can"),
        (
            21.38,
            "Trapped air",
            41.52,
            "Imagine counting the particles before and after the push.",
            "If the same particles fit in less space, what happens to their separation?",
        ),
        (44.27, "Inside a syringe"),
        (49.89, "Three states"),
        (119.25, "Back to the can"),
        (
            134.66,
            "Ice in a bag",
            140.72,
            "Check the seal. Can any water leave?",
            "Count the particles before and after melting. What changed besides their arrangement?",
        ),
        (144.06, "Counting particles"),
        (
            149.86,
            "A drop of dye",
            185.15,
            "Compare equal volumes of water.",
            "In two equal boxes, which has more dye particles?",
        ),
        (187.52, "Compare the two sides"),
        (
            193.69,
            "Crossing the line",
            198.67,
            "Match one journey each way.",
            "Four went right. Can one leftward trip balance all four?",
        ),
        (201.52, "Overall movement"),
        (
            214.70,
            "An even colour",
            217.96,
            "Imagine two particles swapping places.",
            "Would you notice that swap from the colour alone?",
        ),
        (220.31, "Movement continues"),
        (
            225.10,
            "Two temperatures",
            231.56,
            "Think about particle speed.",
            "In which tank do particles have more kinetic energy on average?",
        ),
        (234.52, "Temperature and motion"),
        (
            249.55,
            "Identify the states",
            256.74,
            "Start with the spacing.",
            "Which particles stay near a fixed position? Which can move past their neighbours?",
        ),
        (260.10, "Checking the states"),
        (
            263.56,
            "Explain the drops",
            270.12,
            "The can is sealed. Think about the air around it.",
            "Which gas in the air could form these drops?",
        ),
        (274.48, "Check your explanation"),
    ]
    result = []
    for i, (a, title, *help_) in enumerate(chapters):
        b = chapters[i + 1][0] if i + 1 < len(chapters) else 279.5
        stop, hint, followup = help_ or (None, "", "")
        result.append(
            {
                "title": title,
                "start": a,
                "end": b,
                "stop": stop,
                "hint": hint,
                "followup": followup,
                "speaker": "Narration",
                "phrases": [p for p in phrases if a <= p[0] < b],
            }
        )
    return result
