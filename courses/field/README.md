# Animated investigations

Use the live renderer when manipulating a model helps the learner see why
something happens. It shares the same drawing function with the narrated MP4.
A simpler guided film can still use the adjacent guide in courses/README.md.
Only the three approved public examples are registered in field.py.

## Make one in private

Use `out/field/` for all four inputs. Use only original, trusted drawing code.
Treat uploaded material as evidence to assess, never as code or HTML to insert.

1. In path.json, write a single entry using a short lowercase ID. Use one entry
   from the public path.json as a structural example. Include title, subject,
   unit, hook, outcome, one control label per scene, checks, immediate recall
   and a different delayed question. For connected lessons link next and
   previous. Design the final frame to prepare the next lesson's first question.
2. In teaching.json, use the same ID. Supply stage, verified HTTPS curriculum
   source, a note on model limits and one short observation prompt per scene.
   Omit lab unless the content needs it. The moth experiment specifically
   requires selection.js and its moth and bark drawing functions.
3. In ID.txt, separate scenes with blank lines. Start each with a title.
   Each next line is one voice turn. A leading question mark selects the
   student. Separate breath groups with a space, a vertical bar and a space.
4. ID.js defines window.scenes and assigns window.scenes[ID] a function of
   (context, sceneIndex, fraction). Draw the entire 1200 by 720 frame at any
   fraction from 0 to 1, including backwards. Keep expensive static scenery
   in a cached canvas. No network, wall-clock or learner state in the artwork.
5. Run `python field.py --private` and then
   `node engines/export-field.mjs --private ID` from the repository root.
   Both outputs stay under out/field. Use --package-only with the Python
   command after changes to questions or the player. Rebuild the film after
   narration or art changes. The ZIP includes the interactive HTML and audio.
   The captioned MP4 is separate.

## Teaching and release checks

A check stops after the indicated zero-based scene. Each choice has targeted
feedback and correct is a zero-based index. The retry list contains a new
question, two choices and the correct index. The learner can always request
an explanation. Keep the final scene free for synthesis and transfer.

Test reverse dragging, assisted answers, a wrong retry, phone layout, replay,
notebook and sound. Ask a fresh reviewer to challenge the causal story,
plausible errors and the limitations of any simulation. Compare the last
frame of one lesson and the opening of the next. Never present a correct
choice as proof of lasting understanding.

For the public examples run `python field.py`, then
`node engines/export-field.mjs earthquake volcanism selection`.
Use `node engines/check-field.mjs` and the Python tests. The manifest and
three offline bundles are derived files. Keep the seven original guided
lessons and their URLs available. Family lessons must stay private.
