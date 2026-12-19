"""Public examples for the same prediction and transfer format used in private lessons."""

from dataclasses import replace

from challenge import Challenge

CASES = {
    "lesson": Challenge(
        "Two empty, sealed cans sit in humid air. One is ice cold and the other is at room temperature. Which is more likely to get wet outside?",
        [
            [
                "Neither can",
                "A seal keeps liquid inside, but the air touching the outside already contains water vapour.",
            ],
            [
                "The cold can",
                "Yes. Even an empty can collects water from the air on its outside.",
            ],
        ],
        "The cold surface cools nearby air. If it cools enough, water vapour condenses into liquid drops. The warm can is a useful comparison because both cans are sealed.",
        "Your glasses mist up when you walk indoors on a cold day. Where was that water a moment ago?",
        "It was water vapour in the warmer indoor air. The cold lenses cool the air next to them and droplets form on the glass.",
        4,
        "cold",
    ),
    "fractions": Challenge(
        "You get half of a 60 g bar or two quarters of a 100 g bar. Which gives you more chocolate?",
        [
            [
                "The 100 g bar",
                "Yes. Two quarters are half, and half of the bigger bar weighs more.",
            ],
            [
                "They are equal",
                "You spotted that two quarters equal one half. Now check the size of each whole bar.",
            ],
        ],
        "Half of 60 g is 30 g. Each quarter of 100 g is 25 g, so two weigh 50 g. The same fraction can describe different amounts.",
        "Two friends have identical rolls. One eats a third. The other eats two sixths. Who ate more? Explain with a fold or a drawing.",
        "They ate the same amount. Split each third in two. The whole now has six equal parts, and the original third covers two of them.",
        8,
        "chocolate",
    ),
    "diffusion": Challenge(
        "Four particles in one litre. Eight in two litres. The dashed line is imaginary. Each side is well mixed. Which way would dye spread overall, on average?",
        [
            [
                "Towards the left",
                "Eight is a larger count. But it is spread through twice as much water. Compare one litre on each side.",
            ],
            [
                "Neither way on average",
                "Yes. Both sides have four particles per litre. Random crossings can still differ in a single trial.",
            ],
        ],
        "Concentration compares amount per unit volume. The two sides have equal concentrations, so there is no preferred direction overall. Individual particles keep moving.",
        "Now there are six particles in the left litre and eight in the right two litres. Predict the overall direction and explain why.",
        "From left to right on average. Six per litre is higher than four per litre, even though there are fewer particles on the left in total.",
        6,
        "dye",
    ),
    "sunlight": Challenge(
        "In a greenhouse, scientists put a harmless tag on some carbon atoms in carbon dioxide. The tag stays with each carbon atom. Could a tag end up in the sugar in a ripe tomato?",
        [
            [
                "Yes, in the fruit",
                "Yes. When the plant makes sugar, the carbon atoms can become part of that sugar.",
            ],
            [
                "No, it stays in the air",
                "The gas can enter through tiny openings in leaves. Its atoms can be rearranged into different molecules.",
            ],
        ],
        "Trace one tagged carbon atom. Carbon dioxide enters the leaf. The plant uses light energy to make sugar from carbon dioxide and water. Sugar can travel from the leaf to the fruit.",
        "The greenhouse runs out of usable carbon dioxide. Could extra water replace it? Explain using the atoms the plant needs.",
        "No. Water supplies hydrogen and oxygen, but no carbon. The plant needs carbon for new sugar.",
        7,
        "lamp",
    ),
    "heart": Challenge(
        "Imagine a model with two pumps. One sends blood to the lungs. The other sends it to the body. The second pump stops. Can blood still make complete trips in this model?",
        [
            [
                "Yes, the lungs take over",
                "The lungs can put oxygen into blood. That is a different job from pushing the blood around the body.",
            ],
            [
                "No, it needs both pumps",
                "Right. Both pushes are needed. Oxygen in the blood is only useful to the toe if the blood can reach it.",
            ],
        ],
        "Blood coming back from the lungs needs a push to reach the body. In you, the two sides of one heart do the two pumping jobs.",
        "Start at your ear. Trace a red blood cell to the lungs and back to your ear. How many times did it pass through your heart?",
        "Twice. Ear to heart, then lungs. Lungs to heart, then ear. The cell picked up oxygen in the lungs.",
        7,
        "route",
    ),
    "clues": Challenge(
        "Imagine finding a note at an old monastery. It says “We shall bake bread on Monday.” What can you tell from that note alone?",
        [
            [
                "They planned to bake",
                "Yes. “Shall” tells us what the writer expected to happen.",
            ],
            [
                "They baked on Monday",
                "That is possible. But the oven could have broken before Monday. Would the note still say the same thing?",
            ],
        ],
        "Try two stories that both fit the note. In one the bread was baked. In the other the plan changed. We need another clue to choose between them.",
        "A second note says “The oven broke on Sunday.” Does that prove they made no bread on Monday? What would you look for next?",
        "It makes a change of plan more likely. They could have repaired the oven or used another one. A dated account of what they baked would help.",
        8,
        "history",
    ),
}
CASES["ridge"] = Challenge(
    "Imagine hot, mostly solid rock rising below two plates that are moving apart. Its temperature changes very little. Could some of the rock melt?",
    [
        [
            "No, it must get hotter",
            "Heating can melt rock. But you also need to ask what happens to the pressure as the rock rises.",
        ],
        [
            "Yes, as pressure falls",
            "Exactly. There is less rock pressing down on it as it rises.",
        ],
    ],
    "At lower pressure, this hot rock can begin to melt at a lower temperature. Only some of it melts. A crack can provide a route for magma, but cannot guarantee a supply.",
    "Two plates slide sideways past each other. A crack opens in cold rock. Does the crack alone tell you to expect an eruption?",
    "No. Look for evidence of a magma supply. Sideways movement alone does not produce the sustained rise of hot mantle shown at a spreading ridge.",
    8,
    "ridge",
)
CASES["volcanoes"] = replace(CASES["ridge"], replay=4)

