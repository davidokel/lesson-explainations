# Connected lessons for Irish schools

## The experience we want

> A learner should leave a lesson able to explain something that puzzled them at the start. A week later, give them a different example and see what they can work out.

**Start with a mystery.** A student opens Science on their phone. A cold drinks can sits on a table. Droplets appear. The student chooses where they think the water came from. If they suspect a leak, the next shot shows an empty sealed can, cooled in the same room. Droplets appear again. What explanation still fits?

**Make the website the classroom.** Alternate short, narrated scenes with decisions that influence the next scene. Keep the last useful frame in view. Let the student replay, ask for help, compare evidence and continue at their own pace. Keep a downloadable film and a self-contained offline player.

**Give the chapter a purpose.** Over six investigations, the student builds a model of matter that explains the can, a spreading dye and eventually a new problem. Each investigation adds something useful to their illustrated notebook.

**Keep the parent experience simple.** A parent describes the topic and school year. Ask a brief structured question about what the learner can already explain and what is confusing. Recommend an entry point, with a short refresher available. A family should never have to choose a rendering engine or run a team of agents.

**First decision.** Build one fully interactive diffusion lesson and a short link from the particle model. Test the entire experience before commissioning six films. Keep the current library available throughout.

This is a product and engineering proposal based on main at b210304. It complements FACTORY-PLAN.md. Keep this long document out of routine lesson prompts.

## One chapter, six investigations

> Give each new idea a home. Bring it back later for a reason. The sequence below is a proposed teaching order for Junior Cycle Science.

**1 · What counts as matter?** Compare a ball before and after adding air. Establish that air takes up space and has mass. End with the question of what fills the apparently empty space inside a can. Save particle motion for the next encounter.

**2 · What is inside the can?** Move from the familiar can into a clearly labelled model. Follow one particle, then reveal its neighbours. Establish motion and spacing. Ask whether the particles themselves grow when the model is magnified.

**3 · Why can we squeeze a gas?** Compare sealed syringes containing air and water. Use the same camera and scale to connect spacing and arrangement with the behaviour of solids, liquids and gases. Show particles vibrating in a solid.

**4 · Where do the droplets come from?** Return to the sealed can. Compare cold and room-temperature surfaces in humid air. Connect cooling with condensation. Use a misted mirror to test the idea. Distinguish invisible water vapour from visible droplets.

**5 · Why does dye spread?** Reuse random motion. Count crossings in equal volumes to explain net movement. Show that movement persists after mixing. Leave selective membranes for biology.

**6 · Can your model solve a new case?** Ask the learner to explain droplets on the underside of a cool saucepan lid and predict how dye spreads through still water in a narrow tube. Let them choose a diagram and justify it before seeing a worked explanation.

**Bridge into biology.** Later, recall the crossing animation when teaching oxygen exchange. Introduce the membrane and partial pressure conditions appropriate to that lesson. Mark where the simpler model stops applying.

## How the lessons remember each other

> A fresh creator needs a small, reliable record of what came before, what this lesson adds and what the next lesson needs.

**Course map.** Keep stable IDs for each concept, its first teaching lesson, prerequisites and later uses. Distinguish required knowledge from optional connections. Map to verified Irish curriculum outcomes, recording the source, stage and version. Confirm a textbook edition before claiming a chapter match.

**Chapter brief.** Record the central mystery, lesson boundaries, likely misconceptions and the final unfamiliar task. For every handover, specify the last picture, the idea the learner should carry forward and the opening question of the next lesson.

**Visual reference.** Save the can model, material colours, camera positions, particle symbols, scale labels, narrator and questioning voice as reusable assets and settings. Assign consistent meanings to colours and pair them with shape, labels or motion. Use a new setting when testing transfer.

**Worked handover.** Lesson 2 ends on a single highlighted particle tracing a jagged path. Lesson 5 opens on that same path and asks whether the particle has a destination. The camera widens to reveal a crowded side. A learner arriving directly can open a short motion refresher and return to the same frame.

