# LEARNING_METHODOLOGY

The rules the app enforces. This replaces the research-phase draft of the same name; the evidence behind each rule is in `LEARNING_SCIENCE.md` from that phase. Numbers marked (judgement) are starting values with no study behind the exact figure.

## The problem being solved

You finished two Python courses about five years ago, at an 86% average, and have not used Python since your first job. The skill is gone because it was not used, which is what happens to any skill. That is not a verdict on how it was taught.

So the first job of the method is to keep what you learn in use:

1. Retrieval after a delay, on a schedule, with problems you have not seen. This is the direct answer to disuse.

Two further rules guard against a different risk, which matters more now that AI help is everywhere:

2. Support is withdrawn within each level, ending at an empty editor, so you practise composing and not only following.
3. Help is counted, and assisted solves are not evidence, so "solved" and "can do it alone" stay separate.

## One competency at a time

A competency is one thing you can do, phrased as an action: "Total and count the items of a list with a loop". There are 30 in Python fundamentals. Each level introduces exactly one and declares which earlier ones it requires.

## The level sequence

| Step | What you do | Why |
|---|---|---|
| Concept | Read 50 to 120 words, run and change the snippet | Short enough to hold in mind |
| Worked example | Run and step through a complete program | Studying a solved example beats solving cold when the idea is new |
| Predict | Type the output before running | Tracing is a skill of its own, and a wrong prediction exposes a wrong mental model |
| Guided | Fill in starter code | Support while the pattern forms |
| Independent | Write it from an empty editor | Support removed; this is the evidence |

Run and Step are locked on predict items until you answer or miss twice (judgement), so the prediction is a real one.

## Assistance

Every exercise attempt is classified:

| Class | Condition |
|---|---|
| Independent | No hints, no tutor messages, solution not viewed |
| Minor assistance | Exactly one hint or tutor message |
| Extensive assistance | Two or more |
| After viewing the answer | The reference solution was opened |

Only an independent solve of an independent or debugging exercise is evidence. An assisted solve is recorded, shown as assisted, and adds a practice task: a different problem on the same competency.

Hints come in three tiers: where to look, what construct to use, the shape of the solution without the solution. The reference solution unlocks after all three hints or three failed submissions (judgement) and asks for confirmation.

The tutor receives the task, your code, the latest test result, your status on the competency and your weak competencies. Its instructions: never write code that solves any part of the task, give one next step and one question, stay under 90 words, explain errors in beginner terms, name the misconception if there is one. It is a language model following instructions, so it can slip; the structural safeguard is that it is unavailable wherever results count.

## Status rules

```
Not introduced -> Learning        level opened
Learning       -> Practicing      any exercise solved
Practicing     -> Demonstrated    an unseen independent exercise solved with no assistance
Demonstrated   -> Mastered        solved again in the section check
Mastered       -> Review required a retention review is missed
Review required-> Mastered        practice, then an unassisted solve of a fresh problem
```

## Section checks

When every competency in a section is Demonstrated, the check opens. One unseen variant per competency, plus one cumulative item from an earlier section. No hints, no tutor, no solution, three submissions per item (judgement).

Each item is judged on its own. Solved items become Mastered immediately. Missed items go back to Practicing with a practice task, and the retake covers only those. The next section unlocks when all are Mastered.

## When you are stuck

The app does not serve the same exercise again and again.

- After three failed submissions it suggests Step, a hint, the tutor, or a different problem on the same idea.
- A practice session always opens with a shorter restatement of the idea.
- After two failures on a competency (judgement), practice also adds a second predict item and the guided exercise before the fresh problem.
- After three (judgement), it adds the recap of the prerequisite competency first, because the gap is often one step back.
- Practice always uses a variant you have seen least recently.

## Retention

Mastery starts a schedule: 1, 3, 7, 14, 30 days, then every 60.

| Review result | Effect |
|---|---|
| Solved within two submissions | Next interval |
| Solved on the third | Counted as passed, interval steps back one |
| Not solved | Review required, schedule reset, practice assigned |

Reviews use a different variant from the last one seen, are unassisted, and come first in the daily queue. A session holds at most five (judgement). The cumulative item in each section check counts as a review of that earlier competency.

## Placement

Optional, offered once at the start. One item per section, no hints, two submissions each, stops after two misses. Passing an item marks the section Demonstrated, never Mastered: you still take that section's check, you only skip its lessons.

## Projects

After sections 5 and 10. Three stages each, every stage starting from your own previous passing code. Hints and tutor are allowed, the reference solution is not shown. Projects do not change competency status; they are for combining competencies on a problem shaped like work.

## The daily queue

1. Retention reviews that are due.
2. Practice for competencies flagged as needing it.
3. The next step forward: a section check if one is ready, otherwise a project, otherwise the next level.

The first item is the one large button on the Today screen.

## What the dashboard measures

Competencies mastered, reviews due, independent solve rate (unassisted solves divided by all solved code exercises), hints per solved exercise, section checks passed, and active practice time (counted only while the lesson is open, the tab is visible and you have touched the page in the last minute).

The number to watch is the independent solve rate together with retention reviews passed. Completion percentage is deliberately absent.

## Known weak points of the method

- Each competency has three independent variants. After several reviews you will meet a variant again. By then at least a week has passed, but it is recognition risk, and more variants are the fix.
- Demonstrated needs only one unassisted solve. That is a low bar by design, because the check and the reviews follow. If checks feel too easy, raise it.
- Everything here trains writing short programs in a browser. Your target roles need an editor, a terminal, git and real APIs. This course is the foundation for that, not a substitute.
- You control the app. Nothing stops you resetting progress or reading solutions elsewhere. The rules only work if the assessments are taken honestly.

## Additions for the WGU track

**Several subjects.** One subject is selected at a time. Reviews due in any subject come before anything else, so retention does not lapse in a subject you have moved on from. When the selected subject has nothing left, the next subject in the degree order is offered.

**Maths problems.** Same sequence with the support fading in the same way: worked example, then a guided problem with the method written out, then independent problems with nothing shown. Answers are typed and graded by value, so there is nothing to recognise or guess. A typo the grader cannot read is not counted as a submission. Where an exact answer is wanted, a decimal is refused.

**Quiz questions.** Used only for competencies that are about knowing and distinguishing, such as naming the kind of AI task a problem is. One attempt, no hints, and the explanation is shown either way. A wrong answer on an independent question sends the competency to practice. Guessing is possible on any single question, which is why mastery still needs a separate question in the section check and then in spaced reviews.

**Practice assessments.** For each degree course with mapped lessons: one unseen item per mapped competency, up to 14, no help, two submissions each. Items on competencies you have mastered are scored as retention reviews. Items on the rest are scored without changing their status, so a practice assessment cannot be used to skip the levels. 80% is this app's mark for assessment-ready (judgement).

**Skipping what you know.** Each subject has its own placement check. Passing a section's item sends you straight to that section's check. Nothing is ever marked Mastered without an unassisted solve in a check.

**Course status is yours to set.** The app suggests marking a degree course Assessment ready when its mapped lessons are all Mastered and the last practice assessment was 80% or better. It never changes a status itself.
