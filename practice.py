"""Small, lesson-authored retrieval activities. No tracking or remote calls."""

from dataclasses import dataclass
from html import escape
from urllib.parse import urlparse


@dataclass(frozen=True)
class Practice:
    goal: str
    course: str
    url: str
    tomorrow: tuple
    next_week: tuple
    mistake: str
    retry: str
    model_answer: str
    partial: str = ""
    challenge: dict | None = None

    def __post_init__(self):
        if not all(
            s.strip()
            for s in (
                self.goal,
                self.course,
                self.mistake,
                self.retry,
                self.model_answer,
            )
        ):
            raise ValueError("Provide the goal, source, common mistake and follow-up")
        if self.url and (
            urlparse(self.url).scheme != "https" or not urlparse(self.url).hostname
        ):
            raise ValueError("Use an HTTPS course reference")
        # A few questions that check the one idea, not a worksheet for the topic.
        if not 1 <= len(self.tomorrow) <= 3 or len(self.next_week) > 3:
            raise ValueError("Ask one to three questions for tomorrow and at most three for next week")
        for q, a in (*self.tomorrow, *self.next_week):
            if not q.strip() or not a.strip():
                raise ValueError("Give every question a reasoned answer")

    def html(self):
        sections = []
        for title, items in (
            ("Tomorrow", self.tomorrow),
            ("Next week", self.next_week),
        ):
            if not items:
                continue
            cards = "".join(
                f"<li>{escape(q)}<details><summary>Check the reasoning</summary><p>{escape(a)}</p></details></li>"
                for q, a in items
            )
            sections.append(f"<section><h3>{title}</h3><ol>{cards}</ol></section>")
        ref = escape(self.course)
        if self.url:
            ref = f'<a href="{escape(self.url)}" rel="noreferrer">{ref}</a>'
        partial = (
            f"<h3>Almost there</h3><p>{escape(self.partial)}</p>"
            if self.partial
            else ""
        )
        return f"""<article id="practice"><small>AFTER THE LESSON</small>
<h2>Can you explain it without notes?</h2>
<p>{escape(self.goal)}</p><p>Try each question aloud before opening the answer.</p>
<div class="days">{"".join(sections)}</div>
<details class="adult"><summary>Parent guide</summary>
<h3>A good explanation</h3><p>{escape(self.model_answer)}</p>
{partial}<h3>Listen for this mistake</h3><p>{escape(self.mistake)}</p>
<h3>If they get stuck, ask</h3><p>{escape(self.retry)}</p></details>
<p>{ref}</p>
<button onclick="window.print()">Print practice &amp; answers</button></article>"""
