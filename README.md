# Lesson Motion

[Earthquakes](https://davidokel.github.io/lesson-explainations/#earthquake) → [Volcanoes](https://davidokel.github.io/lesson-explainations/#volcanism) · [Evolution by natural selection](https://davidokel.github.io/lesson-explainations/#selection) · [Moth experiment](https://davidokel.github.io/lesson-explainations/#moths)

In these three investigations, drag across the illustration to explore it, then resume the narration. Each includes captions, a downloadable film and a portable interactive lesson. [Build another investigation](courses/field/README.md).

[Open the lesson dashboard](https://davidokel.github.io/lesson-explainations/) · [Watch the sample lessons](docs/README.md) · [How to ask Codex](#for-families)
[Try the guided science chapter](https://davidokel.github.io/lesson-explainations/#lesson) · [Stained-glass workshop](https://davidokel.github.io/lesson-explainations/#workshop) · [Author a guided lesson](courses/README.md)

The dashboard opens guided lessons by default. Choose **Film & practice sheets** for the original controls. The notebook saves progress in this browser. Games are optional.


Tell Codex what you want your child to understand and their class or year.
It will choose how to teach the idea and make a narrated lesson, with a
downloadable MP4 and a self-paced player. No commands or skill names needed.

![Two cake cuts, the gold share splitting into quarters, and a fresh pizza challenge](assets/cake.png)

## For families

1. Open this repo in Codex. Use a personal copy for private work.
2. Describe the learner and concept in everyday language. One sentence is enough to start.
   Codex asks what they can already do and where they get stuck. Choose
   **Unsure** if you don't know. You can also say “skip questions”.
3. Watch the MP4 on a phone, or unzip the player bundle and open its HTML in
   a desktop browser. Keep the MP4 beside it. The player waits at questions
   until you choose **Show explanation**. Try **Give me a hint** or
   **Replay this step** first. The MP4 alone has timed thinking breaks.

4. In the player, use **Show dialogue** to follow the voices or jump back
   with **Replay a step**. Below the video are three questions for tomorrow
   and three for next week. Open each answer after trying it. The parent
   guide includes a model explanation, a mistake to watch for and a prompt
   for extra help. You can print them together.

Try one of these requests.

> I want my daughter to understand why two quarters equal one half. She's in fourth class and thinks two pieces are always more than one.

> My son is in second year. He loves football. I want him to understand how diffusion works.

> My daughter is sitting Leaving Cert Higher Level maths in 2027. She understands straight lines but struggles with the slope of a curve.

You don't need to run commands. Codex writes a new scene module for each
request. It can adapt the drawings and pacing. Check important facts against
the current course or with a teacher, particularly during curriculum changes.
Keep names, school details, textbook scans and personalised output out of public commits.

## Hear the questions a learner might ask

A second voice can interrupt the teacher with a genuine puzzle. Where does
the carbon in a tomato come from if water contains none? The lesson follows
water from the roots, zooms through a leaf pore and tracks a carbon atom into
sugar. A pond plant then tests whether extra light can replace carbon dioxide.

![From a sealed cold can to inside a leaf, two illustrated lessons](assets/benchmarks.jpg)

## How it works

[AGENTS.md](AGENTS.md) routes requests to two repo skills. You can also call
them by name in Codex.

- [\$plan-lesson](.agents/skills/plan-lesson/SKILL.md) selects an outcome,
  checks the Irish course and builds a prediction, example and practice sequence.
- [\$animate-lesson](.agents/skills/animate-lesson/SKILL.md) draws original scenes,
  requires a critical review of the rendered lesson, fixes issues and checks the new export.

Codex chooses tools for the topic. It can combine illustrated 2D scenes,
3D renders, simulations, maps, animated text and graphs. The [tool guide](TOOLS.md)
includes runnable Manim, Remotion, SVG, GSAP, Three.js and Python examples.
A physics example links Matter.js, PixiJS, D3 and Motion Canvas Core.
The included media bridge accepts stills, PNG sequences and video clips.
Availability depends on the environment. If speech is unavailable Codex should
supply a silent lesson and explain the limitation.

Read [the teaching guide](TEACHING.md) for the design plan. The examples
ask at most two questions each, a first guess and a fresh case: they explain
an idea rather than quiz the whole topic. Hints are optional.
The player never records answers or scores a child. In Codex, give an example
of what the learner said to get a follow-up at a more appropriate level.

**Fractions · Fourth class** starts with sharing birthday cake fairly, keeps the
gold icing on the same share as it is split, then connects the slices to
notation, folded paper and the number line. Try a pizza without hints.

**Diffusion · Second year** moves from a drop of dye to a collision close-up,
a particle trail, a worked count and a fresh problem in still air.
The animation uses a simplified counting model to explain net movement.

## Keeping generation economical

One creator plans and renders the lesson. One reviewer checks the actual
export against [nine criteria](QUALITY.md) when independent review is
available and permitted. The creator fixes and verifies findings. A separate
self-review is the fallback. The parent never has to coordinate agents.

Local Python generates small review sheets, timing notes and motion flags
under `out/<lesson>-review/`. It uses no model calls. The creator and reviewer
can inspect just the relevant clips. Low motion can be useful for thinking.
A clean report cannot establish that the lesson works for a particular pupil.

The speech cache under `out/.speech/` contains private audio. Identical
lines can be reused after artwork changes. Changing the voice, words,
model or speech code forces fresh synthesis. Delete that folder to clear it.
Caching saves synthesis time. Actual Codex usage depends on the run.

Private video segments live in `out/.shots/`. The report in
`out/<lesson>-review/build.json` measures speech, rendering, build duration,
question counts and reuse. Build time excludes planning and agent review.
The creating session may supply observed `agent_calls`, `revision_rounds`,
`codex_tokens` and `cost` via `out/<module>-usage.json`. Remove stale usage
between runs. Null means unavailable. This is not a billing meter.

## Run locally

Use Python 3.10+, Node 22+ and FFmpeg on PATH with libx264. From a fresh
clone run

```sh
./setup.sh            # installs everything; ./setup.sh --check only checks
python render.py sunlight
python -m unittest discover -s tests
```

The same command works with `fractions`, `diffusion` or your own lesson.
Setup creates `.venv` when the system Python refuses packages, installs
Node packages and Chromium, downloads a hash-pinned Sculta binary into
`tools/bin/` (GPL, never committed) and the voice files. It downloads about 116 MB of
[Kokoro ONNX assets](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0)
and verifies their hashes. Check voice and model terms. No API key is needed.
Read third-party modules before running them. They are executable Python.

Open `out/sunlight-voiced.mp4` or its HTML player. Its ZIP contains the
two files together, including the practice guide in the HTML. Audio,
intermediate material and checks stay under `out/`. Use `--sheet` for a
quick storyboard, `--sheet --voice out/models` for measured timings, or
`--silent` for an explicitly silent export. Adapt for reading first.
The default voices speak US English. For Irish, provide suitable recordings.

### Two voices and alternative recordings

Use `dialogue.turn("A puzzle", paint, "But where did the carbon come from?", learner=True)`
for a learner turn. Use the teacher by default. Give the viewer time with
`think=4` and a short `hint`. Place a separate explanation immediately after it.
Set `speed=0.9` on a turn for slower delivery. For a pronunciation dictionary,
define `PRONUNCIATIONS = {"CO2": "carbon dioxide", "cm": "centimetres"}`
in the lesson module. Only full terms are replaced, case sensitively.
Check the spoken result. Write units separately from numbers.

Give a line feeling with a leading tag: `"{excited} It erupted overnight!"`.
Tags are excited, surprised, curious, warm, calm and serious. Each nudges the
pace and blends the voice with a livelier or softer partner voice. Untagged
lines ending in `!` default to excited, and learner questions to curious.
Pauses between phrases follow punctuation. Tags never appear in captions.
Kokoro has no true emotion control, so the effect is a modest lift; record
or use a richer voice for a big dramatic moment.

For a different language or preferred voice, put one authorised WAV per
scene in `out/lines/`, named 001.wav, 002.wav and so on. Omit countdown
silence. Install NumPy and run `python render.py sunlight --recordings out/lines`.
This uses the same timing and export code. No paid provider is contacted.

Use `"Watch the water. | Now follow the carbon."` for measured phrase
boundaries with local speech. Animate from `stage.beat(1, 2.0)` to use
the second phrase's start or the fallback at two seconds. A supplied
recording is one complete turn. Check the timing against its actual speech.

An optional [external speech adapter](TOOLS.md#external-speech) is available
only on explicit request. It is never invoked by a standard build.

## Adapt a lesson

Create `lessons/personal_topic.py`. Supply PRACTICE as in
`lessons/sunlight_practice.py`. Use the parent's answers to choose the
mistake, examples and follow-up. Omit all identifying details. Set
`SCENES` to a list of `Scene(title, seconds, paint, background, narration, pause, hint)`.
The drawing callback receives a fresh stage and seconds since the scene
began. A pause is part of the duration. Voiced questions fit the measured speech plus the countdown. Keep prompts and solutions in separate scenes.
A non-zero pause draws a timer and enables the optional stop. Supply a short hint and put the answer in the following scene.

For pure shots set `DRAWING_INPUTS = ()` in the lesson module, listing
any extra source files and assets read by the drawing code, and set a
unique `visual_key` in each turn including all paint arguments. See
`lessons/sunlight.py`. Cache keys include timing, dialogue, scene fields,
shared drawing code, declared files and module source excluding the SCENES
assignment. Change the key when changing a closure or inline drawing.
Shared code changes invalidate all dependent shots. Leave caching disabled
for nondeterministic or undeclared inputs. Clear `out/.shots/` if uncertain.

![The same gold area expressed in thirds and sixths](assets/thirds.png)

The renderer checks text margins and decodes the finished MP4 before
replacing any previous export. A human still needs to check accuracy,
layout, pacing and audio. See the two skills for the full workflow.

Fredoka is bundled under the [SIL Open Font Licence](assets/Fredoka-OFL.txt).
Bundled Open Sans Bold is distributed under Apache 2.0. See
[notice](assets/NOTICE) and [font licence](assets/Apache-2.0).

## Lesson library

The static dashboard is in `docs/`. In GitHub Pages choose **Deploy from a branch**,
**main**, **/docs**, then **Save**. Pages serves updates automatically on push.
Run `python -m http.server 3000 --directory docs` to test it locally.

The public catalogue is deliberately separate from family exports. For an
explicitly approved, anonymised demo only, add its slug in library.py,
card in docs/library.js and artwork in docs/art.js. After independent release
run `python publish_demo.py out/NAME-voiced.mp4` then
`node engines/check-library.mjs`. Check playback, captions, versions,
download, answer reveals and printing before committing. Everything in docs
and every tracked file in a public repo is public. Never copy the out folder.

## Direction and review

Use [age profiles](DIRECTION.md) and [review criteria](QUALITY.md).
The [studio plan](FACTORY-PLAN.md) describes longer-term goals. The public
Geography example uses public-domain Natural Earth 1:50m land polygons
([data](https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/)).
Run `python engines/maps.py ne_50m_land.geojson` to regenerate the two maps.
The ridge and volcanic arc are schematic overlays. Terrain and timings are
illustrative. The [Geography specification](https://www.curriculumonline.ie/getmedia/2a7a8d03-00e6-4980-bf20-f58def95688f/JC_Geography-en.pdf)
covers formation and distribution in outcome 1.1. The heart example extends
the primary Science human life strand with a simplified double circuit.

Before rendering, `python factory.py learner` and `python factory.py listen`
write cards for stand-in viewers: a simulated child who meets each question in
order, and a narration-only listener. After rendering, `python factory.py muted`
makes a sound-off contact sheet. See [style gallery](assets/style/gallery.jpg)
for cinematic 3D frames beside common failures. Accurate maps of Ireland and Europe
come from the `ireland` recipe (`python engines/geo_ireland.py` rebuilds its data).

After reviewing an export, use `python release.py --help` to record evidence
and index reviewed files privately under out. Costs in build.json are unknown
unless the runtime actually supplies them. Reusable shot caches invalidate
on changes to shared drawing dependencies. Declare every input including
external art and helper modules.

### Cinematic shots

The Geography and heart lessons use local Three.js renders. After installing
the [graphics tools](TOOLS.md), run `python render.py ridge` or
`python render.py heart`. The first build creates the required frames under
out. Further builds reuse completed sequences and unchanged encoded shots.
See [direction](DIRECTION.md) for the component interface and specialist rules.
The renderer records how many frames it actually rendered in build.json.

### Reusing scenes on a new topic

[Searchable scene recipes](kit/README.md) cover illustrated settings, evidence,
comparisons, sequences, maps, paths, 3D footage and local models. Try
`python story.py --check lessons/imagery.json --sheet` for an English
storyboard. See the [silent ball-flight study](https://davidokel.github.io/lesson-explainations/flight-study.mp4) for
an example of using the heart lesson's pitch and ball to teach physics.
[Sculta](engines/sculta.md) is an optional native tool for precise geometry.
Watch the [silent Sculta model study](https://davidokel.github.io/lesson-explainations/plate-study.mp4) to see a generated part animated in Three.js.

### Production checks and costs

[Watch the new history lesson on Irish round towers](https://davidokel.github.io/lesson-explainations/#clues)
or [see six reusable animations in 25 seconds](https://davidokel.github.io/lesson-explainations/showcase.mp4)
(silent). The history lesson uses only [lesson data](lessons/clues.json).
The repository skills coordinate fresh specialists when available. The Python
commands prepare their inputs and check handoffs. They never launch paid agents.

After `./setup.sh`, run `python release.py` as described above. New exports check
sampled text bounds, timer collisions, audio, chapter boundaries, progressive
hints, replay, practice, captions, codec and file consistency. Review all
warnings in checks.txt and include their disposition with the word “flags”
in your timestamped notes. An overlapping text warning can be intentional.
Rasterised artwork, speech quality, source accuracy, and whether the student
understands still need judgement. See [QUALITY.md](QUALITY.md).

For sessions that expose Codex JSONL, run
`python meter.py out/NAME.mp4 out/director.jsonl out/critic.jsonl`
with a separate log per participant, once all work is complete.
Use only non-overlapping logs of this build. Include all turns. Pass
`--rates INPUT CACHED OUTPUT` in currency per million tokens only if all
turns share the same known pricing. Estimates stay separate from bills.
Keep logs private. No usage events means no token or monetary total.
For independent file-size comparisons install the optional local counter
with `npm install --ignore-scripts --prefix out/counter js-tiktoken@1.0.21`.
Then run `NODE_PATH=out/counter/node_modules node engines/context.cjs lessons/clues.json`.
This measures file content only.

In one fourth-class History trial, the initial 13 shots took 127 seconds.
Adding illustrations and revising headings reused 29 of 29 speech clips.
After critique, an added question for tomorrow and updated artwork reused
11 of 14 shots and 29 of 31 speech clips in 25 seconds. Revising only
captions and practice reused every shot and voice clip in 8 seconds.
These are local build times. They exclude authoring, assets and review.

### Using the lesson with a child

The [library](https://davidokel.github.io/lesson-explainations/) and offline
players pause at questions by default. Ask “What makes you think that?”
before giving a hint. If the first clue helps, let the learner finish.
Use the second clue only if needed. Turn off **Wait at questions** for
continuous playback. The MP4 itself has fixed timing.

After watching, choose **Try a new case**. Explain the prediction before
selecting it. If the reasoning is uncertain, replay the example. The player
returns to the problem after that example. Finish by answering the new
question without options, then compare the explanation. Tomorrow and next
week, try the practice prompts from memory before replaying the film.
Answers stay on the device and are not saved.
