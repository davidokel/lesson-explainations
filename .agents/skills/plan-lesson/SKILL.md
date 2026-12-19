---
name: plan-lesson
description: Plan an accurate, memorable animated explanation for a learner in the Republic of Ireland, from Junior Infants to Leaving Certificate. Trigger on simple parent requests such as “I want my child to understand…” and use before drawing a new lesson or revising the teaching in one.
---

# Plan a lesson worth remembering

Aim for the explanation that makes a child say "oh, *that's* why", and lets
them give that reason in their own words the next day. Plans that settle for
"covered the topic" produce videos children forget. Every decision below serves
that one result.

## 1. Ask the parent, once

Use the client's structured question tool if it has one (for example
`AskUserQuestion` in Claude Code or `request_user_input` in Codex), otherwise
plain chat. Send one short batch, ask only for what is missing, and never ask
again for answers the parent or coordinator already gave. Respect "skip
questions".

Include topic and school stage if missing. Then tailor two questions to
concrete actions at that stage, each with recognisable options, **Unsure** and
free text:

1. What can they already do unaided? Offer examples from a first encounter to
   confident application. No ability labels.
2. Where do they get stuck, or what should they be able to explain afterwards?
   Offer specific misconceptions or tasks. Accept the child's own words.

Add up to three more only if they would change the lesson: purpose (exam,
understanding, catch-up), interests and preferred presentation. Apply
volunteered accessibility preferences without asking for diagnoses. Never ask
for identifying or sensitive details, about software, or for plan approval.
A preselected option is not an answer. While you wait, check the course and
tools. If answers never come, state your assumption and open with a low-stakes
prediction that tests the prerequisite.

*Why:* the parent's answers decide where the lesson starts and which mistake it
dismantles. A generic lesson to a generic child is the most common failure.

## 2. Verify the course

Check the learner's cohort, level and outcome on curriculumonline.ie and, for
exam years, examinations.ie. Watch transition dates. If a recent verified
extract in `out/` matches the cohort and outcome, reuse it. Keep the URL, date,
exact outcome and level beside it. Never invent a textbook, chapter, quotation
or mark scheme. If the sites are unreachable, say the alignment is provisional.
Put the source in the player, not the video.

## 3. Write the brief backwards

Keep a private brief in `out/`, under 200 words:

- **Final test first.** An unfamiliar question that can only be answered with
  the reasoning. Write the acceptable answer and a partial answer. If it can be
  answered by guessing a colour, repeating a phrase or remembering a screen
  position, redesign it.
- **Starting skill** from the parent, and the **tempting error** in the child's
  own form.
- **A familiar example** to open with, ideally from the child's interests.
- **One observable goal:** what the child will say or do.

Run `python direction.py AGE SUBJECT "goal"` once and keep only the relevant
lines. The parent's answers must visibly change the opening, the hardest
explanation and the final question. Skip what is mastered. For a beginner,
demonstrate the missing prerequisite. Split a whole chapter into coherent parts.

## 4. Shape the arc

The child is stuck on one idea. The video's job is to **explain it**, so well
that it clicks. It is not the whole course, a worksheet or a quiz. Ask **at
most two** questions in the video (`story.py` refuses more): usually one puzzle
to commit to a guess and one fresh case at the end. Everywhere else, teach.
Let the learner's voice ask the questions a child would ask, and answer them
straight away.

1. **Puzzle.** A real, concrete oddity the child can wonder about before
   knowing any terms ("Why is the door halfway up the wall?"). Ask for a guess.
2. **Explain, showing not telling.** Real places, objects and facts, one step
   at a time. Show why the plausible wrong answer fails. Name a concept only
   after showing it. State where the model stops being true.
3. **Carry one visible cue** from the object or evidence, to the model, to the
   notation, so each step hangs on the last.
4. **One fresh case.** The same reasoning in a new context, then the answer and
   why. Tomorrow's no-notes question lives in the practice guide.

Never build the lesson around an invented puzzle about the method (made-up
rules, imaginary clues) instead of the topic itself: the child should come away
knowing real things about the subject. Give each question a cue and a sharper
clue as `hint="cue || next clue"` that never reveals the answer. If a previous
answer from the child is available, teach the missing reasoning and test it on
a new example.

Before writing the script, read "Blockers reviewers keep finding" in
[QUALITY.md](../../../QUALITY.md). Each one has blocked a lesson more than once.
Plan the shot for every caveat, count, colour, scale and leader those lessons
needed.

## 5. Practice that lasts

Write PRACTICE with `practice.Practice` (see `lessons/sunlight_practice.py`):
one to three short questions for tomorrow (two is usually right) and at most
three for next week, often one or none,
each with a reasoned answer, plus a model explanation, the likely mistake, a
partial answer with a coaching question, and a follow-up prompt. Explain any
new terms.

Design the player's final check before scripting. It replaces extra questions
in the video, so make it count. In `practice.challenge` give a new situation,
two plausible predictions, feedback specific to each, a comparison explaining
the cause, and a further problem without options. Use kit/README.md for the
fields. Change a condition that distinguishes understanding from remembering
the film. Try the wrong answer yourself. Credit the part that makes sense, then
ask the pupil to check the assumption. Never require a child to enter personal
details or upload an answer.

## Stage and language

Spoken prompts for younger pupils, objects before symbols in primary maths,
labelled mechanisms for Junior Cycle, and course-specific applications for
Leaving Cert. Use Irish English, correct fadas and metric units, and respect the
requested language. See [TEACHING.md](../../../TEACHING.md) for the section that
matches this learner. Then continue to animate-lesson.

## Connect the lesson

Read only the relevant course path (example in courses/matter.json). Record what
the learner can already do, the idea this lesson owns, the recurring visual,
the handover and an unfamiliar later application. Open with a puzzle or
observation. Show the mechanism before naming it. Plan a decision before each
important reveal, with a plausible reason behind each wrong choice.

Use a game only if a move depends on understanding the idea and a changed
board defeats a superficial strategy. Prefer a short prediction or explanation
for straightforward recall. Never require playing to access a lesson.

For an investigation, choose a change the learner can control and name the
evidence that would change their mind. Make a second question about the same
mechanism in a new setting. Keep the initial prediction low stakes. A game
is optional. The linked earthquake and volcano examples in courses/field
show how to hand over a question across two lessons.
