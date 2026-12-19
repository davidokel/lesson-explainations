# Build scenes once, use them across subjects

Run `python story.py timeline` or replace timeline with a visible action
such as compare, zoom, waves or reading. Read only matching examples.
Use one private `lessons/personal_topic.json`. For example

```json
{
  "age":"junior",
  "shots":[
    {"show":"coast","heading":"Watch the sea","caption":"What changes?","waves":0.1,"say":"Look at the reflection."},
    {"show":"compare","heading":"Which image fits?","items":["A mirror","A boiling pot"],"voice":"learner","say":"Which would you choose?","hint":"Look at the surface. || What reflects the sky?"},
    {"show":"evidence","heading":"Metaphor","text":"The sea was a mirror.","focus":"mirror","note":"A still surface","say":"The sea was a mirror. | Think of the reflection. | The writer helps us picture still water."}
  ]
}
```

The example is an excerpt. For a full lesson include `practice` with goal,
course, url, tomorrow, next_week, mistake, retry, partial and model_answer. Each day
has three [question, reasoned answer] pairs. Add `coaching` as a list of
[difficulty, zero-based demonstration index, fresh task]. Put ` | ` between
speech beats. Use title if the heading is absent, prompt for the short on-screen question, think for a 3–5 second
pause and pronunciations for spoken substitutions. Review content and
readability instead of counting the number of effects.

1. `python story.py --check lessons/personal_topic.json --sheet` checks text,
   makes a private board and samples just one pose per 3D shot. Inspect
   out/personal_topic.jpg. Use --check without --sheet for no browser work.
2. `python render.py personal_topic` builds the same MP4, offline player,
   captions and review packet as a scripted lesson. No additional build system.
3. Review under QUALITY.md. Verify motion on either side of every cut.
   Only approved public examples go in docs.

## Draw in the house look

Use [look.py](look.py) for any new 2D part: `sphere` for particles, cells and
molecules, `disc` for plates and flat round things, `tank` for water, `card`
and `pill` for panels and labels, `caption` for the on-screen sentence,
`shadow`, `glow` and `arrow`. Pass `look.STUDIO`, `look.WARM` or `look.sky(...)`
as a Scene background for a lit backdrop; a plain colour gets a gentle
gradient of the same hue automatically, while white and black stay flat for
footage. Draw shapes without black outlines: light, shadow and a fine tonal
edge give the form.

`figure` puts a person beside anything whose size matters, and `bell` draws a
swinging hand bell.

### Characters who speak

Never flap a mouth on a timer. Draw it with
`look.mouth(s, x, y, width, s.mouth(t), lip, inside)`: `s.mouth(t)` returns the
shape the recorded voice is making on this frame (see
[lipsync.py](../lipsync.py)). The shapes are rest, lips pressed, teeth, wide,
open and round. They are held on twos and lead the sound by a frame. Show the
mouth only on the character whose voice is playing, and keep the others at
rest (`"X"`). Silent previews fall back to plausible talking during each phrase.

## Find the right extension

- `guide` points to a short idea. `monastery` tracks a feature in an imagined
  Irish landscape. `daylight` changes the time while the walls stay fixed.
- `artifact` enlarges a clue on the second spoken phrase. Use item bones
  or rule. Add two short strings in `lines` to write a different rule.
- `rotation` links a triangle and live coordinates. `membrane` follows a
  single illustrative crossing or rebound. Avoid inferring net flow from it.
- For custom 3D, import gears or pendulum from engines/kit/mechanics.js.
  The ideal swing ignores friction. Gears use tooth counts to set opposite
  angular speeds. See tests/test_mechanics.py for alternate settings.


- `ireland` draws accurate Natural Earth outlines of Ireland (26 counties,
  Northern Ireland, provinces, loughs, the Shannon) or Europe. Highlight a
  county, province or country, pin curated places or `[label, lat, lon]`,
  trace a `route` on the second phrase, and use `"lang":"ga"` for Irish names.
  It shows a scale bar and north arrow. Natural Earth has no county lines
  inside Northern Ireland, so Ulster highlights it whole.
