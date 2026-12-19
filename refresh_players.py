"""Refresh approved public teaching aids from measured timings. No media synthesis."""

import json
import re
from importlib import import_module
from pathlib import Path

from cases import challenge_for, enrich
from coaching import DEMOS, panel
from companion import printable
from lessons import particle_practice
from library import PUBLIC, build
from player import write_timed


def refresh(root):
    for name in PUBLIC:
        movie = root / (name + ".mp4")
        if name == "lesson":
            steps = particle_practice.steps(root / "captions.vtt")
            practice = particle_practice.PRACTICE
            support = ""
        else:
            html = movie.with_suffix(".html").read_text()
            steps = json.loads(re.search(r"const steps=(.*);", html)[1])
            practice = None
            if name in ("fractions", "diffusion", "sunlight"):
                practice = import_module("lessons." + name + "_practice").PRACTICE
            elif name in ("heart", "ridge"):
                practice = import_module("lessons." + name).PRACTICE
            else:
                content = re.search(
                    '<article id="practice">.*?</article>', html, re.DOTALL
                )[0]
            support = re.search(
                '<section class="coaching">.*?</section>', html, re.DOTALL
            )
            support = support[0] if support else ""
        if name == "volcanoes" and 'class="answerkey"' not in content:
            answers = re.findall(
                r"<summary>Check the reasoning</summary><p>(.*?)</p>", content
            )
            if len(answers) != 6:
                raise ValueError("Check the six archived answers")
            guide = '<div class="answerkey"><h2>Answer guide</h2>'
            for label, items in (("Tomorrow", answers[:3]), ("Next week", answers[3:])):
                guide += (
                    f"<h3>{label}</h3><ol>"
                    + "".join(f"<li>{a}</li>" for a in items)
                    + "</ol>"
                )
            content = content.replace(
                '<details class="adult"', guide + '</div><details class="adult"'
            )
        enrich(name, steps)
        if name in DEMOS:
            support = panel(DEMOS[name], steps)
        if practice:
            content = practice.html().replace(
                '<details class="adult"', printable(practice) + '<details class="adult"'
            )
        age = {"fractions": "middle", "clues": "middle", "heart": "senior"}.get(
            name, "junior"
        )
        write_timed(movie, steps, age, support, content, challenge_for(name))
    build(root)


if __name__ == "__main__":
    refresh(Path("docs"))