**After publication.** Generate a compact record of what was actually taught, the examples, vocabulary, available replays, asset versions and unresolved questions. A later edit should flag dependent handovers for review. Check for broken links, cycles in prerequisites, duplicate introductions and unexplained terms.

**Keep the context small.** Supply the author with the current brief, relevant prior outcomes, the next handover and matching assets. A complete course history stays outside the prompt. Standalone lessons can declare their assumptions and join a course later.

## A question that changes the film

> The student has watched a drop of dye spread through still water. The last frame shows an evenly coloured glass. “What would we see if we could follow one dye particle now?”

**Choice A · It has stopped.** Keep the glass visible and zoom through its surface. Light up one moving particle. Ask what changed when the camera moved closer. The learner can toggle between the still-looking glass and the moving model.

**Choice B · It keeps changing direction.** Follow the path, then show other particles crossing an imaginary line both ways. Ask why the two sides can stay about equally coloured.

**Choice C · It moves towards one end.** Trace three paths at once. Invite the learner to compare directions. Show the difference between one particle’s path and the overall spread of a large group.

**Rejoin.** Return to the same glass. Reveal a counter for each direction. Counts fluctuate. Across many observations with an even distribution there is no sustained net flow. Ask a fresh question about two connected chambers. Record whether help was used.

**Interaction rules.** Pause before the reveal. Require a choice or an explicit “Show me how” action. Replay only the relevant scene and return to the question. Play, seeking, refresh and full-screen exit must preserve the pending question. Never reveal the answer through captions or a thumbnail.

**Avoid the guessing loop.** After a misconception, give a visual explanation and a different check. After a further struggle, demonstrate the reasoning, let the learner proceed and revisit later. Keep all choices available on a new attempt. A prediction is a starting idea and carries no penalty.

**On a phone.** Keep the frame and choices together, with one clear next action. Support keyboard, screen reader, captions, large text, reduced motion and a tap alternative to dragging. If autoplay fails, offer a visible play button.

## Make the picture do the explaining

> Borrow the first-principles approach of 3Blue1Brown. Let a familiar situation create a puzzle, develop one visual model and introduce the formal language once it has a job to do.

**Begin with the contradiction.** Dye spreads in a preferred direction overall. Individual particles move randomly. How can both be true? Let the second voice ask what a curious student might ask. Leave quiet space for a response.

**Build the model in view.** Start with a real-looking glass. Follow one particle, pull back to ten, then add a dividing line. In equal volumes, start with eight on the left and two on the right. In one possible interval three cross right and one crosses left. The new counts are six and four.

**Make it an experiment.** Let the learner run several trials, reverse the crowded side and compare counts. Show an occasional reversal. With many particles and equal crossing chances per particle, more crossings are expected from the crowded side. Introduce concentration, net movement and diffusion here.

**Maintain object identity.** Give important objects stable names and saved states. Animate camera, emphasis and representation changes so the learner can follow the same object from cinematic scene to diagram to interactive model. Label simplifications. Remove decorative motion during difficult reasoning.

**Choose the medium per scene.** Use Three.js for spatial structure, Sculta where solid modelling helps, SVG or Canvas for manipulable diagrams, and existing Python tools for rendered sequences. Trial Manim on a mathematical transformation if it improves clarity or reuse. Match the final frame to the interactive starting state.

**Adapt to the learner.** Primary learners can point, sort or tell a story with spoken prompts. Junior Cycle learners can predict and explain mechanisms. Leaving Certificate learners can interpret data, derive relationships and tackle unseen exam-style tasks. Adapt vocabulary, annotations, sound and art direction together.

## A little game, with a purpose

> Make the reward a new ability to see, test or explain something. Let curiosity carry the learner through a chapter.

**A map of discoveries.** Show six illustrated stops. A short progress strip shows where the learner is in this investigation. Completed scenes fill in the map. All lessons stay accessible, including direct links for homework.

**A field notebook.** Each investigation adds a useful picture the learner can reopen. After diffusion, a tiny glass replays their particle experiment. Its caption reads “I can explain why the colour stays even while particles keep moving.” Offer a blank version for recall before showing the caption.