- Use `detail` with an authorised photo, map, drawing or diagram and a
  normalised focus point. It tracks the leader through the zoom.
- Use `film` with kick, cell, lava, section, gears, pendulum or flight_demo. Their nominal
  durations are 4, 5, 10, 6, 4, 5 and 4 seconds. A longer turn holds the last pose.
- Use `model` with name plate for an orbit around out/sculta/plate.glb.
  See [Sculta](../engines/sculta.md) to create a new part. Any self-contained
  trusted GLB in the same folder works. Use a short lowercase slug.
- For a new 3D composition import lighting, shadow, orbit, pitch, seeded
  randomness and modelling primitives from engines/kit/set.js. Reuse boot
  and football from sport.js. Compose them with flight.js to animate any
  object using initial position, velocity, gravity, time and camera.
  See engines/flight_demo.js and its JSON. All distances use metres, time
  uses seconds. Check the analytic endpoint and the frame of contact.
- For bespoke lessons keep the short Python wrapper. Put only facts,
  shot selection and timing there. The reusable part belongs in kit/.
  Never generate new geometry merely to vary a label.

## Parallel work without duplicating the lesson

One coordinator owns the brief, timing, edits, registry and delivery.
For complex work add a private jobs array. Each job has a unique name,
kind (2d, 3d, fact or education), a short anonymous goal and a test. For example

```json
{"age":"junior","jobs":[
 {"kind":"3d","name":"wheel","goal":"Track a painted point on a rolling rim.","check":"No slip. One revolution travels one circumference."},
 {"kind":"2d","name":"distance_trace","goal":"Show displacement on a scale.","check":"Use the same metres and elapsed time as the wheel."}
]}
```

Run `python factory.py split lessons/personal_topic.json`. Review the
resulting cards for privacy. Where authorised, assign each independent
card to a fresh agent without history. Run independent jobs in parallel.
Only send a shared interface, the card and approved asset paths. Keep
one owner per file. Do not delegate work that existing recipes already
solve. Use `python factory.py join out/personal_topic-jobs` to check returned files. Inspect the evidence before integrating once. Give a different critic the exported lesson.

## Promotion checklist

Parameterise the teaching action, units, colours, labels and timings where
they vary. Keep the public module free of family names, local paths, source
copies and private inputs. Test it on a second use before adoption. For
2D use @recipe with search tags, a minimal example, an invariant and all
drawing inputs. Register the module in kit/__init__.py. For 3D provide an
ES module and a deterministic example wrapper. Time must be absolute so
rendering any frame independently gives the same result. Include a short
searchable description in story.py for new film presets. Test scale,
legibility, transitions and first/middle/last poses at 390 px. A failed
prototype stays private until corrected. Update this short reference only
when the public interface changes. Require passing tests and human or
agent visual review before recommending a component. Never auto-publish.

### A check after watching

Include a `challenge` inside `practice` for a new lesson. The same fields work
as a dictionary in Python. A lesson-specific illustration is optional. Use
a registered name in challenge_art.py only when the exact picture fits.

```json
{
  "question": "A character says the room was an oven. What does this suggest?",
  "choices": [
    ["It felt very hot", "Yes. You used what you know about an oven to imagine the room."],
    ["It was a kitchen", "An oven might be in a kitchen. But the writer compared the entire room to an oven."]
  ],
  "compare": "A metaphor borrows a feature. Here the clue is heat. The words do not tell us the room’s purpose.",
  "transfer": "The playground was a freezer. What does the comparison help you imagine?",
  "reasoning": "It felt very cold. A freezer is cold, and the writer carries that idea across to the playground.",
  "replay": 0
}
```

Point replay to the zero-based worked example. The player asks for a reason
before selection and reveals the second answer only on request. It records
nothing. Rebuild existing public teaching aids with `python refresh_players.py`
only after reviewing the chapter timings and examples in cases.py.
