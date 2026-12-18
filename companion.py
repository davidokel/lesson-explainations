"""Delivery formats derived from the same measured timeline."""

import html
import textwrap


def timestamp(t):
    seconds, ms = divmod(round(t * 1000), 1000)
    minutes, seconds = divmod(seconds, 60)
    return f"{minutes // 60:02d}:{minutes % 60:02d}:{seconds:02d}.{ms:03d}"


def captions(steps):
    result = ["WEBVTT", ""]
    for step in steps:
        for start, end, line in step.get("phrases", []):
            rows = textwrap.wrap(line, 38)
            chunks = ["\n".join(rows[i : i + 2]) for i in range(0, len(rows), 2)]
            weight = sum(map(len, chunks))
            t = start
            for chunk in chunks:
                stop = t + (end - start) * len(chunk) / weight
                result.extend(
                    [f"{timestamp(t)} --> {timestamp(stop)}", html.escape(chunk), ""]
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
