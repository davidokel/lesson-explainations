# Lesson Motion

[Watch the sample lessons](docs/README.md) · [How to ask Codex](#for-families)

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
   a desktop browser. Keep the MP4 beside it. Select **Wait for me at questions** to stop
   until you choose **Show explanation**. Try **Give me a hint** or
   **Replay this step** first. The MP4 alone has timed thinking breaks.

Try one of these requests.

> I want my daughter to understand why two quarters equal one half. She's in fourth class and thinks two pieces are always more than one.

> My son is in second year. He loves football. I want him to understand how diffusion works.

> My daughter is sitting Leaving Cert Higher Level maths in 2027. She understands straight lines but struggles with the slope of a curve.

You don't need to run commands. Codex writes a new scene module for each
request. It can adapt the drawings and pacing. Check important facts against
the current course or with a teacher, particularly during curriculum changes.
Keep names, school details, textbook scans and personalised output out of public commits.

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
The included media bridge accepts stills, PNG sequences and video clips.
Availability depends on the environment. If speech is unavailable Codex should
supply a silent lesson and explain the limitation.

Read [the teaching guide](TEACHING.md) for the design plan. The examples
include ten learner-controlled questions between them. Hints are optional.
The player never records answers or scores a child. In Codex, give an example
of what the learner said to get a follow-up at a more appropriate level.

**Fractions · Fourth class** starts with sharing birthday cake fairly, keeps the
gold icing on the same share as it is split, then connects the slices to
notation, folded paper and the number line. Try a pizza without hints.

**Diffusion · Second year** moves from a drop of dye to a collision close-up,
a particle trail, a worked count and a fresh problem in still air.
The animation uses a simplified counting model to explain net movement.

## Run locally

Use Python 3.10+ and FFmpeg on PATH with libx264. From the repository root
in a virtual environment run

```sh
python -m pip install -r requirements.txt
python render.py fractions --sheet
python render.py fractions
python render.py diffusion
python -m unittest discover -s tests
```

Outputs go in `out/`. Each full render also creates a ZIP containing the player and MP4. The JPG shows the beginning, middle and end of each
scene. The matching HTML player uses a relative link, so keep it beside the MP4.
The silent MP4 is 1280 × 720 at 24 fps. No API keys are required.
Read code before running third-party lessons. They are executable Python.

## Optional English narration

Use a supported Python environment with network access for the initial setup.
The helper downloads about 116 MB of [Kokoro ONNX assets](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0)
and verifies both SHA-256 hashes. Review the upstream model and voice terms
for your intended use. The speech model and individual voice files stay local.

```sh
python -m pip install kokoro-onnx==0.6.1
python models.py
python render.py fractions --voice out/models
```

This writes `out/fractions-voiced.mp4`, a WAV and a review sheet, plus the HTML player. After
setup, generation is local. The example uses synthetic US English. Check
pronunciation. For Irish-language work use silent visuals or bring a suitable
voice. If downloads are blocked, use the silent renderer.

## Adapt a lesson

Copy `lessons/fractions.py` to a new module in the same folder. Set
`SCENES` to a list of `Scene(title, seconds, paint, background, narration, pause, hint)`.
The drawing callback receives a fresh stage and seconds since the scene
began. A pause is part of the duration. Voiced questions fit the measured speech plus the countdown. Keep prompts and solutions in separate scenes.
A non-zero pause draws a timer and enables the optional stop. Supply a short hint and put the answer in the following scene.

![The same gold area expressed in thirds and sixths](assets/thirds.png)

The renderer checks text margins and decodes the finished MP4 before
replacing any previous export. A human still needs to check accuracy,
layout, pacing and audio. See the two skills for the full workflow.

Fredoka is bundled under the [SIL Open Font Licence](assets/Fredoka-OFL.txt).
Bundled Open Sans Bold is distributed under Apache 2.0. See
[notice](assets/NOTICE) and [font licence](assets/Apache-2.0).