# These hints also repair the archived players whose scripts predate the second cue.
HINTS = {
    "fractions": [
        "Imagine swapping plates with your friend. Would your share change?",
        "Trace the gold edge with your finger. Has its outline changed or only the lines inside?",
        "Count two new pieces for each of the three old parts, including the plain part.",
        "Each of the two gold thirds became a pair. How many gold pieces make those two pairs?",
        "Count two new slices for each old tomato slice. Do the same for the plain slice to check the whole.",
    ],
    "diffusion": [
        "Zoom in mentally. Could a dye particle change direction when a water molecule hits it?",
        "Cover the numbers. How many dots would you count in one half compared with the other?",
        "Pair each of the two leftward trips with a rightward trip. Count the unpaired trips.",
        "Imagine one particle crossing each way at the same time. Would either half look darker?",
        "Which side has more particles close to the dividing line, each with a chance to cross?",
    ],
    "sunlight": [
        "Water enters through the roots. What else reaches the plant through the leaves?",
        "Does a solar panel collect pieces of the sun, or use something carried by the light?",
        "You still have both materials. What powered the process of joining them into sugar?",
        "Look for the gas whose name includes the atom that water cannot supply.",
        "Imagine building sugar one atom at a time. Which input would have to provide the carbon?",
    ],
    "volcanoes": [
        "Where in the Atlantic are the plates spreading apart beneath an island?",
        "Which type of movement lets hot rock rise and the pressure on it fall?",
        "Trace the slab until it is deep enough to release water. Which land lies above it?",
    ],
}


# The players published in docs/ predate the two-question cap and keep the full
# lists below. A fresh render asks only the questions each lesson kept: these
# are their positions in those lists (the first guess and the fresh case).
KEPT = {
    "sunlight": (0, 4),
    "fractions": (0, 4),
    "diffusion": (0, 4),
    "ridge": (2, 3),
    "heart": (0, 2),
}
# Lessons rewritten since publication. A fresh render brings its own prompts
# and challenge; the lists here only serve the archived player.
REWRITTEN = {"clues"}


