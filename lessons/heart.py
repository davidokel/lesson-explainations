from math import pi, sin, cos, tan
from film import plate
from graphics import cue
from dialogue import turn
from motion import WHITE, GOLD, INK, tween, alternate
from studio import Layout, arrow
from practice import Practice

AGE = "senior"
DRAWING_INPUTS = ("studio.py",)
FILMS = {"cell": 120, "kick": 96}
SHOT_FILMS = {"deliver": "cell", "kick": "kick", "again": "kick"}
SHOT_INPUTS = {k: ["graphics.py"] for k in ("kick", "again")}
PRACTICE = Practice(
    "Trace one red blood cell on a full trip and explain what changes at each stop.",
    "Fifth and sixth classes · Science · Living things · Human life",
    "https://www.curriculumonline.ie/primary/curriculum-areas/social-environmental-and-scientific-education/science/",
    (
        (
            "Start in the lungs. Trace a trip to a toe and back.",
            "Lungs, heart, toe, heart, lungs. Each visit to the heart gives blood another push.",
        ),
        (
            "What does a muscle take from blood?",
            "Oxygen helps the muscle release energy from food. Red blood cells keep travelling.",
        ),
        (
            "Why must the heart relax?",
            "Its pumping spaces need to fill with blood before the next squeeze.",
        ),
    ),
    (
        (
            "A friend draws a line from heart to hand and stops. Repair the picture.",
            "Draw the return to the heart, then the trip to the lungs and back to the heart. Blood keeps moving in a circuit.",
        ),
        (
            "Would squeezing faster replace breathing?",
            "No. Squeezing moves blood. Breathing brings in fresh air so oxygen can pass into the blood.",
        ),
        (
            "Show the trip with a button and a pea. Which would you leave at a working muscle?",
            "If the button is the cell and the pea is oxygen, leave the pea there. Bring the button back through the heart to the lungs for another pea.",
        ),
    ),
    "If blood disappears in their story, ask what returns to fill the heart.",
    "Show me how one red blood cell could deliver oxygen twice to your shoulder.",
    "The heart fills and squeezes blood to the lungs. Blood picks up oxygen and returns to the heart. Another squeeze sends it to a muscle. Some oxygen leaves, and the blood returns to the heart to go round again.",
    partial='“The blood goes to the lungs for oxygen.” Ask what gives it the push to get from there to a toe.',
)


def oval(d, x, y, w, h, c):
    d.ellipse((x - w, y - h, x + w, y + h), c)


O2 = "#4FE3F2"
CO2 = "#8E8AA8"  # carbon dioxide: a muted grey-violet, never confused with oxygen


def oxygen(s, x, y, colour=O2, r=10):
    from kit import look

    look.sphere(s, x, y, r, colour)


def cell(s, x, y, n=0, marked=True):
    d = s.d
    if marked:
        oval(d, x, y, 49, 41, INK)
        oval(d, x, y, 45, 37, GOLD)
    oval(d, x, y, 36, 29, "#881934")
    oval(d, x, y - 4, 33, 23, "#ff4d54")
    oval(d, x, y - 4, 19, 12, "#b41739")
    for i in range(n):
        oxygen(s, x + (i - 1) * 22, y - 3)


def route(p):
    a = p * pi / 2
    return 875 - 186 * sin(a), 330 + 207 * cos(a)


def muscle(d):
    for i in range(-5, 6):
        w = 210 - 4 * i * i
        oval(d, 875, 543 + i * 11, w, 16, "#952646")
        oval(d, 875, 540 + i * 11, w - 3, 11, "#ec6664")
        oval(d, 875, 537 + i * 11, w - 16, 3, "#ffafa0")


