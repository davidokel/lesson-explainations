# Review the exported lesson

You are the last line of defence between this lesson and a child. Review it
as a sharp primary or secondary teacher, the pupil it was made for and a
demanding animation director, all in one pass. Assume something important is
wrong until the evidence says otherwise. A lesson that is merely fine has
failed: it should be clear enough that a child explains a fresh example
tomorrow. Report evidence and faults at timestamps, plus any check you could
not do. A number alone never approves a lesson.

## Look first, then judge

Inspect the page images and `checks.txt`. Then sample actual motion at the
hardest cut, a countdown and the transfer question, using `script.txt` for
timing. Try a likely wrong answer before reading the feedback. For a suspect
question, run `review.py` on the MP4. Automated checks never replace judgement.

| Perspective | Check | Evidence to seek |
|---|---|---|
| Teacher | Accuracy | Solve it yourself. Counts, causes and units survive the animation. The limits of simplified models are stated. Maps and places are accurate. |
| Teacher | Curriculum | An official source for the learner's actual cohort, level and outcome. |
| Teacher | Explanation | The example shows *why* the plausible mistake fails before any notation. No unearned jumps. |
| Pupil | Personalisation | The opening uses something already known. The final task targets the specific difficulty in a new setting. |
| Pupil | Questions | Try a wrong answer. No hint, label, highlight or countdown frame gives the answer away. No question needs a word taught only in its answer. Feedback explains the reasoning. |
| Pupil | Pacing | Time to look, hear, think and inspect. The timer starts after speech. Replay and extra time work. |
| Animator | Visual storytelling | With the sound off, a transformation shows its cause. One object stays trackable across a change of view. Compare with `assets/style/gallery.jpg` and `assets/benchmarks.jpg`. |
| Animator | Voice and timing | Two voices each have a purpose. Listen for pronunciation, interruptions, clipping and alignment where possible. |
| Animator | Phone access | Decoded frames at 390 px: contrast, glyphs and fadas, hint controls, download and playback. |

Also check that the age profile is consistent across video, cover, questions
and companion. There must be no patronising art, illegible essential labels or
leader lines pointing at the wrong place, and orientation must stay consistent
across cuts. There must be a transfer question, an example of partial
understanding and a specific next teaching action. Printed answers stay
separate, and no private details reach public assets.

## Blockers reviewers keep finding

Plan around these from the first draft. Each has caught a lesson more than once.
`preflight.py` and `audit.py` warn about the ones marked *checked*.

1. **The answer is on screen before the answer.** Labels, titles and captions
   name the answer during the think time (*checked*: answer words on screen
   before the reveal). Use neutral labels such as "A" and "B" or "?".
2. **The narration promises motion the picture never makes.** For example,
   "slide them back", "both sides pump" or "oxygen passes" over a still frame
   (*checked*: spoken motion verbs over unchanged frames). Start each move on
   its spoken phrase with `s.beat`, never on a scene-wide clock.
3. **Words and picture disagree.** For example, "blue molecules" drawn white,
   a count that jumps 3, 0, 1, or a gas drawn in water. Draw counts as the same
   objects moving, and keep every colour word true.
4. **A caveat is spoken but not shown.** "Only if the wholes are the same size"
   needs a tiny and a huge whole side by side, not two equal ones.
5. **A leader points near the thing, not at it.** Anchor a label on the object
   it names. Check close-ups and 3D shots at phone size.
6. **The transfer question mirrors the taught case.** For example, the same
   map, the same drawing or a relabelled copy. Change the setting, the numbers
   or the viewpoint, and hide whatever gave the first answer away. Prefer
   "point to it and explain" over an either/or a child can match by picture.
   When a case changes, update its player prompt (`cases.py`) and the parent
   guide in the same edit.
7. **No sense of scale or cause.** "Way above my head" or "the bell warns them"
   needs a person, a reach or a bell in the shot.
8. **The timeline blurs.** Give dates in the order events happened, and say
   when a thing first existed if the story spans centuries.
9. **The voice does not fit the speaker.** The learner voice speaks the
   learner's lines only.
10. **The player gives the answer too early.** The player now lets a wrong
    first pick try again. Write one response that opens with "Yes" or
    "Exactly", and make the practice use only what the video taught.

## What blocks delivery

Factual errors, misleading motion, exposed answers, unexplained leaps,
illegible essential information, materially age-inappropriate treatment and
broken playback. Fix these, then verify the affected sequences again.
Aesthetic refinements get one combined pass. Stop when the material issues are
resolved. If listening, independent review or device testing was unavailable,
say so.

## After delivery

Ask the learner to explain a different example tomorrow, and use their actual
reasoning to decide whether to reteach or extend.
