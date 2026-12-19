---
name: animate-lesson
description: Produce, rehearse and review a narrated animation and player for a family lesson. Use after plan-lesson, including when a parent only asks for understanding.
---

# Make the picture do the explaining

The standard: a child watching with the sound off can see *why* it happens, and
a child listening with eyes elsewhere can hear why. Every shot either moves the
reasoning forward or gives time to think. Hold each shot to the bar of the best
science and history explainers you have seen, then ask what would make it
clearer still for this one child. Ambition here means clarity, honesty and
craft, not more effects or a longer film.

## 1. Direct the hardest shot first

Read [DIRECTION.md](../../../DIRECTION.md) for this age and subject. Study
[the style gallery](../../../assets/style/gallery.jpg): eight frames in two
house styles, lit 3D and rich flat illustration (the monastery and membrane),
each beside the failure it avoids. Match or beat it. Where space, scale or a
real setting matters, give the central mechanism a lit 3D shot (Sculta for hard
surfaces, always with `engines/kit/lighting.js`); for places, history and cells
the illustrated style is often clearer. Every 2D frame is drawn at twice the
size and reduced, and shared panels, badges and dots are lit, not outlined:
build new art from [kit/look.py](../../../kit/look.py) (glossy spheres, glass
tanks, floating cards, pills, soft shadows, lit backdrops) and never a heavy
black outline. Films render at full HD; give anything molten, glowing or
emissive `bloom` from the lighting kit. Spend the effort there first. Give key
lines a `{mood}` tag (README, Two voices) so the voice rises with the story.

- Write the final unfamiliar question and its acceptable reasoning before any
  other shot.
- Sketch the key transformation at phone size. Establish a real setting, change
  perspective to expose the mechanism, then return to the original puzzle.
  Track one object across every change of view.
- Prototype that one transition before a full render, and compare it with
  `assets/benchmarks.jpg`. A row of arrows alone rarely explains a process.
  For humanities, animate a map, timeline, source comparison or evidence in a
  sentence. For any place in Ireland or Europe, use the `ireland` recipe: its
  outlines and places are accurate and tested. Never draw Ireland by hand.
- Hold details still for inspection. No decorative motion during thinking time.

*Why:* the hardest shot decides whether the lesson works. Finding out it fails
after a full render wastes the most effort of anything in this pipeline.

## 2. Build from the kit

Search `python story.py ACTION`. Prefer a short `lessons/personal_topic.json`
built from existing recipes (fields, build and promotion are in
[kit/README.md](../../../kit/README.md)). Use a Python module exporting SCENES and
PRACTICE for an original composition. Keep one script and one timing source.

Choose the clearest renderer for each shot: `visuals.py` for camera, routes,
timelines, graphs, moving terms, molecules and wheels; `effects.py` for paths,
depth and cutaways; `media.py` for clips; `lessons/sunlight.py` for changes of
scale; `engines/bounce.js` for linked physics and graphs; 3D wherever space
matters. Read only the needed section of [TOOLS.md](../../../TOOLS.md). Keep
quantities, contrast, direction and scale cues true across every cut.

For a complex lesson, split new components and disputed facts into anonymous
cards with `python factory.py split PATH` and check returns with
`python factory.py join out/NAME-jobs`. Where authorised, run independent cards
in parallel with fresh agents. Integrate only after tests, a visual check and a
second use case. No recursive delegation.

## 3. Direct the voices

Use `dialogue.turn(title, paint, text, learner=True)` for the curious second
voice; omit `learner` for the teacher. Default to two voices. The learner raises
a plausible doubt, questions the hardest step and finally explains the result
in their own words. Match age and tone. No filler, forced banter or spoiled
answers. Honour single-voice or silent requests, and use verified voices for
other languages. Mark option names `[[A]]` and `[[B]]`.

Separate important phrases with a literal ` | ` and start actions on them with
`stage.beat(1, fallback)`. At most two shots are questions. They get `think=3`,
`4` or `5` seconds and a hint that does not leak the answer, and the next shot
explains the reasoning. Every other question in the script is asked and
answered aloud, without a pause.
Every motion verb you speak ("slides", "pumps", "passes") must move something
on screen during that phrase. `audit.py` warns when the frames stay still.
`preflight.py` warns when answer words are visible before the answer. Treat
both warnings as blockers, not style notes. A character who speaks on screen
moves their mouth with `look.mouth(..., s.mouth(t))`, never on a timer, and
only while their own voice is playing.
Use stable end frames, 1280×720, large labels, redundant shape cues and a
clear bottom 80 px. Never carry a key fact by sound or colour alone. Per-turn
speed, PRONUNCIATIONS, DRAWING_INPUTS, `visual_key` and `--recordings` are in
the README.

