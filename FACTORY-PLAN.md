# Lesson Motion production plan

Proposed changes, starting with second-year Geography. Keep this design document out of the normal lesson prompt. A parent gives one request and gets one coherent lesson. The success test is whether the learner can explain an unfamiliar example later.

## 1. One production workflow

Keep the two existing skills behind the same natural-language entry point. Keep one creator responsible for the whole explanation. Use code for repeatable work, a fresh independent reviewer for the finished lesson and one narrowly scoped specialist only when a specific problem warrants it. No recursive delegation. Follow the active environment's delegation permissions and disclose any substitute review.

| Stage | Owner and deliverable | Decision before moving on |
|---|---|---|
| Intake | Creator via plan-lesson. Ask once with the native question tool for missing year, current independent skill and desired outcome. | Can we describe what the learner should do unaided? If unsure, open with a diagnostic prediction. |
| Evidence | Creator checks cohort, curriculum outcome, facts, model limits and media rights. Store sources, dates and licence details privately. | Is the outcome current for this learner? Flag provisional alignment. Never infer an exact textbook from a chapter number. |
| Backward design | Write the unfamiliar final problem, acceptable reasoning, a plausible wrong answer and a rescue hint first. | Can the learner solve it by guessing a colour, repeating a phrase or remembering a screen position? If yes, redesign. |
| Direction | Choose one age profile, one relevant subject guide and a visual approach per idea. Plan the hardest transition first. | Which movement lets the viewer infer the cause? Which details can disappear? |
| Prototype | Render a short, phone-sized moving proof of that transition. Check it muted and with one synthesised line. | Can a viewer follow the same object between views, identify what changes and see why? Fix here before full production. |
| Production | Creator authors one scene list and practice set. Local tools synthesise, time, render, package and check. | Check actual speech timing, model invariants, prompts, downloads and player controls. |
| Review | Independent reviewer uses the actual export and compact evidence. Creator fixes related findings together. | Verify changed scenes and neighbours. Reopen independent review only for unresolved blockers or a substantial rewrite. |
| Delivery | MP4, self-paced player, captions, transcript, practice, source note and private library entry. | Verify the correct version opens from the dashboard and earlier links still work. Never publish family material automatically. |

Use a specialist for a disputed factual point, a technically demanding reusable renderer, or an unresolved visual misconception after a prototype. Supply only the relevant crop, constraint and acceptance test. Ask for a correction or working component. Do not ask for a second lesson plan. Keep new reusable engine work separate from routine per-lesson costs.

## 2. Age and subject drive direction

Implement shared style values for type scale, line weight, contrast, label hierarchy, camera pace, diagram detail and motion. Pair each profile with one small approved example and one common failure. Choose by age first, then adapt explanation depth to prior understanding. A teenager catching up still gets teenage art direction. Respect accessibility preferences and avoid gender stereotypes.

| Irish stage | Direction and annotations | Learning action |
|---|---|---|
| Junior and senior infants to 2nd class | Familiar objects, expressive illustration, point and name, spoken prompts, minimal reading | Predict, point, count or retell |
| 3rd–4th class | Rich illustrated scenes, short labels attached to objects, introduce symbols after actions | Manipulate mentally and explain one change |
| 5th–6th class | Detailed scenes transitioning to diagrams, simple keys, units and linked terms | Compare, represent and justify |
| Junior Cycle | Editorial maps and cutaways, restrained type, anchored callouts, precise vocabulary after demonstration | Explain a causal chain and apply it to unfamiliar evidence |
| Transition Year | Documentary footage or original scenes, annotated sources, quantitative evidence | Investigate competing explanations |
| Leaving Certificate | Discipline-specific diagrams, notation, units, source provenance and explicit assumptions | Construct an independent argument or calculation at the correct course level |

Apply the profile to the thumbnail, video, titles, annotation density, dialogue, questions, player and worksheet. Keep dashboard navigation consistent. Use natural Irish school terminology. For Irish-medium work verify subject vocabulary and voice pronunciation separately.

