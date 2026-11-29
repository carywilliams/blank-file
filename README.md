# Blank File Trainer

A private, single-user training app for programming and mathematics, organised around preparation for the WGU B.S. in AI Engineering. It teaches one small competency at a time, makes you write and run real code, grades it by executing it against tests, and only counts a competency as yours when you have solved an unseen problem with no help. Then it brings the competency back 1, 3, 7, 14 and 30 days later with a different problem.

The name is the goal: being able to start from a blank file.

## Using it

Open the published page in Claude (it is private to your account). The first screen has one primary button. Press it.

- **Today**: what to do next, the rest of today's queue, a subject switcher, and six numbers that describe independent ability. Reviews due in any subject come first.
- **Degree**: the 40 WGU courses with a status you set for each, how the lessons here map to each published competency, and practice assessments.
- **Course**: the section map of the selected subject. Later sections stay locked until the section before is passed.
- **Progress**: every competency with its status, recent attempts, and system information.

Inside a level, the left side is the instruction and the right side is the editor, output and feedback.

| Control | What it does |
|---|---|
| Run | Runs your code and shows output and errors. Not graded. |
| Step | Runs one line at a time with a variables table and a sentence saying what the line did. |
| Reset | Puts the starting code back. |
| Check answer | Runs the tests. This is the only thing that is graded. |
| Hint 1 of 3 | Three progressively more specific hints. Each one is counted. |
| Tutor | Asks you questions and points at the next step. It is instructed not to write the answer. Each message is counted. |
| History | Your last three submissions for this exercise. |
| Reference solution | Appears after all three hints or three failed tries. Viewing it means the solve does not count. |
| Try a different problem | Appears after three failed tries. Swaps to another variant of the same competency. |

Hints, tutor and solutions are switched off in section checks, retention reviews and the placement check.

Your unfinished code is saved as you type and restored when you come back.

Maths problems replace the editor with answer boxes. Type fractions as `3/4`, powers as `x^2`, roots as `sqrt(2)` and pi as `pi`. Hints, the tutor and a worked solution work the same way and are counted the same way. Quiz questions allow one attempt.

## What counts

| Status | Meaning |
|---|---|
| Not introduced | Not started. |
| Learning | Level opened. |
| Practicing | Something solved, but not yet an unseen problem without help. |
| Demonstrated | One unseen problem solved with no hints, tutor or solution. |
| Mastered | Solved again, unassisted, in a section check. Retention reviews are now scheduled. |
| Review required | A retention review was missed. Practice is assigned before it counts again. |

A solve with one hint or tutor message is "minor assistance", with more it is "extensive assistance", and after viewing the solution it is "after viewing the answer". None of those moves a competency to Demonstrated.

## Project layout

```
app/                    the published app (no build step, plain scripts)
  index.html
  css/app.css
  js/engine.js          competency, assistance, retention and queue rules (pure logic)
  js/mathcheck.js       grades typed maths answers and renders maths text
  js/ui-degree.js       the WGU degree dashboard
  js/store.js           saving: browser first, mirrored to your Claude account
  js/runner.js          starts Python, runs and grades code, enforces time limits
  js/py-boot.js         loads the bundled Python runtime
  js/py-worker.js       runs Python off the main thread
  js/editor.js          code editor with highlighting
  js/tutor.js           tutor rules and prompt
  js/ui-core.js         Today, Course and Progress screens
  js/ui-player.js       the lesson and exercise player
  js/harness-src.js     generated: the Python harness as a string
  curriculum/           generated: one file per subject, plus the WGU degree map
  py/                   bundled Python runtime (Pyodide 0.26.4, Python 3.12)
py/harness.py           runs and grades learner code (same file in the browser and in the build)
content/                curriculum source and the build script
tests/                  engine tests and four browser test suites
```

## Changing content

Subjects live in `content/precalc.py`, `content/u1.py` and `content/u2.py` (Python fundamentals), `content/oop.py` and `content/ai_intro.py`. The degree map is `content/wgu.py`. Edit, then:

```
python3 -I content/build.py     # executes every solution, starter and example; fails on any error
./tests/run_all.sh              # engine rules plus the browser suites
```

The build refuses to produce a course if a reference solution fails its own tests, a starter already passes, an alternative solution is rejected, or an example does not run.

## Documents

- `NCLAB_REFERENCE.md`: what was observed in NCLab, what was adapted, what was changed and why.
- `LEARNING_METHODOLOGY.md`: the rules the app enforces.
- `WGU_PATHWAY.md`: the degree's 40 courses, admission requirements, lesson mapping and what is not built.
- `CURRICULUM.md`: every subject, level by level.
- `ARCHITECTURE.md`: how it works and why it is built this way.
- `IMPLEMENTATION_STATUS.md`: what is done, what was tested and how, what is not done.

## Third-party software

`app/py/` contains Pyodide 0.26.4 (CPython 3.12 compiled to WebAssembly), from the official release `pyodide-core-0.26.4.tar.bz2` on github.com/pyodide/pyodide, redistributed under the Mozilla Public License 2.0. CPython itself is under the PSF licence. Fonts (Archivo, IBM Plex Sans, IBM Plex Mono) load from Google Fonts under the SIL Open Font License.
