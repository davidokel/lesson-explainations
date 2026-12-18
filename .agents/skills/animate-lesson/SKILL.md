---
name: animate-lesson
description: Produce and review a narrated animation and player for a family lesson. Use after plan-lesson, including when a parent only asks for understanding.
---

# One coordinator, focused specialists and an independent review

Use the parent brief. Search `python story.py ACTION` before writing code.
Prefer a short lessons/personal_topic.json using existing recipes. See
kit/README.md for fields, build and promotion. Python modules exporting
SCENES and PRACTICE remain available for original compositions. Keep one
script and the same timing source. Default to local tools.

For complex projects divide new components and specific research questions
into anonymous cards with `python factory.py split PATH`. Add an education
card only for a hard misconception. Check `python factory.py join out/NAME-jobs`
before integrating, then inspect the evidence and run tests. Where permitted,
use fresh agents in parallel for independent cards. Only the coordinator
loads the full brief. Integrate only after tests, a visual check and a second
use case. Keep the final critic independent. No recursive delegation.

## Direct the hard shot first

Read DIRECTION.md. Write the final unfamiliar challenge and acceptable reasoning first. Prototype one hard transition before a full render. Keep each specialist focused on its acceptance check. Reuse verified extracts and cached pure shots. Never load FACTORY-PLAN.md in routine production.

Sketch the key transformation at phone size. Can someone see why it happens
with the sound off? Establish a real setting, change perspective to expose
the mechanism, then return to the original puzzle. Compare the key shots
with assets/benchmarks.jpg (sealed can and tomato). A row of arrows alone
rarely explains a process. For humanities, animate a map, timeline, source
comparison or evidence in a sentence. Hold details still for inspection.

Use visuals.py for camera, map routes, timelines, graphs, moving terms,
molecules and wheels. Choose the clearest renderer per shot. See effects.py for paths, depth and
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

Separate important phrases with a literal ` | ` and use stage.beat(1, fallback)
to start an action with the second phrase. Use DRAWING_INPUTS and unique
visual_key values as documented in README for reusable shots.

Give viewer questions think=3, 4 or 5 seconds and hint="..." without leaking
the answer. Keep them legible through the shrinking timer. The following
shot explains the reasoning. Check speech against movement after synthesis.
Use stable end frames, 1280×720, large labels, redundant shape cues and a
clear bottom 80 px. Do not rely on sound or colour alone for key facts.

## Produce and check

Use Python 3.10+, Pillow and FFmpeg. For English use the README voice setup
once, then run `python render.py personal_topic`.
The local cache reuses unchanged lines. If speech fails, adapt for reading,
use --silent and disclose. Never send text or incur API charges without
explicit authorisation. Run the tests and verify facts, units
and answers. Open the player and test playback, hints, replay and answers.

## Mandatory adversarial review before delivery

Every new lesson or substantive revision requires at least one critical pass
on the rendered MP4. Use one independent agent with fresh context when
available and authorised. Prefer a capable low-cost reviewer only when
model selection is permitted. Otherwise use the default reviewer. If
delegation is unavailable, do a separate self-review and disclose it.
Use `python factory.py review out/NAME.mp4 "anonymous goal" "course source"`
and send only the resulting card to the reviewer with no inherited history. No nested reviews. Ask for up to four prioritised timestamped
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
rewrites. Check the printable guide and record findings locally. Record known
agent calls and revision rounds in build.json. Leave unknown costs null. Disclose remaining limits
and never claim listening, independent review or learning gains without evidence.

Resolve checks.txt first. Include "flags" and the disposition in notes when
warnings remain. Use npm ci and Chromium for the phone player check. After resolving blockers, run `python release.py out/NAME.mp4 --reviewer independent --notes "0:00 actual correction, checks, flag disposition and limits"`
using the actual file and evidence. Choose self for a self-review. This
checks the pack and records the reviewed version privately. Rebuilds need
fresh evidence. Keep all private outputs outside docs/. Prefer one combined
fix pass and smaller local previews over re-reading long exports.

Give the learner two or three targeted replay options with a module-level
COACHING list of (difficulty, zero-based demonstration index, fresh task).
Use the missed concept, never a judgement about the child. Check each link
goes to the correct explanation. See coaching.py. Prioritise a sustained
3D shot where it makes the mechanism clearer. Inspect actual frames and
give the review agent only level, goal, output paths and unstable timestamps.

Release tests the local player automatically. For explicitly approved public
demos use publish_demo.py after independent review. Keep private work local.
If local Codex JSONL usage is available, use meter.py as documented in README.

Test both paths through the after-viewing challenge. A replay must start on
the actual worked explanation and finish back at the question. Check the
pause prompt fits beside its visual at phone size. Keep the spoken question
short enough to reread. Check that tomorrow's task still needs recall.