**Tools as rewards.** After the first prediction, reveal a particle tracker. After comparing two paths, reveal a crossing counter. Everyone receives these tools through participation, including learners who need a worked example. Let them explore a bonus experiment at the end.

**A chapter mystery.** Combine two earlier ideas in a new situation. Give specific feedback such as “You used the empty can to rule out a leak.” A later successful application adds a small mark to the relevant notebook page. Replaying easy questions cannot earn repeated marks.

**Keep it age-appropriate.** Younger children might collect illustrated observations with Pip. Older students might prefer a clean investigation log, optional challenges and an understated course map. Make celebrations brief, optional and compatible with reduced motion.

**Protect motivation.** No lives, public rankings, speed bonuses, missed-day penalties or locked explanations. Hints are free. Separate finishing a lesson from evidence of understanding. Keep a quiet mode that hides rewards without changing what can be learned.

**First release.** Ship the map, notebook and one useful interactive tool. Watch whether students experiment and explain more, or simply chase completion. Remove rewards that distract from the idea.

## Remembering and revisiting

> The dashboard should answer three questions. Where was I? What can I try now? What is worth revisiting?

**Continue learning.** Restore the exact scene, pending choice or worked explanation. Show the subject, chapter, current investigation and a short reason to return. Offer the previous example, next lesson and a route back to the subject library.

**Quick revision.** Offer up to three short prompts from previous lessons. Start with a fresh example on a later day and revisit about a week later as an initial schedule. Prioritise concepts that needed support. Delay the next check after independent success. Let learners defer without penalty.

**Keep separate evidence.** Watching records exposure. A supported response records practice. An unaided answer records one success. A new context records application. A later unaided answer records recall. Keep the item and concept versions so repeated attempts on the same question cannot masquerade as transfer.

**Example.** On Monday a learner needs the tracker to see that particles keep moving. On Tuesday they predict movement inside an evenly coloured tube unaided. The next week, ask them to explain what a sensor detects on either side of a mixed tank. Show the evidence in plain language.

**Make room for explanation.** Ask for a spoken or drawn answer before revealing a model response. Offer a parent a short guide to what counts as a good explanation and what to ask if it is incomplete. Label self-checks separately. The site cannot judge an unrecorded explanation.

**Family privacy.** Start with account-free progress saved in this browser. Offer separate local slots on shared devices, a guest option and a clear reset control. Store minimal evidence. Avoid names, voice recordings, uploaded work and behavioural analytics. Explain that clearing storage can erase progress and devices do not sync. Lessons must still work when storage is unavailable.

## One source for every format

> Keep GitHub Pages and the current rendering investment. Build one shared player and compile a guided website, an offline package and a linear film from the same lesson definition.

**Authoring.** Add a versioned course index and chapter briefs alongside existing lessons. Compile stable scene IDs, media ranges, still frames, captions, prompts, choices, explicit correct answers, feedback, support paths, concept IDs and rejoin points into a small manifest. Separate open predictions from scored checks.

**Player.** Move shared behaviour out of docs/library.js, docs/challenge.js and player.html into one runtime. Track the current activity, pending response, replay target and saved progress. Use existing media ranges where cuts are clean. Split or re-render clips where narration or a baked-in timer gives the answer away.

**Build checks.** Validate routes before release. Reject missing assets, ambiguous correct choices, inaccessible alternatives, unintended loops and branches that never rejoin. Never infer correctness from feedback wording. Keep older lessons playable through an adapter until they have authored choices.

**Delivery.** Load the current scene and likely next scene first. Offer lightweight stills or rendered alternatives when graphics are unsupported. Bundle local media and data for offline use. For MP4, follow a narrated worked path with a brief visible thinking cue and an explanation. Preserve existing links and downloads.

**Reusable activities.** Begin with picture or text choices, replay and a particle tank. Then add selection, sorting, construction and comparison. Each component should supply an example, keyboard behaviour, a fallback, a reset action and a way to report learner decisions.

