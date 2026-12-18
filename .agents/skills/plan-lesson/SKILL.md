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

Offer “Unsure” for both and allow free text. Never request identifying or
sensitive details. No questions about software or approval of the plan.
While waiting, check the course and tools. Give the parent time to answer
before committing to the script. Never interpret a preselected option as
an answer. If optional answers are unavailable, say what you assume and
start with a low-stakes prediction that tests the prerequisite.

Use the answer to choose the first worked example, the reasoning step to
slow down and a new application that tests the specific difficulty. For
example, if a pupil can identify a half but counts pieces without comparing
their size, start by comparing two cuts and finish with a different whole.
For a pupil who can already explain equal shares, move to an unfamiliar
application sooner. Pass these decisions to animate-lesson.

## Choose one observable outcome

Read the user's topic and class. Infer the subject if clear. Ask for course, level,
exam year or language only if a meaningful choice depends on it. Check the
appropriate cohort's specification at https://www.curriculumonline.ie/ and any
relevant exam requirements at https://www.examinations.ie/. Check transition
dates, programmes and levels. Do not invent outcomes, chapter numbers, quotes
or mark allocations. If offline, say alignment is provisional. Give the adult
a short source link outside the animation.

Write a one-sentence goal internally. “Afterwards, the student can explain why
a larger denominator need not mean a larger amount.” For a broad chapter,
divide into coherent, independently playable parts. Cover the requested scope.

## Build a sequence that makes the thinking visible

1. Start with a concrete puzzle. Ask for a prediction with no answer visible.
2. Teach only essential vocabulary. Show a worked example, synchronising the
   key change with its explanation. Keep the reference object stable.
3. Target one likely misconception. Vary a single feature and ask what changed
   and what stayed the same. Explain the reason for the answer.
4. Remove a step and let the learner supply it. Hold a quiet gap after the
   question, then demonstrate the reasoning. For lengthy work ask them to pause.
5. Finish with an independent, unfamiliar example and a delayed reveal. Offer
   one different no-notes question for tomorrow in the reply if helpful.
   Recognition or liking a video does not demonstrate retention.

Adapt the method rather than applying an arbitrary duration. Use fewer words,
familiar objects and oral prompts for younger learners. Move from objects to
pictures to notation in primary maths. For Junior Cycle, connect observations
to a labelled model and name its limits. In Transition Year connect to a project.
For Leaving Cert, show how a command word changes the expected reasoning and
use an original exam-style application. Use Irish English, metric units and
correct fadas. Respect the requested language.

## Choose the representation

- Maths and science: preserve scale, units, quantities and causes. Distinguish
  a schematic count from a simulation. Test the worked answer independently.
- History and geography: show a time sequence, map or evidence comparison.
  Keep dates ordered and distinguish documented events from interpretation.
- Languages and English: reveal meaningful phrases in context, model one
  example and remove scaffolds for a new utterance or inference. Highlight
  evidence as it is used. Verify wording and pronunciation.
- Other subjects: animate the decision, process or relationship that matters.
  Include safe steps for practical work. Keep still scenes when movement
  would imply a false relationship.

These are design heuristics. See [Brame on video design](https://doi.org/10.1187/cbe.16-03-0125)
and [IES on worked examples, retrieval and spacing](https://ies.ed.gov/ncee/wwc/PracticeGuide/1).
Pass the sequence to the animate-lesson skill. Keep plans private unless requested.

## Required design pass

Read TEACHING.md in the repo root. Record the assumed starting skill, the likely
mistake and an observable sign of independent understanding. Select a relatable
real-world scene with an action that demonstrates the idea. Model that action
before simplifying it into a diagram, notation or vocabulary. Use an illustrated
example as specific as the birthday cake in lessons/cake.py. A label on a generic
shape is rarely enough. Check that the first question needs no unexplained terms.
Plan a prediction, explanation of the tempting wrong answer, guided practice and
a fresh application. Give each question a useful optional hint that preserves
the reasoning step for the learner. If a concept still requires a leap, add a
bridge before moving on. Use the requested course and starting knowledge to
choose depth, even when this means several short chapters.