def _matching(items, name, count):
    if len(items) != count and name in KEPT:
        items = [items[i] for i in KEPT[name]]
    if len(items) != count:
        raise ValueError(f"{name}: {count} questions but {len(items)} prompts")
    return items


def enrich(name, steps):
    questions = [s for s in steps if s["stop"] is not None]
    if name in REWRITTEN and len(questions) != len(PROMPTS[name]):
        return
    for step, prompt in zip(questions, _matching(PROMPTS[name], name, len(questions))):
        step["prompt"] = prompt
    if name not in HINTS:
        return
    for step, hint in zip(questions, _matching(HINTS[name], name, len(questions))):
        if not step.get("followup"):
            step["followup"] = hint


PROMPTS = {
    "lesson": [
        "What gets smaller when you push the plunger? Explain.",
        "Ten grams of ice melt in a sealed bag. What mass of water is left?",
        "Which side has the higher dye concentration? Why?",
        "Four go right and one goes left. What is the net movement?",
        "The colour looks even. Have the particles stopped?",
        "Where will dye spread faster, warm or cold water? Why?",
        "Identify the gas, liquid and solid. Use motion as evidence.",
        "Is the can leaking? Explain where the drops came from.",
    ],
    "fractions": [
        "Which cut is fair, A or B? How can you tell?",
        "You keep both gold pieces. Do you get more, less or the same amount?",
        "Each third is split in two. How many pieces in the whole bar?",
        "How many sixths are gold? Say the fraction.",
        "Three of four slices have tomato. Halve every slice. How many eighths have tomato? Why?",
    ],
    "diffusion": [
        "Could dye reach the far end without stirring? What moves it?",
        "Which side has the higher concentration? Use the numbers.",
        "Six go right and two go left. How many overall, and which way?",
        "The colour looks even. Does that mean the particles have stopped?",
        "More scent on the right. Predict the net direction. Could one particle go the other way?",
    ],
    "sunlight": [
        "Did the roots collect sugar or did the plant make it? Why?",
        "Does sunlight supply another material or energy?",
        "The only light goes off. Can photosynthesis continue? Explain.",
        "Which gas must enter the leaf, and what does it supply?",
        "There is no usable carbon dioxide. Could a brighter lamp alone help? Why?",
    ],
    "volcanoes": [
        "Which is more likely to erupt today, Iceland or Ireland?",
        "Where is melting more likely, sliding or spreading? Explain.",
        "Trench or inland? Follow the sinking plate and explain.",
    ],
    "ridge": [
        "Which island lies on the plate boundary?",
        "Would a deep crack in Ireland necessarily let lava out? Why?",
        "Where would rock rise and begin melting, A or B? Explain.",
        "Two ocean plates meet. Point to where volcanoes will form, and explain why.",
        "Why are eruptions more likely in Iceland than in Ireland today?",
    ],
    "heart": [
        "Your muscles use oxygen. Do they use up the blood too?",
        "Where does blood go after the lungs? Why?",
        "Trace another delivery to the arm. Where does the oxygen come from?",
    ],
    "clues": [
        "Can the walls tell us where or exactly when people prayed? Why?",
        "Did everyone come, or was that the plan? Explain.",
        "What meal do the bones suggest? Can you prove it happened every Friday?",
    ],
}


def challenge_for(name):
    """A lesson rewritten since these cases carries its own check: use it."""
    import json
    from pathlib import Path

    path = Path(__file__).parent / "lessons" / (name + ".json")
    if path.is_file() and json.loads(path.read_text()).get("practice", {}).get("challenge"):
        from story import load

        case = load(path).PRACTICE.challenge
        return case if isinstance(case, Challenge) else Challenge(**case)
    return CASES[name]
