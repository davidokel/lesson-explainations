"""Sample the actual timed painters. Record geometry, never student responses."""

from PIL import Image, ImageDraw

from motion import Stage


def inspect_frame(scene, t, shown=None):
    """Flags for one frame. Pass a list as shown to collect the on-screen words."""
    stage = Stage(scene.background)
    boxes, flags = [], set()

    class Probe(ImageDraw.ImageDraw):
        def text(self, xy, text, *args, **kw):
            result = super().text(xy, text, *args, **kw)
            if shown is not None and text.strip():
                shown.append(text)
            if not text.strip() or "\n" in text:
                return result
            font = kw.get("font", args[1] if len(args) > 1 else None)
            box = self.textbbox(
                xy,
                text,
                font=font,
                anchor=kw.get("anchor"),
                stroke_width=kw.get("stroke_width", 0),
            )
            l, u, r, b = box
            if l < 0 or r > 1280 or u < 0 or b > 720:
                flags.add("clipped text")
            if (
                scene.pause
                and t >= scene.seconds - scene.pause
                and b > 632
                and l < 1062
                and r > 218
            ):
                flags.add("timer covers text")
            if font and getattr(font, "size", 100) < 28:
                flags.add("small phone text")
            for other, (x, y, z, w) in boxes:
                if (
                    other != text
                    and min(z, r) - max(l, x) > 4
                    and min(w, b) - max(u, y) > 4
                ):
                    flags.add("check overlapping text")
            boxes.append((text, box))
            return result

    # Measure text at stage scale on a scratch image; the real frame is unaffected.
    stage.d = Probe(Image.new("RGB", (1280, 720)))
    stage.phrases = scene.phrases
    if not scene.full_bleed:
        stage.text(640, 88, scene.title, 62)
    scene.paint(stage, t)
    return flags


STOP = set(
    "about above after again also another because before being below between both "
    "could does doing down each every from have here into just more most much only "
    "other over same some such than that their them then there these they this "
    "those through under very want were what when where which while will with "
    "would your yours yes not now let's look".split()
)


def _words(text):
    import re

    from dialogue import plain

    return re.findall(r"[a-z][a-z']+", plain(text).lower().replace("[[", "").replace("]]", ""))


def leaks(question, answer, shown, heard=""):
    """Answer words on screen while the child is still thinking.

    The answer's first spoken beat is what the child should work out. A new
    content word from it (one the lesson has not yet said), alone or in a
    two-word phrase, appearing on screen during the think time gives the
    answer away: a title like "Inland, not at the trench" or a label."""
    first = answer.narration.split(" | ")[0]
    said = set(_words(question.narration + " " + heard))
    words = [w for w in _words(first)]
    content = {w for w in words if len(w) >= 4 and w not in STOP}
    pairs = {f"{a} {b}" for a, b in zip(words, words[1:]) if {a, b} & (content - said)}
    screen = " ".join(" ".join(_words(t)) for t in shown)
    # Three answer words in a row on screen quote the answer, even when the
    # question named both options ("At the trench, or further inland?").
    quotes = {" ".join(words[k : k + 3]) for k in range(len(words) - 2)}
    found = sorted(
        {w for w in content - said if f" {w} " in f" {screen} "}
        | {p for p in pairs if f" {p} " in f" {screen} "}
        | {q for q in quotes if f" {q} " in f" {screen} "}
    )
    return found


def scan(scenes):
    warnings = []
    for i, s in enumerate(scenes[:-1], 1):
        if not s.pause:
            continue
        shown = []
        for t in (s.seconds - s.pause * 0.6, s.seconds - 0.05):
            inspect_frame(s, t, shown)
        heard = " ".join(x.narration for x in scenes[: i - 1])
        found = leaks(s, scenes[i], shown, heard)
        if found:
            warnings.append(
                f"{i} answer on screen before the answer: {', '.join(found)}"
            )
    for i, s in enumerate(scenes, 1):
        active = s.seconds - s.pause
        times = {0, active * 0.25, active * 0.5, active * 0.85, s.seconds - 0.04}
        times.update(a for a, _, _ in s.phrases if 0 <= a < s.seconds)
        seen = set()
        for t in sorted(times):
            issues = inspect_frame(s, t)
            warnings.extend(
                f"{i} at +{t:.1f}s {issue}" for issue in sorted(issues - seen)
            )
            seen.update(issues)
    return warnings
