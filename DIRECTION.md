# Choose one stage and one relevant visual technique

Aim for frames a child would pause to look at and a teacher would screenshot
for their own class. Every frame should be accurate, readable on a phone and
worth the second it is on screen.

## See what good looks like

Open [assets/style/gallery.jpg](assets/style/gallery.jpg) before designing.
Its eight DO frames show the two house styles, each beside the failure it
avoids (boxes, a patronising cartoon, tiny labels, clip art, bare arrows, an
outside-only model, a leaked answer, bare notation).

- **Lit 3D**: the films in `engines/` (section, lava, heart, Sculta round
  tower, flight_demo, gears) with kit labels on the real geometry. Use it
  where space, scale or a real setting matters: real light, depth, one
  tracked object and a camera move the explanation motivates. Light it with
  `engines/kit/lighting.js`; flat grey 3D is worse than good 2D.
- **Rich flat illustration**: the monastery (`kit/heritage.py`) and the
  membrane channel (`kit/lens.py`). Layered shapes, a warm limited palette,
  soft shading and texture, with the mechanism drawn large. Use it for
  places, people, history and cells, where a clear painted scene beats a model.

Pick whichever makes the central idea clearest, then hold it to this bar.
Plain 2D suits graphs, text and precise diagrams, never as the cheaper default. When a lesson produces
a better frame than one in the gallery, replace it (`python engines/style_gallery.py`).

Use studio.Layout(stage, AGE).label(text, x, y, anchor=(u,v)) for tracked,
collision-checked labels on a 1280×720 full_bleed turn. Reuse one Layout per
frame. Set AGE in the lesson module. Include studio.py and any assets in
DRAWING_INPUTS. Anchor to actual geometry. Inspect the moving shot for jumps,
occlusion and contrast. Keep bottom space for captions and a countdown.
Remove decorative motion during thought. Use camera(image, centre, zoom) for
a tracked detail and arrow(draw, from_point, to_point, colour) for motion.

| AGE | Audience | Direction and challenge |
|---|---|---|
| early | Infants–2nd | One bold object and a spoken pointing task. Avoid reading dependence. |
| middle | 3rd–4th | Warm illustrations. Name real parts, then link symbols. Compare concrete amounts. |
| senior | 5th–6th | Detailed natural forms, concise labels and one visual key. Follow a pathway and justify a prediction. |
| junior | Junior Cycle | Documentary maps, restrained type, precise sectional views. Explain unfamiliar evidence. Avoid cartoon scenery. |
| ty | Transition Year | Documentary sources and measured data. Weigh competing explanations. |
| leaving | Leaving Cert | Discipline-specific notation, units and assumptions. Construct a course-level argument. |

Keep teenage styling when simplifying prerequisites. Match voice, cover,
questions and practice to the same audience. Geography links accurate
locations to oriented sections; use the `ireland` recipe for any Irish or
European map, because its outlines and places are tested. Biology tracks the same structure across
scales. Maths conserves quantities across transformations. History dates
and attributes sources. Languages link sound to meaning. English ties
claims to highlighted evidence. Choose a visible invariant for any subject.

## Select a medium and test the hard shot

Run `python direction.py junior geography "Predict the volcanic zone"` with
the actual stage, subject and observable goal. Use `--help` for available
subjects. Use these short outputs as the brief, then add the starting skill,
mistake and transfer question. Clause and label lengths are prompts for
judgement. Keep the learner's age and prerequisite knowledge independent.

If spatial relationships remain unclear in the prototype, use
`--problem spatial`. Use accuracy for a disputed causal claim, access for
an unreadable or inaccessible representation. When permitted, commission
one specialist per independent component using fresh context. Ask for one module, one preview and a
check of the invariant. The creator owns integration and full renders.
Exclude parent identifiers, entire chats, unrelated files and logs.
The independent critic must be separate from any specialist.

## Three.js scenes

Install the locked Node dependencies and Chromium as described in TOOLS.md.
With trusted local source only, add engines/slug.js exporting
`build(T,scene,camera)` returning a function of elapsed seconds and fraction
0 to 1. Set absolute transforms on each call so random frame access works.
Three.js colour output is sRGB, the perspective camera is 16:9, time is
24 fps. Use seeded randomness, a clear silhouette, foreground and depth,
lighting that reveals form, and a camera move motivated by the explanation.
The frame renderer blocks network requests. Any borrowed assets still need
licence checks. Inspect a single sample with
`node engines/film.mjs slug 120 60`. Open out/slug-120/preview.jpg. Inspect
first, middle and last poses before committing to long expensive shots.

In the lesson declare FILMS = {"slug":120} and SHOT_FILMS = {"key":"slug"}.
Supply visual_key="key" on the relevant turn and call
`film.plate(stage,"slug",120,elapsed_seconds)` before drawing labels.
For a 5 second shot, use 120 frames. Synchronise to measured speech using
stage.beat. Use labels attached to the projected point, carry one object
through the transition and return to a stable view. Explain stylised colours,
cutaways and time compression. See lessons/ridge.py and lessons/heart.py.
Put shared dependencies in DRAWING_INPUTS and scene-only assets in
SHOT_INPUTS = {"key":["assets/example.png"]}. Include every file that affects
the drawing. Change visual_key if a closure changes without changing the
script. Shared painter edits still invalidate all consumers.

Reuse engines/landscape.js for deterministic relief, light and mist.
Use engines/section.js for an exposed section, engines/cell.js for curved
organic forms. Check for holes, geometry popping, false connections, text
covering the mechanism and missed endpoints. Prefer a precise still diagram
when a moving view would make evidence harder to inspect.
