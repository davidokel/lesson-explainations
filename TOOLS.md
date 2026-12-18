# Choose the medium for the idea

For each important step, decide what a learner must see change. Compare at
least two plausible treatments on clarity, accuracy, accessibility, time and
available tools. Choose the strongest one. Keep the decision internal. The
family should never have to choose an engine. This list is open-ended.

| What needs to become visible? | Good candidates | Check before moving on |
|---|---|---|
| Equivalent parts, causes, simple objects | Custom Pillow drawings, SVG, illustrated layers | Does the object retain its identity and quantity? |
| Slope, proof, graph or equation | Manim, SVG or a numerical plot | Do the symbols stay linked to the geometry? |
| Perspective, cross-section or rotation | Three.js | Does a second view reveal a genuinely hidden relationship? |
| Maps, evidence, timelines, moving words | GSAP with SVG, Remotion or Canvas | Are labels legible at the moment the viewer needs them? |
| Random motion, waves, forces or a changing system | Python simulation, a physics engine or WebGL | Test an invariant and state what is simplified. |
| Places, familiar objects or illustrated characters | Original artwork, permitted image generation or authorised assets | Are style, lighting, orientation and scale consistent? |
| Mixing shots, sound and final delivery | FFmpeg plus the shared renderer, or native export | Does the spoken explanation match the action? |

## Make the choice real

Check installed tools, available hardware, working permissions and licences.
Use free local options when comparable. Install only needed dependencies in
an isolated project when allowed. Do not buy services, publish work or send
private inputs to third parties. If the preferred tool is unavailable, use a
different technique that preserves the explanation. Avoid forcing every idea
into the same stock diagrams or collecting tools for novelty.

Test the hardest shot first. Inspect it at phone size before building the
remaining scenes. Reuse one palette, one focal cue and consistent labels
across tools. Preserve the same reference object through a transition.
Use generated images as artwork. Animate separate parts or geometry when
a change of shape, perspective or physical action matters.

## Runnable examples

The Python renderer, particle simulation and bundled 3D cake shot work
without Node. For new browser shots use Node 22+, npm and Chromium. Set
`CHROME_PATH` to the executable if needed. Run from the repo root.

```sh
npm ci --ignore-scripts
npm run preview -- svg 96       # GSAP timeline and SVG
npm run preview -- three 96     # Three.js rotation
npm run preview -- bounce 96    # ball and matching height graph
npm run preview -- chloroplast 96 # 3D biology cutaway
npm run preview -- cake 96      # lit layers and moving camera
npm run preview -- remotion 96  # React composition
```

Start with 10 frames for a smoke test. Each example takes 1–96 frames at
24 fps. Use `Visual.sequence("out/svg-96", fps=24)` or
`Visual.clip("out/remotion-96/word.mp4")`. For the cake see
`engines/cake.html` and `lessons/cake.py`. Rebuild the shipped transparent
asset with `python engines/pack_cake.py` after rendering all 96 frames.
Use `python engines/pack_chloroplast.py` to package the biology cutaway.
The bounce example uses a fixed-step Matter.js simulation, D3 scales and
SVG lines, PixiJS for the ball and Motion Canvas Core easing for text.
Use `Visual.sequence("out/bounce-96", fps=24)` in a lesson. Its graph uses
relative height and simulated time. For quantitative teaching, add calibrated
units and validate the model. This uses the Core library only, without
the Motion Canvas editor. Browser bundles are local and optional.

