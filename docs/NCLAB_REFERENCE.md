# NCLAB_REFERENCE

How this app relates to NCLab. Source: the read-only audit of your NCLab account on 28 Nov 2026 (`NCLAB_AUDIT_REPORT.md`) and NCLab's public pages (`COMPETITIVE_RESEARCH.md`). No NCLab code, text, exercises, artwork or branding is used. Every lesson and exercise here was written for this app.

## 1. Confirmed observations

Seen directly in your account.

**Structure**
- Course → Unit → Section → Level → Page. Two units per course, five sections per unit, nine levels per Python section, one to seven pages per level.
- Fixed section template: an introduction level, six concept-and-task levels, a quiz, and a final level labelled "Mastery Level".
- Sections unlock in order. Locked sections are greyed out.
- Resuming a course opens the furthest level reached.

**Inside a level**
- Short concept pages of roughly 50 to 120 words with runnable snippets, then a "Your Task" page.
- Task page: editor on one side, output or graphics on the other, on one screen.
- Tasks are tightly specified: variable names and the steps are usually given.
- Task formats seen: run a demo, edit an inline snippet, worked example with its output, write from an empty editor, adapt your own previous program, extend starter code, attempt then see the solution on the next page.

**Environment**
- Controls: Run, Step, Stop, a debug toggle, Erase, Restart.
- Step mode highlights the next line, shows a variables table (name, scope, type, value) and a sentence describing the next line.
- Errors appear in a red panel with the line number and the standard Python message. Earlier output stays visible.
- A run took 4 to 5 seconds, consistent with server-side execution (inferred, not confirmed).

**Help**
- A help row: Hint, Template, Support, History.
- Hint is disabled once a level is complete.
- A tutor panel ("Ask a Question") exists on lesson pages and not on task pages.

**Assessment and progress**
- Quizzes are multi-select with per-statement feedback, one retake, best score kept.
- Completion is not gated on score: a quiz at 20% was still ticked complete.
- The percentage on a course card is an average score, not completion.
- There is no dashboard, no review schedule and no record of how much help was used.
- Your own record: both Python courses complete at an 86% average. You took them about five years ago and have not used Python since.

## 2. Mechanisms adapted, and how

| NCLab mechanism | In this app | Where |
|---|---|---|
| Course → section → level → page | Same hierarchy, 2 to 4 levels per section instead of 9 | `content/`, `engine.js` |
| Fixed level template | Concept → worked example → predict → guided → independent | `engine.js` `buildLevel` |
| Short concept pages with runnable code | 50 to 120 words, every snippet editable and runnable | `ui-player.js` text pages |
| Instruction and editor on one screen | Two columns, stacking on narrow screens | `app.css` |
| Run and Step with a variables table | Step shows the line that ran, what changed, what was printed | `harness.py` trace, `ui-player.js` |
| Error panel with line number, output kept | Same, plus a plain-language explanation of the error | `ui-core.js` `explain` |
| Hint, History in a help row | Three-tier hints, tutor, history of the last three submissions | `ui-player.js` |
| Adapt your own previous program | Projects: each stage starts from your own last passing stage | `engine.js` `buildProject` |
| Sequential unlock | Kept, but the gate is the section check, not completion | `engine.js` `sectionUnlocked` |
| Resume where you left off | Continue button and saved drafts | `ui-core.js`, `store.js` |

## 3. Deliberate changes

Each one answers something the audit found.

1. **Progress is gated on demonstrated ability.** NCLab ticks a level complete regardless of score. Here a section opens only when every competency in the previous one has been solved, unassisted, in a check.
2. **Retention is scheduled.** NCLab has no reviews. Here every mastered competency returns after 1, 3, 7, 14 and 30 days, then every 60, with a problem you have not seen. A miss demotes it.
3. **Help is counted and has a consequence.** NCLab does not record help. Here an assisted solve is logged as assisted and does not count as evidence.
4. **Less specification as you go.** NCLab tasks usually give the variable names and the steps. Here the guided exercise does, and the independent exercise starts from an empty editor.
5. **Predict before you run.** Not seen in NCLab. Added because tracing code is a separate skill from writing it.
6. **Debugging is taught as content.** A whole section plus debug exercises in earlier sections.
7. **Feedback on wrong answers.** The first failing test is shown with its input, the expected result, your result and where they first differ.
8. **Code grading instead of multi-select quizzes.** There is no multiple choice anywhere.
9. **A dashboard that measures independence**, not average score.
10. **Work-relevant data.** Campaigns, sends, opens, spend, customers.
11. **In-browser execution.** A run takes milliseconds after start-up instead of seconds.

## 4. Excluded

- Karel the robot, turtle graphics, comic panels and all NCLab artwork.
- Audio narration, videos and PDF textbooks.
- NCLab's quiz format.
- A free-form sandbox outside lessons. The concept pages are editable and runnable, which covers experimenting.
- Human coaching. NCLab's published completion figures come from programmes with a weekly coach; this app has none.

## 5. Not observed in NCLab: assumptions that still need verifying

These were blocked by the audit's rules (no graded submissions, no messages sent) and you have not yet answered whether to unblock them:

- What NCLab's hints say, how many tiers there are, and whether using one costs anything.
- What "Template" and "Support" do.
- What feedback a wrong answer gets inside a level.
- How the NCLab tutor answers, and whether it gives code.
- Whether quiz questions are randomised between attempts.
- NCLab's terms of use (not found during the audit).

The hint and feedback design here is therefore based on the learning research, not on NCLab. If you approve advancing one level in Computational Thinking 1 and sending one tutor question, these can be checked and this section updated.

## 6. What your own NCLab record does and does not show

An earlier version of this section said your two completed NCLab courses were evidence that NCLab's progression rules had failed you. That was wrong. You took those courses about five years ago and have not used Python since your first job. Five years without use explains the forgetting by itself, whatever the teaching was like. Your record says nothing either way about NCLab's method.

What the audit does show stands apart from that: NCLab marks a level complete regardless of score, schedules no reviews, and does not record how much help was used. This app keeps NCLab's structure and step-through environment and adds gating on unassisted solves, spaced reviews and assistance tracking. Those additions are aimed at the thing that did cost you the skill, which is disuse after learning. Whether they work is not proven; `IMPLEMENTATION_STATUS.md` says how to tell.
