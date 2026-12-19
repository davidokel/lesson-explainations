"""A prediction, a reason-specific response, then one unaided application."""

from dataclasses import dataclass
import re
from html import escape
from pathlib import Path


@dataclass(frozen=True)
class Challenge:
    question: str
    choices: list
    compare: str
    transfer: str
    reasoning: str
    replay: int
    illustration: str = ""

    def html(self, steps):
        from challenge_art import figures

        if (
            type(self.replay) != int
            or not 0 <= self.replay < len(steps)
            or steps[self.replay].get("stop") is not None
        ):
            raise ValueError("Replay a worked example")
        if (
            not isinstance(self.choices, (list, tuple))
            or len(self.choices) != 2
            or not all(
                isinstance(p, (list, tuple))
                and len(p) == 2
                and all(isinstance(v, str) for v in p)
                for p in self.choices
            )
            or any(
                len({p[i].strip().casefold() for p in self.choices}) != 2
                for i in (0, 1)
            )
        ):
            raise ValueError("Write two distinct predictions with individual feedback")
        if not all(
            isinstance(x, str) and x.strip()
            for x in [
                self.question,
                self.compare,
                self.transfer,
                self.reasoning,
                *[v for pair in self.choices for v in pair],
            ]
        ):
            raise ValueError("Complete the challenge and feedback")
        agree = re.compile(r"^(yes|exactly|right|correct)\b", re.I)
        if sum(bool(agree.match(r.strip())) for _, r in self.choices) != 1:
            raise ValueError(
                "Open exactly one response with Yes, Exactly, Right or Correct:"
                " the player lets a wrong first pick try again"
            )
        art = figures[self.illustration]() if self.illustration else ""
        choices = ""
        for i, (prediction, response) in enumerate(self.choices):
            choices += f'<button type="button" class="pick" aria-pressed="false" data-pick="{i}">{escape(prediction)}</button><p hidden data-feedback="{i}">{escape(response)}</p>'
        return f"""<section class="challenge" aria-labelledby="case-title">
<small>AFTER WATCHING</small><h2 id="case-title">Try a new case</h2>
{art}<p class="question">{escape(self.question)}</p>
<p>Give a reason aloud, then choose.</p>
<div class="options">{choices}</div>
<div class="result" hidden><p role="status"></p><p>{escape(self.compare)}</p>
<button type="button" class="revisit" data-revisit="{self.replay}">Watch the example again</button>
<h3>Now try without choices</h3><p>{escape(self.transfer)}</p>
<details><summary>Check my explanation</summary><p>{escape(self.reasoning)}</p></details>
<button type="button" class="restart">Try again</button></div></section>"""


def assets():
    return (Path(__file__).parent / "docs" / "challenge.css").read_text(), (
        Path(__file__).parent / "docs" / "challenge.js"
    ).read_text()