Check the [Remotion licence](https://www.remotion.dev/license) before use.

For geometry install Manim in an isolated Python environment with Cairo and
Pango development headers, a compiler, pkg-config and FFmpeg available.

```sh
python -m pip install -r engines/requirements.txt
python -m manim -ql --fps 24 --media_dir out/manim engines/geometry.py Halves
```

Use the resulting Halves.mp4 through Visual.clip. No TeX is needed for
this example. Blender remains an optional external tool.

## Bring other tools into the player

Use the following export conventions or another reliable equivalent.

- **Blender** — render a short shot with a camera, lights and geometry to a
  transparent RGBA PNG sequence. Set the frame rate explicitly. A background
  render works without an interactive desktop.
- **Manim** — export a short movie with the mathematical animation, or render
  PNG frames when transparency matters. Check formula dependencies.
- **Remotion** — use a frame-indexed composition. Export video or still frames
  from the project renderer. Check package and licensing requirements.
- **Three.js, SVG, Canvas or GSAP** — set a controlled time for each frame.
  Wait for fonts and assets, seek the timeline, render, and capture zero-padded
  PNGs via a headless browser. Avoid relying on real-time screen recording.
- **Python or another simulator** — seed stochastic examples. Sample the
  simulation at a known rate. Draw via a scene callback or export PNGs.
- **Still artwork** — use PNG or JPEG layers. Export SVGs to PNG first.
  Animate meaningful changes over the layers. A slideshow alone is insufficient.

The included bridge handles local files without adding Python dependencies.
From the root, a new lesson module can use this structure after creating its
assets. Replace the filenames and timing with the actual export.

```python
from media import Visual
from motion import Scene

rotation = Visual.sequence("out/turn", fps=30)
cutaway = Visual.clip("out/section.mp4")
photo = Visual.still("out/object.png", box=(100, 180, 590, 570))


def compare(stage, t):
    photo(stage, t)
    stage.text(875, 350, "Which face is hidden?", 34)


SCENES = [
    Scene(
        "Predict",
        18,
        compare,
        narration="Which face is hidden?",
        pause=4,
        hint="Look for the edges pointing away from you.",
    ),
    Scene(
        "Turn the object", 8, rotation, narration="Watch the far side come into view."
    ),
    Scene(
        "Look inside",
        8,
        cutaway,
        narration="Follow the highlighted edge into the cross-section.",
    ),
]
```

Use one directory per sequence, with zero-padded filenames and the correct
source FPS. Visuals fit inside the box without stretching. The default box
reserves the title and prompt areas. For a full canvas use (0, 0, 1280, 720)
and draw the title yourself if covered. Call a visual inside a painter to
add overlays or delay its start. Clips are silent inputs. Use the lesson
voice track for narration. Short inputs hold their last frame. Long inputs
are trimmed at the scene boundary. Check the final frame and voice timing.
FFmpeg expands clips into temporary PNGs, so prefer short shots and check
disk space. Import only trusted local media. External tools and services are
optional and are not bundled.

## Native export

When another renderer can produce the complete lesson more cleanly, use it.
Export H.264, yuv420p and AAC with fast start. Build an ordered list of
Scene objects with the actual final durations, titles, pauses and hints.
Use paint=None for timing-only entries. Call
`player.write_player(scenes, path_to_mp4, fps)` with a pathlib.Path and
the actual fixed frame rate. Match frame boundaries and verify the stops.
Bundling the HTML and identically named MP4 together keeps offline playback
working. Run the same accuracy, legibility, pacing and playback checks.
Call `player.bundle(path_to_mp4)` after the HTML is written to create the ZIP.

## Shortcuts for illustrated scenes

Use camera coordinates to draw sharp layers with parallax. In visuals.py,
Camera.move interpolates a view, route traces a supplied map path, timeline
reveals ordered events at equal intervals, transform tracks matching terms,
graph links numeric ranges to display coordinates, molecule labels atoms
and wheel marks rotation. Supply correct units, dates and geography. Use
effects.flow for a schematic flow and effects.cutaway for transparent 3D.
Reuse character acting from lessons/bakery.py or lessons/sunlight.py only
when appropriate. Adjust expression and gesture to the line.

## External speech

The standard build uses local speech. Only use the external adapter if the
user explicitly authorises both sending the non-identifying script and
paying the API charges. Keep keys outside the repo. Review the script and
[API terms and pricing](https://openai.com/api/pricing/) first.

`python speech_export.py sunlight` previews counts locally. With explicit
authorisation and OPENAI_API_KEY set, add `--send-and-bill` to send each
spoken turn to the OpenAI speech API. It requests an Irish English accent
by default. British and US are also accepted via `--accent`. Check the
actual pronunciation and disclose the synthetic voices. Reuse matching
recordings by running `python render.py sunlight --recordings out/sunlight-speech`.
Keep paid recordings private. Never retry a billable request blindly.

### Native geometry and mixed scenes

For precise cuts, solids, bores and manufactured objects, use
[Sculta](engines/sculta.md) with the native CLI and verify dimensions and
topology. Use the GLB in a story with show=model. For organic forms and
animated motion see [the shared kit](kit/README.md). Query story.py first.
