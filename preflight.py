"""Sample the actual timed painters. Record geometry, never student responses."""

from PIL import Image, ImageDraw

from motion import Stage


def inspect_frame(scene, t):
    stage = Stage(scene.background)
    boxes, flags = [], set()

    class Probe(ImageDraw.ImageDraw):
        def text(self, xy, text, *args, **kw):
            result = super().text(xy, text, *args, **kw)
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


def scan(scenes):
    warnings = []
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
