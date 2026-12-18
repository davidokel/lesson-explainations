from math import pi, sin, cos, tan
from film import plate
from dialogue import turn
from motion import WHITE, GOLD, INK, tween, alternate
from studio import Layout, arrow
from practice import Practice

AGE = "senior"
DRAWING_INPUTS = ("studio.py", "film.py", "engines/cell.js")
FILMS = {"cell": 120}
SHOT_FILMS = {"deliver": "cell"}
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
)


def oval(d, x, y, w, h, c):
    d.ellipse((x - w, y - h, x + w, y + h), c)


def oxygen(d, x, y):
    oval(d, x, y, 11, 11, INK)
    oval(d, x, y, 8, 8, "#79ffff")


def cell(d, x, y, n=0, marked=True):
    if marked:
        oval(d, x, y, 49, 41, INK)
        oval(d, x, y, 45, 37, GOLD)
    oval(d, x, y, 36, 29, "#881934")
    oval(d, x, y - 4, 33, 23, "#ff4d54")
    oval(d, x, y - 4, 19, 12, "#b41739")
    for i in range(n):
        oxygen(d, x + (i - 1) * 22, y - 3)


def route(p):
    a = p * pi / 2
    return 875 - 186 * sin(a), 330 + 207 * cos(a)


def muscle(d):
    for i in range(-5, 6):
        w = 210 - 4 * i * i
        oval(d, 875, 543 + i * 11, w, 16, "#952646")
        oval(d, 875, 540 + i * 11, w - 3, 11, "#ec6664")
        oval(d, 875, 537 + i * 11, w - 16, 3, "#ffafa0")


def map_view(s, p, n, drop, load, pulse, arm, ask):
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
    for sign in (-1, 1):
        x = 875 + sign * 166
        oval(d, x, 330, 91, 86, "#781234")
        oval(d, x, 326, 83, 78, "#eb455a")
        oval(d, x, 330, 59 - 16 * pulse, 67 - 13 * pulse, "#771933")
    layout = Layout(s, AGE)
    layout.label("Lungs", 875, 197, size=33)
    layout.label("?" if ask else "Heart", 875, 330, size=34)
    layout.label("Arm muscle" if arm else "Leg muscle", 875, 458, size=32)
    x, y = route(p)
    cell(d, x, y, 1 if drop or load else n)
    if drop or load:
        for i in (0, 1):
            f = drop or (1 - load)
            oxygen(d, x + i * 22 + f * (i * 60 - 30), y - 3 + f * (69 if drop else -80))


def kick(s, t):
    d = s.d
    d.rounded_rectangle((540, 44, 1220, 604), 60, "#b4ebdb")
    d.rectangle((540, 475, 1220, 540), "#68c9a0")
    a = tween(t, 0, 1.45, -0.7, 0.48)
    x, y = 816 + 210 * sin(a), 257 + 210 * cos(a)
    d.line([(737, 53), (816, 257), (x, y)], "#b96142", 103, joint="curve")
    oval(d, 816, 257, 51, 51, "#b96142")
    d.polygon([(620, 45), (842, 45), (882, 170), (683, 217)], INK)
    d.line([(816 + 68 * sin(a), 257 + 68 * cos(a)), (x, y)], WHITE, 102)
    d.rounded_rectangle((x - 55, y - 22, x + 110, y + 52), 32, INK)
    d.line([(x - 40, y + 29), (x + 90, y + 29)], GOLD, 10)
    f = tween(t, 1.24, 1.85, 0, 1)
    u, v = 1055 + 91 * f, 443 - 116 * f
    oval(d, u, v, 65, 65, INK)
    oval(d, u, v, 59, 59, WHITE)
    for i in range(6):
        b = i * 2 * pi / 5 + f
        oval(d, u + (i > 0) * 53 * cos(b), v + (i > 0) * 53 * sin(b), 17, 17, INK)


def close_up(s, t, duration):
    # End on the three dots just before the map shows two leaving for the muscle.
    frame = round(119 * min(1, t / duration))
    plate(s, "cell", 120, frame / 24)
    layout = Layout(s, AGE)
    layout.label("Red blood cell", 202, 176, anchor=(382, 325), size=38)
    # Perspective projection of the rightmost dot in engines/cell.js.
    angle = -0.87 + 0.51 * sin(frame / 119 * pi * 0.76)
    scale = 360 / tan(pi / 10) / (8 - 0.66 * cos(angle))
    edge = (640 + 0.635 * scale, 360 - (0.25 - 0.66 * sin(angle)) * scale)
    layout.label("Oxygen", 1075, 216, anchor=edge, size=38)


def shot(key, title, lines, text, learner=False, think=0, hint=""):
    def draw(s, t):
        if key == "deliver" and t < s.beat(1, 2.9):
            close_up(s, t, s.beat(1, 2.9))
            return
        d = s.d
        d.rounded_rectangle((38, 38, 510, 604), 34, "#143450")
        d.text((78, 100), title, fill=GOLD, font=alternate(34), anchor="lm")
        for i, line in enumerate(lines.split("/")):
            d.text(
                (78, 196 + 61 * i), line, fill=WHITE, font=alternate(42), anchor="lm"
            )

        def step(k, duration=2.3):
            start = s.beat(k, k * 2.9)
            return tween(t, start, start + duration, 0, 1)

        if key in ("kick", "again"):
            kick(s, t if key == "kick" else 2)
            return
        cell(d, 117, 448)
        oxygen(d, 117, 548)
        for name, y in (("Red blood cell", 448), ("Oxygen", 548)):
            d.text((184, y), name, fill=WHITE, font=alternate(32), anchor="lm")
        p, n, drop, load, pulse = 0, 1, 0, 0, 0
        if key == "deliver":
            n, drop = 3, step(1, 1.6)
        elif key == "return":
            p = step(1)
        elif key == "pump":
            p = 1 + step(1)
            pulse = sin(pi * step(1, 1.4))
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
        map_view(s, p, n, drop, load, pulse, key in ("test", "arm"), key == "ask")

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
        "The gold ring marks one red blood cell inside a tiny tube. The dots stand for oxygen. | Some oxygen passes out into the muscle. It helps the muscle release energy from food.",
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
        "When you breathe in, fresh air enters your lungs. | Oxygen passes from that air into the blood. Our cell can carry more oxygen again.",
    ),
    shot(
        "ask",
        "Your turn",
        "Lungs to leg .../which stop/in between?",
        "Can the cell go straight from the lungs to my leg? Trace the tube. Which stop comes next, and why?",
        True,
        4,
        "Follow the arrow down from the lungs. || What gives blood the push to reach a muscle?",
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
        "From the arm, blood flows back to the heart. | A squeeze sends it to the lungs. | It picks up oxygen from the air we breathe. | Back to the heart for another push. | Then out to the arm, ready to deliver again.",
    ),
]
