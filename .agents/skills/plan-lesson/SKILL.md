---
name: plan-lesson
description: Plan an accurate, memorable animated explanation for a learner in the Republic of Ireland, from Junior Infants to Leaving Certificate. Trigger on simple parent requests such as “I want my child to understand…” and use before drawing a new lesson or revising the teaching in one.
---

# Ask the parent before planning

For a new family lesson, first use the standard structured question tool
(`functions.request_user_input_async` here, or `request_user_input` where
available). Use the equivalent native question tool on other clients. If none
is available, ask in plain chat. Only ask for missing information. Respect
requests to skip questions. Never ask again when a parent or coordinating
agent has already supplied the answers.

Send one short batch. Include topic and school stage if missing. For a known
topic, tailor these two questions to concrete actions at that school stage.

1. What can they already do unaided? Offer recognisable examples from a
   first encounter through explanation or application. Avoid ability labels.
2. Where do they get stuck, or what should they be able to explain afterwards?
   Offer specific misconceptions or tasks. Accept the learner's own words.

Select up to three more questions only if useful. Ask about purpose (exam,
understanding or catch-up), familiar interests and preferred presentation.
Usually three questions suffice. Never pad the batch.
Apply volunteered accessibility preferences without asking for diagnoses.
Offer “Unsure” for both and allow free text. Never request identifying or
sensitive details. No questions about software or approval of the plan.
While waiting, check the course and tools. Give the parent time to answer
before committing to the script. Never interpret a preselected option as
an answer. If optional answers are unavailable, say what you assume and
start with a low-stakes prediction that tests the prerequisite.

## Plan once

Reuse a recent verified course extract in out/ when the cohort and outcome
match. Keep URL, date, exact outcome and level beside it. Recheck uncertain
or changing requirements. Avoid reading full specifications repeatedly.

Verify the relevant Irish cohort, level and outcome on curriculumonline.ie
and examinations.ie when applicable. Check transition dates. Never invent
a book, chapter, quotation or mark scheme. Disclose provisional alignment
when offline. Share the source outside the video.

Keep a short private brief in out/. Record one observable goal, the starting
skill, a tempting error, a familiar example and an unfamiliar final test.
Make the parent's answers change the opening, the hardest explanation and
the final question. Skip mastered steps. For a beginner, demonstrate missing
prerequisites. Split a whole chapter into coherent parts.

1. Begin with a puzzle a learner can predict before knowing the terminology.
2. Model one action slowly. Show why a plausible wrong answer fails. Give
   the learner's voice the question they may be reluctant to ask.
3. Preserve a visible cue as you move from an object or evidence to a model
   and then to notation. Name a concept after showing it. State model limits.
4. Remove one step for guided practice. Explain the answer and why.
5. Test the same reasoning in a fresh context. Reserve a different no-notes
   question for tomorrow. A completed video cannot establish understanding.

Cover diagnosis, prediction, misconception, guided application and transfer.
A single good question can do two jobs. Write PRACTICE using practice.Practice
(see lessons/sunlight_practice.py). Three short questions for tomorrow,
three varied applications for next week, answers with reasons, model
explanation, likely mistake, a partial answer with a coaching question in partial, and follow-up prompt. Explain any new terms.

Use oral prompts for younger pupils, objects before symbols for primary
maths, labelled mechanisms for Junior Cycle and course-specific applications
for Leaving Cert. Use Irish English, correct fadas and metric units. Respect
the requested language. Consult the relevant section of TEACHING.md for
age-specific guidance, accessibility and research. Continue to animate-lesson.

Select AGE and a subject using `python direction.py --help`. Run it once with
the goal, stage and subject. Keep just the relevant output in the brief.
If a previous answer is available, teach the missing reasoning and test it
on a new example. Give questions a cue and then a more specific clue in
`hint="cue || next clue"`. Never reveal the answer in either. The player
shows the second clue only on request.

Design the player's final check before scripting. In practice.challenge give
a new situation, two plausible predictions, feedback specific to each,
a comparison explaining the cause, and a further problem without options.
Use kit/README.md for the fields. Change a condition that distinguishes
understanding from remembering the film. Try the wrong answer yourself.
Credit the part that makes sense, then ask the pupil to check the assumption.
Never require a child to enter personal details or upload an answer.
