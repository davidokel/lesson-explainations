# Lesson Motion

[Watch the sample lessons](docs/README.md) · [How to ask Codex](#for-families)

Make a short Irish school animation by asking Codex in plain English.
Two local skills guide the teaching and production, from Junior Infants
through Leaving Certificate. A small Python renderer produces phone-friendly MP4s.

![Two cake cuts, the gold share splitting into quarters, and a fresh pizza challenge](assets/cake.png)

## For families

1. Open this repository in Codex. Use a personal copy for private work.
2. Start a new task. Give the class or year, subject, and one thing the learner
   finds tricky. Add the exam year and level if relevant.
3. Ask for a narrated MP4 and a self-paced player. Download both from your
   task. Open the player in a browser with the MP4 beside it, or watch just
   the MP4 on a phone. The player waits at questions until you choose
   **Show explanation**. Try **Give me a hint** or **Replay this step** first.
   The MP4 alone has timed thinking breaks. Pause it for longer answers.

Try copying one of these requests.

> Make a fourth class maths lesson about equivalent fractions. She can count pieces but thinks two pieces are always more than one. Start with sharing a cake. Give me the narrated MP4 and the player.

> Make a silent animation for second year Junior Cycle Science. Show why dye spreads even when nobody stirs. Let me follow one particle. Return the MP4.

> Make a Leaving Cert Higher Level maths animation for the 2027 exam. Explain why the slope of a curve changes. Show a secant approaching a tangent and give me a new example to try.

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
  checks readability and exports the result.

Read [the teaching guide](TEACHING.md) for the design plan. The examples
include ten learner-controlled questions between them. Hints are optional.
The player never records answers or scores a child. In Codex, give an example
of what the learner said to get a follow-up at a more appropriate level.

**Fractions · Fourth class** starts with sharing birthday cake fairly, keeps the
gold icing on the same share as it is split, then connects the slices to
notation, folded paper and the number line. Try a pizza without hints.

**Diffusion · Second year** moves from a drop of dye to a collision close-up,
a particle trail, a worked count and a fresh problem in still air.
The diffusion example counts a
possible exchange between equal volumes. It is a schematic illustration,
not a molecular simulation. The fractions example holds the whole fixed.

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

Outputs go in `out/`. The JPG shows the beginning, middle and end of each
scene. The matching HTML player uses a relative link, so keep it beside the MP4.
The silent MP4 is 1280 × 720 at 24 fps. No API keys are required.
Read code before running third-party lessons. They are executable Python.

## Optional English narration

Use a supported Python environment with network access for the initial setup.
The helper downloads about 116 MB of [Kokoro ONNX assets](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0)
and verifies both SHA-256 hashes. Review the upstream model and voice terms
for your intended use. No model files or speech recordings are tracked.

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
began. A pause is part of the duration. Voiced scenes automatically extend
to preserve the pause. Keep prompts and solutions in separate scenes.
A non-zero pause triggers the self-paced stop. Supply a short hint and put the answer in the following scene.

![The same gold area expressed in thirds and sixths](assets/thirds.png)

The renderer checks text margins and decodes the finished MP4 before
replacing any previous export. A human still needs to check accuracy,
layout, pacing and audio. See the two skills for the full workflow.

Bundled Open Sans Bold is distributed under Apache 2.0. See
[notice](assets/NOTICE) and [font licence](assets/Apache-2.0).