def map_view(s, p, n, drop, load, pulse, arm, ask, blank=False, fill=1.0):
    """pulse: how far both chambers are squeezed (0-1); fill: how full they are."""
    d = s.d
    for sign in (-1, 1):
        x = 875 + sign * 98
        oval(d, x, 142, 89, 104, "#ac3d59")
        oval(d, x, 136, 83, 97, "#ff928e")
        oval(d, x + sign * 35, 174, 72, 71, "#f18384")
        for a, b in ((78, 58), (126, 0), (113, -56)):
            d.line([(875, 66), (x, 127), (875 + sign * a, 127 + b)], "#9f3a55", 12)
        d.line([(875, 12), (875, 66), (x, 127)], "#ffdfb2", 21)
    muscle(d)
    path = [route(i / 100) for i in range(401)]
    for c, w in [("#823251", 64), ("#ff9590", 54), ("#fff3e3", 42)]:
        d.ellipse(
            (689 - w // 2, 123 - w // 2, 1061 + w // 2, 537 + w // 2),
            outline=c,
            width=w,
        )
    for i in (0.42, 1.58, 2.42, 3.58):
        arrow(d, route(i - 0.09), route(i + 0.09), INK, 8)
    for k in range(14):
        q = (p + k * 4 / 14) % 4
        if k and abs(q - 1) > 0.26 and abs(q - 3) > 0.26:
            oval(d, *route(q), 13, 10, "#b72e45")
    d.rounded_rectangle((709, 253, 1041, 407), 30, "#bc3852")
    # Both chambers swell as they fill and shrink together as they squeeze.
    size = 1 + 0.08 * fill - 0.2 * pulse
    blood = (0.35 + 0.65 * fill) * (1 - 0.6 * pulse)
    for sign in (-1, 1):
        x = 875 + sign * 166
        oval(d, x, 330, 91 * size, 86 * size, "#f6c445" if pulse > 0.3 else "#781234")
        oval(d, x, 326, 83 * size, 78 * size, "#eb455a")
        oval(d, x, 330, 62 * size * blood, 70 * size * blood, "#771933")
    if blank:
        # The test hides the lungs drawing too, so the picture gives nothing away.
        from kit import look

        look.card(s, (700, 20, 1050, 250), "#dfe8ec", 40, 0.06, 8)
    layout = Layout(s, AGE)
    layout.label("?" if blank else "Lungs", 875, 140 if blank else 197, size=33)
    layout.label("?" if ask else "Heart", 875, 330, size=34)
    layout.label("Arm muscle" if arm else "Leg muscle", 875, 458, size=32)
    x, y = route(p)
    cell(s, x, y, 1 if drop or load else n)
    if drop or load:
        for i in (0, 1):
            f = drop or (1 - load)
            oxygen(s, x + i * 22 + f * (i * 60 - 30), y - 3 + f * (69 if drop else -80))
    if load:
        # At the lungs, carbon dioxide leaves the blood to be breathed out.
        for i in (0, 1):
            oxygen(s, x - 30 + i * 60 + load * (i * 30 - 15), y - 20 - load * 95, CO2, 9)


def exchange(s, t, cx=640, cy=372, r=250, co2=2.5):
    """A magnified view where a capillary touches a muscle cell: oxygen moves
    into the muscle, carbon dioxide moves into the blood."""
    from kit import look

    d = s.d
    u = r / 136
    look.disc(s, cx, cy, r + 10, "#FFFFFF", 0.05, 14)
    box = (cx - r, cy - r, cx + r, cy + r)
    d.ellipse(box, "#F6D6D2")
    # Capillary on the left, muscle cell on the right, a thin shared wall.
    d.pieslice(box, 90, 270, "#C9374A")
    d.rectangle((cx - 4 * u, cy - r + 8, cx + 4 * u, cy + r - 8), "#F2B6AE")
    for k in range(4):
        y = cy - 75 * u + 50 * u * k
        d.line((cx + 24 * u, y, cx + r - 22 * u - abs(y - cy) * 0.35, y), "#E9A39C", round(6 * u))
    big = Stage_cell(s, cx - 64 * u, cy, u)
    # The same three dots as the close-up: two pass into the muscle, one stays.
    k = min(1, max(0, (t - 0.5) / 2.2))
    oxygen(s, cx - 64 * u, cy + 30 * u, O2, 13 * u)
    for i, y in enumerate((cy - 30 * u, cy)):
        x0 = cx - 64 * u + (i * 2 - 1) * 24 * u
        oxygen(s, x0 + (cx + 76 * u + 10 * i * u - x0) * k, y - 10 * u * k, O2, 13 * u)
    m = min(1, max(0, (t - co2) / 2.2))
    if m > 0:
        for y in (cy - 62 * u, cy + 60 * u):
            oxygen(s, cx + 70 * u - 120 * u * m, y, CO2, 12 * u)
    s.text(cx - 64 * u, cy + r - 40 * u, "Blood", 40, WHITE)
    s.text(cx + 64 * u, cy + r - 40 * u, "Muscle cell", 34)
    if t > 1:
        look.pill(s, cx + r + 130, cy - 90, "Oxygen in", O2, 34)
    if m > 0.5:
        look.pill(s, cx - r - 150, cy + 90, "Carbon dioxide out", "#D9D6E8", 30)
    return big


def Stage_cell(s, x, y, u):
    """The marked red blood cell, drawn at magnification u."""
    from kit import look

    look.disc(s, x, y, 52 * u, GOLD, 0.1)
    look.disc(s, x, y, 42 * u, "#E2323E", 0.2)
    s.d.ellipse((x - 22 * u, y - 14 * u, x + 22 * u, y + 10 * u), "#B41739")


def kick(s, t, again):
    plate(s, "kick", 96, min(3.22, t))
    if again:
        cue(
            s,
            t,
            "Another delivery",
            "The muscle uses oxygen.",
            "The blood keeps moving.",
            age=AGE,
            at=3.25,
        )
    else:
        cue(s, t, "One kick", "Does the leg use", "up the blood?", age=AGE, at=3.25)


def close_up(s, t, duration):
    # End on the three dots just before the map shows two leaving for the muscle.
    frame = round(119 * min(1, t / duration))
    plate(s, "cell", 120, frame / 24)
    layout = Layout(s, AGE)
    layout.label("Red blood cell", 202, 176, anchor=(470, 330), size=38)
    # Perspective projection of the rightmost dot in engines/cell.js.
    angle = -0.87 + 0.51 * sin(frame / 119 * pi * 0.76)
    scale = 360 / tan(pi / 10) / (8 - 0.66 * cos(angle))
    edge = (640 + 0.635 * scale, 360 - (0.25 - 0.66 * sin(angle)) * scale)
    layout.label("Oxygen", 1075, 216, anchor=edge, size=38)


def shot(key, title, lines, text, learner=False, think=0, hint=""):
    def draw(s, t):
        if key in ("kick", "again"):
            kick(s, t, key == "again")
            return
        if key == "deliver" and t < s.beat(1, 2.9):
            close_up(s, t, s.beat(1, 2.9))
            return
        if key == "deliver":
            exchange(s, t - s.beat(1, 2.9), co2=s.beat(2, 7.0) - s.beat(1, 2.9))
            Layout(s, AGE).label("Inside the leg muscle", 640, 62, size=40)
            return
        from kit import look

        d = s.d
        look.card(s, (38, 38, 510, 604), "#143450", 34, 0.08, 14)
        d.text((78, 100), title, fill=GOLD, font=alternate(34), anchor="lm")
        for i, line in enumerate(lines.split("/")):
            d.text(
                (78, 196 + 61 * i), line, fill=WHITE, font=alternate(42), anchor="lm"
            )

        def step(k, duration=2.3):
            start = s.beat(k, k * 2.9)
            return tween(t, start, start + duration, 0, 1)

        if True:
            cell(s, 117, 448)
            oxygen(s, 117, 548)
            for name, y in (("Red blood cell", 448), ("Oxygen", 548)):
                d.text((184, y), name, fill=WHITE, font=alternate(32), anchor="lm")
        p, n, drop, load, pulse, fill, tag = 0, 1, 0, 0, 0, 1.0, None
        if key == "deliver":
            n, drop = 3, step(1, 1.6)
        elif key == "return":
            p = step(1)
        elif key == "pump":
            # Fill on "relaxes so blood can fill it", squeeze on "Then it squeezes".
            p = 1 + step(1)
            fill = 0.0 + step(0, 2.4)
            b1 = s.beat(1, 2.9)
            pulse = tween(t, b1, b1 + 0.6, 0, 1) - tween(t, b1 + 2.6, b1 + 3.4, 0, 1)
            tag = ("Both squeeze", "#f6c445") if t >= b1 else ("Both fill", "#ffd3cf")
        elif key == "lungs":
            p, load = 2, step(1, 1.6)
        elif key in ("ask", "left"):
            p, n = 2, 3
            if key == "left":
                p += step(0)
        elif key == "push":
            p, n = 3 + step(1), 3
            pulse = sin(pi * step(1, 1.4))
        elif key == "arm":
            p = step(0) + step(1) + step(3) + step(4)
            load = step(2, 1.5) if p == 2 else 0
            n = 3 if p > 2 else 1
            pulse = sin(pi * step(1, 1.4)) + sin(pi * step(4, 1.4))
        map_view(s, p, n, drop, load, pulse, key in ("test", "arm"), key in ("ask", "test"), key == "test", fill)
        if tag:
            look.pill(s, 600, 650, *tag, 30)

    return turn(
        title,
        draw,
        text,
        learner=learner,
        think=think,
        hint=hint,
        full_bleed=True,
        background="#effafa",
        visual_key=key,
    )


SCENES = [
    shot(
        "kick",
        "One kick",
        "Does the leg/use up the/blood?",
        "You kick a ball. Your leg muscles use oxygen carried by your blood. Do they use up the blood too? What do you think?",
        think=4,
        hint="Picture what would have to happen before your next kick. || Would the muscle need a new red blood cell every time?",
    ),
    shot(
        "deliver",
        "One red blood cell",
        "Watch the dots/and the cell.",
        "The gold ring marks one red blood cell inside a tiny tube. The dots stand for oxygen. | Some oxygen passes into a muscle cell. It helps the muscle release energy from food. | Carbon dioxide, a waste gas, passes the other way, into the blood.",
    ),
    shot(
        "doubt",
        "A puzzle",
        "Where can the/cell go now?",
        "I thought the blood got used up. I can still see the cell! Where does it go now?",
        True,
    ),
    shot(
        "return",
        "The way back",
        "Blood flows/back to the/heart.",
        "Look at the tube on the left of our map. | Blood flows back to the heart through tubes called blood vessels. Our cell goes with it.",
    ),
    shot(
        "pump",
        "A heartbeat",
        "Fill, then/squeeze.",
        "Your heart is a muscle. It relaxes so blood can fill it. | Then it squeezes, pushing blood towards the lungs. Both sides pump together. We're following just one cell.",
    ),
    shot(
        "lungs",
        "In the lungs",
        "Oxygen joins/the blood.",
        "When you breathe in, fresh air enters your lungs. | Oxygen passes from that air into the blood, and carbon dioxide leaves the blood, so you breathe it out. Our cell can carry more oxygen again.",
    ),
    shot(
        "ask",
        "Your turn",
        "Lungs to leg .../which stop/in between?",
        "Can the cell go straight from the lungs to my leg? Or is there another stop first?",
        True,
    ),
    shot(
        "left",
        "Another stop",
        "Back to the/other side of/the heart.",
        "Blood returns to the other side of the heart. | Here it can get the push it needs to reach the body.",
    ),
    shot(
        "push",
        "Full circle",
        "The same cell/returns to/the leg.",
        "Watch the ring. | A squeeze sends blood out to the body. Our cell could reach that leg again. This map leaves out the many branches it could take.",
    ),
    shot(
        "again",
        "Another kick",
        "What gets/used up?",
        "So my leg uses oxygen. The blood keeps going round, carrying more oxygen for the next kick.",
        True,
    ),
    shot(
        "test",
        "A drummer",
        "From the arm/back to the arm./Trace the trip.",
        "A drummer's arm has just taken oxygen from the blood. Follow the ring with your finger for another delivery to that arm. Where does more oxygen come from?",
        think=5,
        hint="Look for two visits to the pump. || Where can blood pick up oxygen from the air?",
    ),
    shot(
        "arm",
        "One possible trip",
        "Follow the/ring all the/way round.",
        "From the arm, blood flows back to the heart. | A squeeze sends it to the lungs. The heart only pushes; it adds no oxygen. | The lungs do that: blood picks up oxygen from the air we breathe. | Back to the heart for another push. | Then out to the arm, ready to deliver again.",
    ),
]