## 4. Rehearse before rendering

Run `python story.py --check lessons/personal_topic.json --sheet` and inspect the
board. Then put the script in front of stand-in viewers. They are cheap, and
they catch what the author can no longer see.

- `python factory.py learner personal_topic "starting skill" "misconception"`
  writes one card per question. Send them **in order to one fresh agent, one
  message at a time**, so it never sees an explanation before answering. The
  last card asks tomorrow's questions.
- `python factory.py listen personal_topic` writes a narration-only card and
  automatic flags for lines that only point at the screen, and for screen words
  that are never spoken.

Fix every place where the stand-in child gets lost, guesses correctly for the
wrong reason, or meets a word before it was taught. If delegation is not
available, do the rehearsal yourself, strictly in order, and say so.

## 5. Render and check

Use Python 3.10+, Pillow and FFmpeg. Set up English voices once (README), then
`python render.py personal_topic`. The cache reuses unchanged lines and shots.
If speech fails, adapt for reading, use `--silent` and say so. Never send text
to a service or incur charges without explicit authorisation.

Run the tests. Verify facts, units and answers yourself. Open the player and
test playback, hints, replay and answers. Then run
`python factory.py muted out/NAME.mp4` and give the contact sheet to a fresh
agent. If its account of what causes what differs from your goal, the pictures
are not doing their job: fix them before review.

## 6. One independent review, then release

Every new lesson or substantive revision gets at least one critical pass on the
rendered MP4. Run `python factory.py review out/NAME.mp4 "anonymous goal" "course source"`
and send only that card to one fresh agent with no inherited history. If
delegation is unavailable, do a separate self-review and say so. No nested
reviews and no polishing to chase a score.

The reviewer applies [QUALITY.md](../../../QUALITY.md) as pupil, teacher and
animator in one pass, and returns up to four prioritised, timestamped findings
plus every blocker. Fix material problems together in one pass, re-render, and
check the changed cuts and their neighbours. Reopen review only for unresolved
blockers or a substantial rewrite.

Give the player two or three targeted replays with a module-level COACHING list
of `(difficulty, zero-based demonstration index, fresh task)`. Name the missed
concept, never a judgement about the child, and check that each link opens the
right explanation (see `coaching.py`).

Resolve `checks.txt` first and note the disposition of any remaining flags.
Use `npm ci` and Chromium for the phone player check. Then run
`python release.py out/NAME.mp4 --reviewer independent --notes "0:00 actual correction, checks, flag disposition and limits"`
with the real file and evidence (`--reviewer self` for a self-review). Rebuilds
need fresh evidence. Record known agent calls and revision rounds in
`build.json`, and leave unknown costs null. Use `publish_demo.py` only for
explicitly approved public demos after independent review. Only when the owner
explicitly waives that review (say, for a re-render that changes no teaching
content) pass `--owner-waiver "their reason"` after a `--reviewer self` release.
The waiver is recorded as a waiver, never as a review. Keep private work
local. If local usage logs exist, `meter.py` reports cost (see README).

Test both paths through the after-viewing challenge. A replay must start on
the actual worked explanation and finish back at the question. Check the
pause prompt fits beside its visual at phone size. Keep the spoken question
short enough to reread. Check that tomorrow's task still needs recall.

## Build the guided experience

Follow [courses/README.md](../../../courses/README.md). After measuring the
narration, author the adjacent guide for new lessons and regenerate the player
before independent review. Check the paused frame, feedback for each choice,
hint, replay, resume, and a fresh application in the portable player. Challenge
any puzzle by trying to win with the wrong reasoning. Record what was tested.
Keep the MP4 useful on its own and provide the interactive package alongside it.

When a model benefits from direct manipulation, use the
[shared animation clock](../../../courses/field/README.md) for both film
and interactive output. Author the decisions at scene boundaries, test the
actual mobile and offline paths, and review the handover to the next lesson.
Use the private build commands for families. Only design a game if its
decisions make the relevant idea observable.
