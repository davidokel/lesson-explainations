# Turn a family request into a lesson

In this repository, a parent saying “I want my son to understand X, he's in
Y” is asking for a **finished narrated video and a self-paced player**. They
do not need to say “video”, name a skill, choose software or write a brief.
Follow explicit requests for other formats, silent animation, explanations,
questions about the repo or development work instead.

1. Extract the concept, school stage and any clues to the learner's thinking.
   Before planning, run the parent check-in in plan-lesson using the standard
   question tool. Bundle missing essentials with the learning questions.
   Skip answered questions. No names or school details.
2. Use [plan-lesson](.agents/skills/plan-lesson/SKILL.md) with
   [TEACHING.md](TEACHING.md). Adapt vocabulary, depth, examples and checks
   to the learner. If prior knowledge is unknown, teach through a diagnostic
   and a worked example. Never put personal details in the output.
3. Use [animate-lesson](.agents/skills/animate-lesson/SKILL.md) and
   [TOOLS.md](TOOLS.md). Choose the best available medium per teaching step.
   The sample artwork and Python renderer are starting points. Choose a
   different engine, or mix engines, whenever it explains the idea better.
4. Render and run the mandatory adversarial review in animate-lesson before delivery.
   Use a fresh independent reviewer when available and permitted. Fix and recheck findings.
   Prefer narration unless the family
   requests silence. Use a suitable voice for the language. If voice tools
   fail, still deliver a complete silent lesson and disclose the limitation.
   Return the MP4 first, then a player bundle, a brief note on what to check
   tomorrow and the course reference. Keep implementation details out of
   the family response unless requested.

Use a new generic filename. Keep custom material in ignored local storage
such as out/ or lessons/personal_*.py. Never commit private requests, source
uploads, generated family lessons, credentials or models. Only the two
authorised generic demos belong in docs/. Preserve them during family work.