Load only relevant drawing recipes. Geography needs accurate outlines, spatial orientation and map-to-section links. Science needs changes of scale and models with visible limits. Maths needs conserved quantities and linked objects, diagrams and notation. History needs dated sources, locations and evidence. Languages need sound, meaning and phrase-level emphasis. English needs close reading with evidence. For a new subject identify what counts as evidence and which relationship must be visible.

## 3. Shared production components

Extend the existing SCENES and PRACTICE data. Each shot can reference a learning action, visual anchor, voice phrase, camera change, annotations with start and end cues, optional question and a check. Keep the spoken text in one place. Generate timings, captions, transcript, chapter list, previews and review excerpts from the same measured speech. Support existing lessons without migration.

- In motion.py and effects.py build anchored labels, collision avoidance, contrast backplates, cutaway masks, focus cues and camera transitions. Pin labels to moving features. Reserve space for subtitles, timer and native playback controls. If a label cannot fit, recompose or sequence it. Never shrink it into illegibility.
- In visuals.py and engines/ add map projection and section-line helpers, layered terrain, depth cues and linked top/side views. Use SVG or Canvas for crisp diagrams, Three.js for important spatial changes, Manim or plotted geometry for mathematical relationships, and FFmpeg for assembly. Use licensed imagery when real appearance matters. Choose by explanatory value. No engine quota.
- In dialogue.py and voice.py keep the teacher and curious learner distinct. Use a real misconception, a follow-up and an independent explanation. Check names, Irish place names, abbreviations, units and option letters in context. Listen across speaker changes. Allow silence to inspect a result. Avoid music competing with language.
- In player.py, player.html and practice.py support inspectable diagrams, captions, replay from the prerequisite, optional pauses, progressive hints and accessible answer reveals. Keep MP4 questions usable without the player. Use shape and text alongside colour. Offer reduced motion through stable key diagrams and a transcript.
- In audit.py and review.py report clipping, overflow, label collisions, missing glyphs, quiet thinking intervals, missing media, chapter timing and stale outputs. Validate geometry or quantities where known. Separate automated warnings from checks requiring judgement.
- Generate one private library record per lesson from build metadata. Group by subject and stage, retain version links and bookmarks, and keep names and parent responses out of titles and public examples.

## 4. Timing and assessment

Use the existing 3–5 second countdown for short predictions after the voice finishes. A longer explanation gets a short choice followed by a distinct reasoning prompt and an invitation to pause. Keep the evidence visible. Give the student time to commit before the second voice speaks. Test timing at normal speed on a phone. Vary by task and reading load. No fixed video duration.

Show one worked example, remove a step for guided practice, then change the context for independent transfer. Feedback must explain the tempting error. In the player offer a cue, then a more specific hint, then a worked answer. Tomorrow ask for recall, explanation and misconception repair. Next week ask for transfer, comparison and an unfamiliar problem. Keep answers concealed or on a separate print page. Supply acceptable reasoning, partial understanding, a likely error and one short reteaching action. If the parent reports an answer, use that evidence for the next lesson. No tracking required.

Use signalling, segmenting, spatial and temporal contiguity, worked examples, retrieval and spacing as design principles. The timing and visual profiles are hypotheses to refine with learners. Useful background includes Mayer, Multimedia Learning (3rd ed.), and the IES practice guide Organizing Instruction and Study to Improve Student Learning (2007).

## 5. Pilot storyboard — Why Iceland and not Ireland today?

Second year, Junior Cycle. The learner knows lava comes out. They should predict a likely volcanic zone on an unfamiliar diagram and explain where magma forms, why and how it reaches the surface. Preserve the original 3 minute 14 second export for comparison. Check Irish geography outcomes and geology sources before production.

