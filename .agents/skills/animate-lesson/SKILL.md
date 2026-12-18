---
name: animate-lesson
description: Produce and review a narrated animation and player for a family lesson. Use after plan-lesson, including when a parent only asks for understanding.
---

# One creator, one focused review

Use the parent check-in and brief from plan-lesson. Keep one working script
in a trusted lessons/personal_topic.py module exporting SCENES. Reuse it for
speech, timing and review. Avoid long transcripts in chat and repeated tool
logs. Read selected functions only. Use local tools unless authorised otherwise.

## Direct the hard shot first

Sketch the key transformation at phone size. Can someone see why it happens
with the sound off? Establish a real setting, change perspective to expose
the mechanism, then return to the original puzzle. Compare the key shots
with assets/benchmarks.jpg (sealed can and tomato). A row of arrows alone
rarely explains a process. For humanities, animate a map, timeline, source
comparison or evidence in a sentence. Hold details still for inspection.

Choose the clearest renderer per shot. See effects.py for paths, depth and
cutaways, media.py for clips, lessons/sunlight.py for scale changes. Consult
only the needed section of TOOLS.md for Three.js, Manim, SVG, GSAP, Remotion
or another medium. For linked physics and graphs try engines/bounce.js. Use 3D where space matters. Preserve quantities, contrast,
direction and scale cues. No irrelevant motion during thinking time.

## Direct the voices

Use dialogue.turn(title, paint, text, learner=True) for the curious second
voice and omit learner for the teacher. Default to two voices. Let the learner
raise a plausible doubt, question a hard transition and explain the result
in their own words. Match age and tone. Avoid filler, forced banter and
answer spoilers. Honour single-voice or silent requests. Use verified voices
for other languages. Mark option names [[A]] and [[B]]. See README for per-turn speed,
PRONUNCIATIONS and --recordings for local alternatives.

Give viewer questions think=3, 4 or 5 seconds and hint="..." without leaking
the answer. Keep them legible through the shrinking timer. The following
shot explains the reasoning. Check speech against movement after synthesis.
Use stable end frames, 1280×720, large labels, redundant shape cues and a
clear bottom 80 px. Do not rely on sound or colour alone for key facts.

## Produce and check

Use Python 3.10+, Pillow and FFmpeg. For English use the README voice setup
once, then run `python render.py personal_topic --voice out/models`.
The local cache reuses unchanged lines. If speech fails, adapt for reading,
render without --voice and disclose. Run the tests and verify facts, units
and answers. Open the player and test playback, hints, replay and answers.

## Mandatory adversarial review before delivery

Every new lesson or substantive revision requires at least one critical pass
on the rendered MP4. Use one independent agent with fresh context when
available and authorised. Otherwise do a separate self-review and disclose it.
Give only anonymised level, goal, reference and paths to the movie and its
-review folder. No nested reviews. Ask for up to four prioritised timestamped
findings with learner impact and fixes, under 180 words. Include all blockers.
Apply the nine checks in QUALITY.md. Cover a pupil, teacher and animator's
perspectives in that single pass. No automatic score or repeated polishing
to chase a number.

Inspect page images and checks.txt first. Sample actual motion at the hardest
cut, a countdown and the new application. Consult script.txt for timing.
Try a likely wrong answer before feedback. Check accuracy, readability,
voice changes, pronunciation when audible, misleading or static visuals,
early reveals and quiet countdowns. For suspect questions use review.py on
the MP4. Automated checks cannot replace judgement.

Fix material problems together. Re-render and verify affected cuts and their
neighbours. Reopen review only for unresolved blockers or substantial
rewrites. Keep findings and verification in out/. Disclose remaining limits
and never claim listening, independent review or learning gains without evidence.
