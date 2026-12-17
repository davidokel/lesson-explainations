# Lesson Motion

Make a short Irish school animation by asking Codex in plain English.
Two local skills guide the teaching and production, from Junior Infants
through Leaving Certificate. A small Python renderer produces phone-friendly MP4s.

![An example showing the same amount of gold before and after each third is split in two](assets/thirds.png)

## For families

1. Open this repository in Codex. Use a personal copy for private work.
2. Start a new task. Give the class or year, subject, and one thing the learner
   finds tricky. Add the exam year and level if relevant.
3. Ask for the MP4. Download the finished animation from your task. Pause
   before the reveal and ask the learner to explain their prediction.

Try copying one of these requests.

> Make a short animation for fourth class maths. Show why two quarters equal one half using slices of toast. Give me a narrated MP4 and let me guess before the answer.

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

The examples teach a single idea apiece. The diffusion example counts a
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
scene. The silent MP4 is 1280 × 720 at 24 fps. No API keys are required.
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

This writes `out/fractions-voiced.mp4`, a WAV and a review sheet. After
setup, generation is local. The example uses synthetic US English. Check
pronunciation. For Irish-language work use silent visuals or bring a suitable
voice. If downloads are blocked, use the silent renderer.

## Adapt a lesson

Copy `lessons/fractions.py` to a new module in the same folder. Set
`SCENES` to a list of `Scene(title, seconds, paint, background, narration, pause)`.
The drawing callback receives a fresh stage and seconds since the scene
began. A pause is part of the duration. Voiced scenes automatically extend
to preserve the pause. Keep prompts and solutions in separate scenes.
The renderer checks text margins and decodes the finished MP4 before
replacing any previous export. A human still needs to check accuracy,
layout, pacing and audio. See the two skills for the full workflow.

Bundled Open Sans Bold is distributed under Apache 2.0. See
[notice](assets/NOTICE) and [font licence](assets/Apache-2.0).