1. Open on Icelandic lava, then ancient basalt at the Giant's Causeway. Ask how Ireland could have evidence of ancient lava yet very different volcanic activity today. Give the learner a chance to predict.
2. Pull out to an accurate North Atlantic map. Trace the Mid-Atlantic Ridge, identify the plates on either side and locate Ireland. Mark a line through Iceland and tilt into a section along it. Maintain west and east orientation.
3. The learner asks whether any deep crack would work. Compare a crack with no magma supply against the ridge. Show mostly solid mantle. Separate making melt from giving it a route upward.
4. Track one highlighted volume of rising hot rock. Show less overlying rock, falling pressure and partial melting without added heat. Keep temperature approximately constant in the simplified demonstration. Distinguish mantle flow from escaping melt. Follow magma to the surface and name lava.
5. Show how extra magma production associated with Iceland's hotspot helps build land above the sea. A short sliding-boundary comparison tests whether all plate edges produce abundant magma. Keep hotspot exceptions brief.
6. Locate the Andes before cutting beneath the coast. Show the oceanic plate descending and releasing water that lowers the melting temperature of mantle above it. Keep the melting zone visibly separate from the slab. Rotate to an overhead view to reveal the volcanic arc.
7. Keep the original reversed-coast challenge. Remove clues that privilege the trench. Ask where to expect a volcanic chain and why. Reveal the reasoning in stages and show why the trench is a tempting error.
8. Return to Iceland and Ireland. Invite a short explanation using the map without labels. End on the learner's own causal account. Save a new ridge or island arc for tomorrow.

Use restrained typography and realistic terrain. Orange marks melt, blue plus droplet symbols mark released water, white arrows mark motion and a yellow outline tracks the current focus. Avoid signalling the correct choice in advance. Show a scale disclaimer and distinguish an illustrative cross-section from observed data.

Acceptance example for the unfamiliar coast: a correct point inland alone earns partial credit. A full answer links sinking oceanic plate, water release, melting of the overlying mantle and magma rising beneath the land. If the learner says the plates rub together and melt, replay the water-release sequence and compare it with sliding.

## 6. Cost and release rules

Keep one working context. Target a brief under 200 words, a reviewer handoff under 150 words plus local paths, and feedback under 180 words plus any blockers. These are communication targets, not total token limits. Read only the selected profile, drawing recipes and relevant source extracts. Use a small contact sheet, then short clips at the hardest transformation, question and transfer. Inspect more whenever evidence is insufficient. Never send the full chat to a fresh reviewer.

Cache verified course excerpts by cohort and date, licensed assets by content hash, speech by text, pronunciation, voice and speed, and pure shots by drawing inputs, timings, style, fonts, dependencies and renderer version. Existing clips.py can invalidate a whole drawing module. Isolate reusable painters and test invalidation before narrowing keys. Rendering saves compute. Compact evidence and avoiding duplicate reasoning save tokens.

Record actual input, cached input, output, agent calls, revision rounds, rendered seconds, cache hits and service charges when available in build.json. Keep unavailable values null. Compare a first build, a small revision and a new topic. Never infer a monetary saving from wall time. No paid APIs without authorisation.

Expand QUALITY.md with age fit, annotation accuracy, visual continuity, delayed assessment and privacy. Reject factual errors, misleading motion, exposed answers, illegible essential information, materially age-inappropriate treatment and broken delivery. Require timestamped evidence. Aesthetic refinements get one combined pass. Stop when material issues are resolved. Record anything unverified.

## 7. Implementation order

1. Preserve baseline and add compact age profiles, annotation rules, review evidence fields and cost reporting. Exercise a known lesson without regressions.
2. Prototype the map-to-section transition and pressure sequence at phone size. Verify motion, orientation, terminology and timing before building reusable helpers around them.
3. Rebuild Volcanoes end to end. Compare equivalent clips against the original with an independent reviewer. Check player, practice, PDF, captions, library links and media seeking. Keep any original sequence that teaches better.
4. Test a fresh creator with only the repository and an ordinary parent request in a contrasting subject and age band. Check whether the style and teaching change without special prompting. Use one brief review and fix reusable failures at source.
5. Update older lessons selectively after the pilot. Add new subject recipes when real lessons need them. Keep the runtime quick start short. No separate evaluation platform.
