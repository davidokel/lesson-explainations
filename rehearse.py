"""Rehearse a lesson with stand-in viewers before the expensive render. No model calls.

Three independent tests, each a card for a fresh agent with no other context:

learner  Before rendering. A stand-in child with the stated starting skill and
         misconception meets the script one segment at a time and answers each
         question using only what has been said and shown so far.
listen   Before rendering. The narration alone, as heard with eyes elsewhere.
         Does each key idea survive without the picture? Automatic flags list
         lines that only point at the screen and screen words never spoken.
muted    After rendering. Frames from the actual MP4 with no sound or script.
         Can a stranger say what is being taught and what causes what?

The coordinator compares each answer with the private goal. The stand-ins never
see the goal, the parent's words or each other's results.
"""

import importlib
import json
import re
import subprocess
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw

SCREEN_FIELDS = ("heading", "caption", "text", "note", "label", "items", "lines")
POINTING = re.compile(
    r"\b(look at (this|that|these|those|here)|see (this|that|here)|"
    r"this one|that one|over here|right here|like this|watch this)\b",
    re.I,
)
# Common words that need not be spoken to be understood.
COMMON = set(
    "about after again also because before being between could every first from have"
    " into just like more most never only other over same some still than that their"
    " them then there these they this those through under until very what when where"
    " which while will with would your".split()
)


def load(name):
    """The same lesson render.py builds: lessons/NAME.json or lessons/NAME.py."""
    path = Path("lessons") / (name + ".json")
    if path.is_file():
        from story import load as compile_json

        raw = json.loads(path.read_text())
        return compile_json(path), raw["shots"]
    return importlib.import_module("lessons." + name), None


def spoken(text):
    from dialogue import plain

    text = plain(text)
    return re.sub(r"\[\[([A-Z])\]\]", r"\1", text).replace(" | ", " ").strip()


def screen_words(shot):
    found = []
    for field in SCREEN_FIELDS:
        value = shot.get(field)
        if isinstance(value, str):
            found.append(value)
        elif isinstance(value, list):
            found += [v for v in value if isinstance(v, str)]
    return found


def script(module, raw=None):
    rows = []
    for i, scene in enumerate(module.SCENES):
        screen = screen_words(raw[i]) if raw else []
        rows.append(
            {
                "shot": i + 1,
                "who": "Learner" if scene.speaker == "am_fenrir" else "Teacher",
                "title": scene.title,
                "screen": [scene.title] + [s for s in screen if s != scene.title],
                "words": spoken(scene.narration),
                "question": bool(scene.pause),
                "hint": scene.hint.partition(" || ")[0],
            }
        )
    return rows


def _line(row, with_screen=True):
    screen = " / ".join(row["screen"])
    shown = f"[On screen: {screen}]\n" if with_screen and screen else ""
    return f"{shown}{row['who']}: {row['words']}"


LEARNER_BRIEF = """You are standing in for a real child so a lesson can be fixed before it is filmed.
Stage: {age}. What they can already do: {start}
What they currently believe: {mistake}
Become that child completely. Know only what they know plus what this lesson has said and shown so far.
You cannot see the pictures, only the on-screen words in brackets. Where words alone leave a gap,
say whether a picture could plausibly fill it.

You will receive the lesson in parts. Each part ends at a question. Answer it the way this child
honestly would, before the next part arrives, then step outside the role and report in under 90 words:
1. Your answer in the child's words, and how sure the child feels.
2. The exact phrase where the child would get lost, or "none".
3. Any word used before it was explained, any clue that gives the answer away
   without the reasoning, or a way to answer correctly by guessing.
Be the child the lesson must work for, not a model student. A lesson that only works for a
confident child has failed. Do not edit files, delegate or look anything up.
"""


def learner(name, start, mistake, folder=None):
    """One card per question, in order. Send them one at a time to the same fresh agent."""
    if not start.strip() or not mistake.strip():
        raise ValueError("Give the starting skill and the misconception, anonymously")
    if len(start + mistake) > 500:
        raise ValueError("Keep the stand-in brief short")
    module, raw = load(name)
    rows = script(module, raw)
    if not any(r["question"] for r in rows):
        raise ValueError("No questions to rehearse. Check the lesson design.")
    folder = Path(folder or Path("out") / (name + "-rehearsal"))
    folder.mkdir(parents=True, exist_ok=True)
    cards, part = [], []
    for row in rows:
        part.append(_line(row))
        if row["question"]:
            number = len(cards) + 1
            head = (
                LEARNER_BRIEF.format(age=getattr(module, "AGE", None) or "see the vocabulary", start=start, mistake=mistake)
                if number == 1
                else ""
            )
            text = (
                f"{head}\nPart {number}. The lesson continues.\n\n"
                + "\n".join(part)
                + f"\n\nQUESTION {number}. The screen now waits for an answer. "
                "Answer as the child, then report."
            )
            path = folder / f"learner-{number}.txt"
            path.write_text(text.strip() + "\n")
            cards.append(path)
            part = []
    practice = getattr(module, "PRACTICE", None)
    if practice:
        ending = "\n".join(part)
        questions = "\n".join(f"- {q}" for q, _ in practice.tomorrow)
        path = folder / "learner-tomorrow.txt"
        path.write_text(
            f"Final part.\n\n{ending}\n\nIt is now the next day. Without looking back, "
            f"answer as the child would:\n{questions}\n\nThen report: which answers the "
            "child would get right for the right reason, which they would guess, and "
            "the one idea most likely to have faded overnight. Under 120 words.\n"
        )
        cards.append(path)
    return cards


