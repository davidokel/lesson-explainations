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

1. **Puzzle.** Something the child can predict before knowing any terms.
2. **Model one action slowly.** Show why the plausible wrong answer fails, not
   just that it is wrong. Give the learner's voice the question the child may be
   too shy to ask.
3. **Carry one visible cue** from the object or evidence, to the model, to the
   notation. Name a concept only after showing it. State where the model stops
   being true.
4. **Guided practice** with one step removed. Explain the answer and why.
5. **Transfer** the same reasoning to a fresh context. Keep a different no-notes
   question for tomorrow. A finished video is not proof of understanding.

A single good question can do two jobs. Give every question a cue and a sharper
clue as `hint="cue || next clue"`, and never reveal the answer in either. If a
previous answer from the child is available, teach the missing reasoning and
test it on a new example.

## 5. Practice that lasts

Write PRACTICE with `practice.Practice` (see `lessons/sunlight_practice.py`):
three short questions for tomorrow and three varied applications for next week,
each with a reasoned answer, plus a model explanation, the likely mistake, a
partial answer with a coaching question, and a follow-up prompt. Explain any
new terms.

## Stage and language

Spoken prompts for younger pupils, objects before symbols in primary maths,
labelled mechanisms for Junior Cycle, and course-specific applications for
Leaving Cert. Use Irish English, correct fadas and metric units, and respect the
requested language. See [TEACHING.md](../../../TEACHING.md) for the section that
matches this learner. Then continue to animate-lesson.
