"""An investigation for Junior Cycle Geography, learning outcome 1.1."""

from dialogue import turn
from practice import Practice

AGE = "junior"
DRAWING_INPUTS = ["studio.py"]
FILMS = {"lava": 240, "section": 144}
SHOT_FILMS = {"ridge-0": "lava", "ridge-4": "section"}
SHOT_INPUTS = {f"ridge-{i}": ["terrain.py"] for i in range(1, 22) if i != 20}
for index in (2, 3, 4, 21):
    SHOT_INPUTS[f"ridge-{index}"].append("assets/atlantic.png")
SHOT_INPUTS["ridge-14"].append("assets/andes.png")


def shot(i, title, line, learner=False, hint="", think=5):
    def draw(s, t):
        from terrain import paint

        from film import plate
        from studio import Layout, arrow
        from motion import ease, Stage
        from PIL import Image

        if i == 0:
            plate(s, "lava", 240, t)
            if t > 1:
                Layout(s, AGE).label("Iceland", 176, 548, focus=True)
            return
        if i == 4 and t >= 1.8:
            a = Stage("#112331")
            plate(a, "section", 144, t - 1.8)
            if t < 2.4:
                paint(s, 1.7, i)
                s.hi.paste(Image.blend(s.hi, a.hi, ease((t - 1.8) / 0.6)))
                return
            s.image.paste(a.image)
            layout = Layout(s, AGE)
            layout.label("Across Iceland   /   Model", 640, 59, size=38)
            if t > 5.8:
                layout.label("West", 167, 152)
                layout.label("East", 1113, 152)
                layout.label("Plate", 304, 301)
                layout.label("Mantle", 636, 474, focus=True)
                for side in [-1, 1]:
                    arrow(
                        s.d,
                        (640 + side * 57, 236),
                        (640 + side * 169, 236),
                        "#ffffff",
                        8,
                    )
            if t > s.beat(2, 8):
                layout.label("Mostly solid rock", 636, 551)
            return
        paint(s, t, i)

    return turn(
        title,
        draw,
        line,
        learner=learner,
        full_bleed=True,
        background="#0a1927",
        hint=hint,
        think=think if hint else 0,
        visual_key=f"ridge-{i}",
    )