def flags(rows):
    """Cheap pointers for the listen test. Judgement decides whether each matters."""
    found = []
    spoken_words = " ".join(r["words"] for r in rows).lower()
    for row in rows:
        if POINTING.search(row["words"]):
            found.append(
                f"Shot {row['shot']}: points at the screen ('{POINTING.search(row['words'])[0]}'). "
                "Is the idea also said aloud?"
            )
        for text in row["screen"][1:]:
            missing = [
                w
                for w in re.findall(r"[A-Za-zÀ-ÿ'’]{6,}", text)
                if w.lower() not in COMMON and w.lower() not in spoken_words
            ]
            if missing:
                found.append(
                    f"Shot {row['shot']}: on screen only: {', '.join(missing[:4])}"
                )
    return found


def listen(name, folder=None):
    module, raw = load(name)
    rows = script(module, raw)
    folder = Path(folder or Path("out") / (name + "-rehearsal"))
    folder.mkdir(parents=True, exist_ok=True)
    found = flags(rows)
    transcript = "\n".join(_line(r, with_screen=False) for r in rows)
    path = folder / "listen.txt"
    path.write_text(
        f"""This is the complete narration of a short lesson for stage {getattr(module, "AGE", None) or "unstated"}, as a child
hears it while glancing away from the screen. You cannot see the pictures.

{transcript}

Report in under 150 words:
1. In two sentences, the idea this lesson teaches and the reason it is true.
2. Each moment where the meaning depends on seeing the screen and a missing spoken
   phrase would fix it. Quote the line and suggest the words.
3. Anything said that would confuse a child of this stage who heard it only once.
Be exact and demanding: the narration should teach the idea on its own while the pictures
make it vivid. Do not edit files, delegate or look anything up.
"""
    )
    (folder / "listen-flags.txt").write_text("\n".join(found) + "\n")
    return path, found


def _frame(video, t):
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.2f}", "-i", str(video),
         "-frames:v", "1", "-vf", "scale=390:219", "-f", "image2pipe",
         "-c:v", "png", "-"]
    )
    return Image.open(BytesIO(data)).convert("RGB")


def moments(steps, limit=8):
    """Two frames per explanation shot (after the change starts, and its settled end)."""
    teaching = [s for s in steps if s["stop"] is None]
    if len(teaching) > limit:
        pick = [round(i * (len(teaching) - 1) / (limit - 1)) for i in range(limit)]
        teaching = [teaching[i] for i in pick]
    return [
        (s["start"] + 0.4 * (s["end"] - s["start"]), s["end"] - 0.15)
        for s in teaching
    ]


def muted(video, folder=None, at=()):
    """A sound-off contact sheet from the actual export, and its card."""
    video = Path(video)
    page = video.with_suffix(".html").read_text()
    steps = json.loads(re.search(r"^const steps=(.*);$", page, re.MULTILINE)[1])
    pairs = [(t, t + 1.5) for t in at] if at else moments(steps)
    folder = Path(folder or Path("out") / (video.stem + "-rehearsal"))
    folder.mkdir(parents=True, exist_ok=True)
    sheet = Image.new("RGB", (390 * 2 + 12, 236 * len(pairs)), "white")
    d = ImageDraw.Draw(sheet)
    for row, pair in enumerate(pairs):
        for col, t in enumerate(pair):
            sheet.paste(_frame(video, t), (col * 402, row * 236))
        d.text((6, row * 236 + 221), f"Row {row + 1}: earlier -> later", "black")
    image = folder / "muted.jpg"
    sheet.save(image, quality=90)
    card = folder / "muted.txt"
    card.write_text(
        f"""Open {image}. It shows frames from a short lesson with the sound off, in order.
Each row is one shot: an earlier frame and the settled frame.
You have no script and no goal. Look harder than a casual viewer would.

Report in under 150 words:
1. In two sentences, what idea is being taught and what causes what.
2. For each row, what changed between the two frames, or "nothing visible".
3. Any frame where you cannot tell what you are looking at, where the movement or arrows
   could suggest the wrong cause, or where text is too small to read at phone size.
Do not edit files, delegate or look anything up.
"""
    )
    return card, image