**Future subjects.** Cut and rearrange equal cake portions, move tectonic plates, trace blood flow, inspect a historical artefact or highlight evidence in a poem. Where several readings are defensible, compare evidence against a worked interpretation.

## Delivery and release decisions

> Prove the experience in one connected pair of lessons. Expand once the student can move smoothly from seeing to predicting to explaining.

**1 · Define the connecting thread.** Verify the six outcomes against Irish curriculum sources. Write the chapter map, concept records, shared visual references and the handover from particle motion to diffusion. Check both direct entry and entry from the previous lesson.

**2 · Build the smallest complete lesson.** Implement one shared player, three meaningful decisions, a targeted explanation, the particle experiment, notebook entry and delayed question. Verify every answer path, help, replay, resume and an offline run. Keep the old player available during migration.

**3 · Test with learners.** With parent permission, observe a small voluntary trial. Ask what they expected, where they got stuck and what the picture meant. Try a fresh problem immediately and another later. Compare with the existing lesson where practical. Treat a small trial as design feedback. Report uncertainty.

**4 · Complete the chapter.** Refine the weakest explanations first. Add the other investigations, chapter mystery, map and revision queue. Test on a physical iPhone in Chrome and Safari, desktop keyboard, a slow connection and a device with reduced motion. Check older URLs and existing downloads.

**5 · Prove reuse.** Give a fresh agent a parent-style request for a fractions lesson. Check whether it can reuse the player, interactions, visual tools and evidence model. Record new code, render time, cache reuse and token usage where available. Expand only where the new subject reveals a real gap.

**How the team works.** Keep the existing planning and animation skills. One coordinator owns the story. Delegate narrow specialist tasks when useful. Require one independent reviewer to try incorrect choices, challenge the content, inspect visual continuity and test transfer before release. Fix and recheck blockers.

**Ready to publish.** No answer leaks, dead ends, private data or broken handovers. Every core idea has an unfamiliar check. Preserve the public demo allowlist and separate family work. Report what was tested, what remains unverified and any limitations on learning claims.

## The stained-glass workshop

> The dye tank from the film becomes playable. Three glass panels should glow the same shade. Two gates connect them. Can you repair the window without adding a single drop of dye?

**Learn the controls.** Tap a gate to connect two chambers through a dye-permeable screen. Water volumes stay fixed. In a practice round, open the screen and watch particles cross both ways. Speed up the wait to see the average shade settle. Reset freely.

**Set the puzzle.** Three adjacent panels hold 2, 1 and 4 equal volumes of water, with 6, 0 and 8 units of dye. Aim for 2 units per volume. Work out which panel already matches and keep its shade unchanged. Mark which way the dye will spread overall and open just one gate.

**Reveal the solution.** Open the left gate. The left panel has more dye per volume than the middle, so the net spread is towards the middle. Six units shared across three volumes give 2 per volume. The panels now hold 4, 2 and 8 units. The pattern lights up, and the tracker shows particles still moving.

**Let mistakes teach.** Opening the right gate draws dye from the protected panel. Show its pattern fading. Offer a grid dividing each tank into equal volumes, then let the learner rewind. Judge the predicted average, never a lucky fluctuation or the speed of a tap.

**Change the rules of thumb.** On the next window use volumes 1, 4 and 1 with dye amounts 2, 6 and 4. Hide the colours until the gates open. Let the learner identify the panel to protect. This time the right gate must open and dye spreads from 4 towards 6. The smaller chamber is more concentrated. Ask the learner to show why using the grid.

**Check for shortcuts.** Mirror layouts, vary quantities and sometimes start balanced with a “Leave both shut” option. In a final round hide the colour cue and ask the learner to build a balanced window from dye tokens. Offer an accessible numeric view. Record assisted clears separately from independent solutions.

**Design rule for future games.** Name the idea, the move it makes possible and a new board that defeats a superficial strategy. Reviewers should try to win without understanding. For fractions, tile unequal cake orders. For history, reconstruct a timeline from conflicting dated clues and justify each placement.