SCENES = [
    shot(
        0,
        "A river of fire",
        "Imagine standing above a glowing river of lava in Iceland. | You can see where the lava goes. But why did it break through here?",
    ),
    shot(
        1,
        "A clue on the Antrim coast",
        "Wait. Those huge stone columns at the Giant's Causeway in Ireland came from cooling lava too. | Why does Iceland still have eruptions, while Ireland hasn't had one for millions of years?",
        True,
    ),
    shot(
        2,
        "Two islands",
        "Here's the first clue. The rigid outer shell of Earth is broken into huge moving pieces called plates. | Watch the line where two plates meet. | It runs right through Iceland, and nowhere near Ireland.",
    ),
    shot(
        3,
        "The Mid-Atlantic Ridge",
        "That line is the Mid Atlantic Ridge. | The North American plate and the Eurasian plate are moving apart by a few centimetres a year. | Ireland moves with the Eurasian plate, well away from the ridge.",
    ),
    shot(
        4,
        "Below the ridge",
        "Let's slice across Iceland, from west to east. | Look beneath the plates. This hot layer is the mantle. | Surprisingly, most of it is solid rock. It can flow very slowly.",
    ),
    shot(
        5,
        "A crack in Ireland",
        "So if a deep crack opened in Ireland, would lava come straight out of it?",
        True,
    ),
    shot(
        6,
        "A route and a supply",
        "Not on its own. A crack can give molten rock a route to the surface. | But without a supply of molten rock, nothing erupts. So how does Iceland make it?",
    ),
    shot(
        7,
        "Follow the rock",
        "Follow the outlined piece of hot mantle. | As the plates spread, mantle rises to fill the space beneath them. | There's less rock pressing down on it now. The pressure falls.",
    ),
    shot(
        8,
        "Melting without extra heat",
        "At lower pressure, this rock can start to melt at a lower temperature. | So even without adding heat, part of the rock melts. | Those orange pockets of molten rock are called magma.",
    ),
    shot(
        9,
        "From magma to lava",
        "Magma is usually less dense than the rock around it. | It can rise through fractures. | Once it erupts at the surface, we call it lava. | Over many eruptions, layers of cooled lava can build a volcano.",
    ),
    shot(
        10,
        "Why an island?",
        "If the ridge makes magma along the ocean floor, why does Iceland rise so far above the sea?",
        True,
    ),
    shot(
        11,
        "Two effects together",
        "Beneath Iceland, unusually hot mantle also rises. We call this a hotspot. | Together, the hotspot and spreading ridge supply enough magma to build thick crust that stands above sea level. | Some hotspots form volcanoes far from plate edges, like Hawaii.",
    ),
    shot(
        12,
        "Test the rule",
        "Here are two boundaries, seen from above. Watch the arrows. | Where would hot rock rise and start melting, [[A]] or [[B]]?",
        hint="Which motion leaves a gap for rock to rise into? || Where would the pressure on that rock fall?",
    ),
    shot(
        13,
        "Check your prediction",
        "At [[B]]! There the plates move apart, so hot rock rises and the pressure drops. | At [[A]], the plates slide past each other. That can cause earthquakes, but usually produces little magma.",
        True,
    ),
    shot(
        14,
        "The Andes",
        "Now look at the Andes, along the west coast of South America. | Here's a puzzle. These plates move towards each other. So what makes rock melt here?",
    ),
    shot(
        15,
        "Subduction",
        "The denser oceanic plate bends and sinks beneath the continent. | That's called subduction. The deep dip where it bends is an ocean trench. | Follow the plate down beneath the land.",
    ),
    shot(
        16,
        "Water changes the melting point",
        "As the sinking plate heats up, water is released from its minerals. | That water lowers the temperature needed to melt the hot mantle above the plate. | Some mantle melts. Magma can rise through the continent.",
    ),
    shot(
        17,
        "Two ocean plates",
        "Now a new place, far from any continent. Two ocean plates move towards each other, and the one on the right sinks under the other. | Where will new volcanoes form? Point to the place, and explain why.",
        hint="Where is the sinking plate deep enough to release water? || What lies above that part of the plate?",
    ),
    shot(
        18,
        "Check your reasoning",
        "Above the plate that is not sinking, some distance from the trench. At the trench the plate has only just started to sink. | Deeper down, water helps the mantle above the plate melt. | Magma rises through the sea floor there and builds volcanic islands, in a curved chain like the Lesser Antilles in the Caribbean.",
        True,
    ),
    shot(
        19,
        "A chain of volcanoes",
        "Back to the Andes coast, now seen from above. | The oceanic plate sinks along a whole stretch of coastline. | That's why volcanoes can form a chain roughly parallel to the trench.",
    ),
    shot(
        21,
        "Explain the difference",
        "Back to our two islands. Iceland sits on a spreading ridge. Hot mantle rises, pressure drops, and some rock melts. | A hotspot supplies extra magma too. | Ireland has evidence of ancient lava, but today it's far from that spreading boundary, | and far from any sinking plate, where water helps the mantle melt.",
        True,
    ),
]
PRACTICE = Practice(
    "Use plate motion to explain where rock melts and where volcanoes can form.",
    "Junior Cycle Geography · Common level · 1.1 · Volcano formation and distribution",
    "https://www.curriculumonline.ie/getmedia/2a7a8d03-00e6-4980-bf20-f58def95688f/JC_Geography-en.pdf",
    (
        (
            "Does a new crack in the ground guarantee an eruption?",
            "No. A crack may provide a path, but there must be magma beneath it.",
        ),
        (
            "How could hot solid rock start melting without getting hotter?",
            "When mantle rock rises, the pressure on it falls. Some can then melt at its existing temperature.",
        ),
        (
            "At what point does magma become lava?",
            "When molten rock erupts at the surface. While underground we call it magma.",
        ),
    ),
    (
        (
            "A submarine finds fresh lava along a long underwater ridge. What motion might explain it?",
            "Two plates could be spreading apart. Rising mantle melts partly as pressure falls, supplying magma along the ridge.",
        ),
        (
            "A plate sinks beneath a row of islands. Why might several islands have volcanoes?",
            "The sinking plate releases water along its length. This helps the hot mantle above it melt. Magma can rise to build a row of volcanoes.",
        ),
        (
            "An island far inside a plate erupts. Does this disprove the link to plate edges?",
            "No. Many volcanoes follow plate edges, but a hotspot can supply magma within a plate too.",
        ),
    ),
    "All plate edges produce volcanoes because the Earth is liquid underneath. Most of the mantle is solid, and sliding alone rarely produces much melt.",
    "Pointing some distance from the trench is a start. Replay the two ocean plates and ask why the mantle above the sinking plate melts. Listen for water lowering the melting temperature.",
    "Iceland sits on a spreading ridge. Hot mantle rises, pressure drops and some rock melts. A hotspot supplies extra magma. Magma can rise through cracks and erupt as lava. Ireland lies away from that ridge, so the same process is much less likely there.",
    partial='“The volcanoes form away from the trench.” Ask what the sinking plate releases and how that affects the hot rock above it.',
)
