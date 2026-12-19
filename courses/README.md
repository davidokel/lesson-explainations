# Building a guided lesson

Keep a short chapter record like [matter.json](matter.json). Reuse the visual
and the last idea from the previous lesson. Each concept has one introduction.
Direct entry needs a recap. The two published investigations use existing films
and are only the beginning of the proposed chapter.

For a private film such as `out/personal_tides-voiced.mp4`, create
`out/personal_tides-voiced.guide.json` beside it. Use the measured seconds
in the generated HTML's steps. Stop after a spoken question, before the answer.
Use the exact stop time for an existing timed pause. Keep choices short.

```json
{
  "checks": [{
    "at": 12.25,
    "concept": "Comparing negative temperatures",
    "prompt": "Which day is colder?",
    "choices": [
      ["Monday at −2 °C", "−2 is only two steps below zero."],
      ["Tuesday at −4 °C", "−4 is further below zero, so Tuesday is colder."]
    ],
    "correct": 1,
    "hint": "Start at zero on the thermometer and move down."
  }],
  "recall": ["Which is warmer, −7 °C or −5 °C?", "−5 °C is closer to zero."]
}
```

The correct index starts at zero. Use a different example for recall. Run the
same render command again with the guide present. The renderer reuses cached
media and embeds the guide before packaging and review. Keep the JSON in out/.
Open the resulting HTML and select **Start guided lesson**. Browser storage
for local files varies. Verify the exact delivery files before release.

Choose a simulation only when it makes the concept clearer. The optional
`"activity": "glass"` is specific to diffusion. For a new mechanic, implement
a scoped, accessible component like docs/glass.js with an assisted completion
callback, register it in guided.py and docs/guided.js, and test its changed
case and fallback before reuse. Keep the film independent of the puzzle.

For existing approved demos edit checks.json and recall.json, then run
`python refresh_players.py` and `node engines/check-guided.mjs`. The refresh
script reads approved public materials only. Review timing again whenever
the media change. Never add private lessons to these files or the public list.
