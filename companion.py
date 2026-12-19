"""Delivery formats derived from the same measured timeline."""

import html
import textwrap


def timestamp(t):
    seconds, ms = divmod(round(t * 1000), 1000)
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes // 60:02d}:{minutes % 60:02d}:{seconds:02d}.{ms:03d}"


def groups(line):
    """Prefer a sentence boundary over an orphan in the last subtitle."""
    words = line.split()
    while words:
        text = " ".join(words)
        rows = textwrap.wrap(text, 38)
        if len(rows) <= 2:
            yield "\n".join(rows)
            return
        options = []
        for i in range(1, min(len(words), 40)):
            left = " ".join(words[:i])
            block = textwrap.wrap(left, 38)
            if len(block) > 2:
                break
            remaining = len(text) - len(left) - 1
            cost = abs(len(left) - min(64, len(text) / 2))
            if words[i - 1].endswith((".", "?", "!")):
                cost -= 16
            if min(remaining, len(left)) < 18:
                cost += 100
            options.append((cost, i, "\n".join(block)))
        if not options:
            yield from ("\n".join(rows[i : i + 2]) for i in range(0, len(rows), 2))
            return
        _, i, chunk = min(options)
        yield chunk
        words = words[i:]


def captions(steps):
    result = ["WEBVTT", ""]
    for step in steps:
        for start, end, line in step.get("phrases", []):
            chunks = list(groups(line))
            weight = sum(map(len, chunks))
            t = start
            for chunk in chunks:
                stop = t + (end - start) * len(chunk) / weight
                result.extend(
                    [f"{timestamp(t)} --> {timestamp(stop)}", html.escape(chunk, quote=False), ""]
                )
                t = stop
    return "\n".join(result)


def transcript(steps):
    lines = []
    for step in steps:
        text = " ".join(p[2] for p in step.get("phrases", []))
        if text:
            lines.append(
                f"<p><b>{html.escape(step['speaker'])}</b> {html.escape(text)}</p>"
            )
    if not lines:
        return ""
    return (
        '<details class="transcript"><summary>Read the transcript</summary>'
        + "".join(lines)
        + "</details>"
    )


def printable(practice):
    if not practice:
        return ""
    groups = (("Tomorrow", practice.tomorrow), ("Next week", practice.next_week))
    return (
        '<div class="answerkey"><h2>Answer guide</h2>'
        + "".join(
            "<h3>"
            + label
            + "</h3><ol>"
            + "".join("<li>" + html.escape(a) + "</li>" for _, a in items)
            + "</ol>"
            for label, items in groups
        )
        + "</div>"
    )
