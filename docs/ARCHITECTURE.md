# ARCHITECTURE

## Shape

A static web app with no server of its own, published as a private page in Claude. Python runs in your browser. Progress is saved in the browser and mirrored to your Claude account. The tutor uses Claude through the page host, so no API key exists anywhere in the app.

```
 Today / Course / Progress        Lesson player
        ui-core.js                 ui-player.js ── editor.js
              \                      /      \
               engine.js (rules)   runner.js  tutor.js
                    |                 |           |
                store.js         py-worker.js   page host "ask Claude"
               /        \             |
      localStorage   account      py-boot.js ── py/ (Pyodide 0.26.4)
                     database         |
                                 harness.py (run, trace, grade)
```

Plain scripts on one global `App` object. No framework, no bundler, no build step for the app itself. The only generated files are the course data and the harness string.

## Why this architecture

| Requirement | Decision | Reason |
|---|---|---|
| Real code execution | CPython 3.12 compiled to WebAssembly (Pyodide), in the browser | Real Python semantics and error messages. No server to run, pay for or secure. Runs take milliseconds. |
| Isolation | Learner code runs inside the browser's WebAssembly sandbox, in a Web Worker | It cannot reach your files or account. The worst a program can do is hang its own worker. |
| Time limits | Step limit in the harness (200,000 executed lines), plus a 10 second wall clock that terminates and restarts the worker | Two independent stops for an endless loop. |
| Deterministic grading | The harness executes the code against tests | No language model is involved in deciding pass or fail. |
| Persistent progress | Browser storage first, mirrored to a private per-user area of the page's database | Instant and offline-tolerant, and it follows your account to another device. |
| Secure API keys | There are none | The tutor calls Claude through the host page's capability; the request is made by the host, as you. |
| Low cost | Nothing is hosted | Tutor messages use your Claude plan. Everything else is free to run. |
| Extensibility | Courses are data files registered with `App.registerCourse` | A new course is a new file under `content/`. |

## Python runtime

The page host only lets a page load scripts; it blocks network requests to other sites, including the Pyodide CDN. This was confirmed in the published page: the script loaded and every data request was refused. So the runtime is bundled.

- `py/pyodide.js`, `py/pyodide.asm.js`: unchanged from the official release.
- `py/wasm-data.js`: the WebAssembly binary, gzip-compressed and base64-encoded inside a script.
- `py/stdlib-data.js`: the standard library archive, base64-encoded inside a script.
- `py/lock-data.js`: the package index as a script.

`js/py-boot.js` loads those scripts, decodes them in memory, and gives them to Pyodide through a temporary replacement of `fetch` that answers only those three file names. The replacement is removed as soon as Python has started. The same loader runs in the worker and in the main-thread fallback.

Start-up takes about 3 to 6 seconds (measured: 5.5 s in your Chrome). It starts when the page opens, so Python is normally ready before the first Run.

If the worker cannot start, the runner falls back to running Python on the main thread, where the step limit still stops endless loops. If that fails too, the header shows "Python did not start" with a Retry control, Run explains the problem, and a start-up log is kept on the Progress page and saved to your account.

## Harness (`py/harness.py`)

One file, used in two places: inside Pyodide in the app, and under ordinary CPython in the build and tests. Three entry points through `api(json)`:

- `run`: executes code, captures output, returns a structured error (type, message, line, column, source line). With `trace` it records each executed line with the variables and output at that point, up to 400 steps.
- `grade`: runs the code once per test and compares.
- `ping`.

A test can check printed output, named variables, the return value of a function call, or a combination. For programs that start with a data block, the grader swaps the data above the marker line `# ----- your code below this line -----` and reruns, so hard-coding the expected answer fails. Static checks on the syntax tree can require or forbid constructs (for example: must contain a `for` loop, must not call `sum`). Numbers compare with a tolerance of 1e-6, `True` is not accepted for `1`, and types can be checked strictly.

Any program that produces the right results passes. Solutions are never compared as text.

`input()` is disabled with an explanatory error; exercises use variables instead.

## Engine (`js/engine.js`)

Pure functions over one state object, with no access to the page. This is what makes the rules testable outside a browser.

- `record(state, course, event, now)`: applies one finished attempt and returns the assistance level and what changed.
- `buildLevel`, `buildPractice`, `buildReview`, `buildCheck`, `buildDiag`, `buildProject`: assemble sessions.
- `queue(state, course, now)`: what to do next, in order.
- `summary(state, course, now)`: dashboard numbers.

State (version 1): per-competency records (status, review stage, due date, counts, flags), per-item history, level positions, check attempts, project stages, placement results and daily totals.

## Storage (`js/store.js`)

Three documents: `main` (state), `work` (drafts and the last three submissions per exercise), `log` (the last 300 attempts). Each is written to `localStorage` immediately and to `data/users/<your id>/<name>` in the page database a moment later, one write at a time per document. A fourth, `health`, records whether Python started.

On opening: a browser with no progress takes the account copy; otherwise the newer of the two wins. There is no merge. If you practise on two devices at once, the later save replaces the earlier.

## Tutor (`js/tutor.js`)

One request per message, containing the rules, the task, your code, the latest test result, your status, the number of hints shown, your weak competencies, the reference solution marked private, and the earlier exchange on this exercise. The reply streams into the panel. Each message increments the assistance count before the reply arrives. The first use asks for your consent in the Claude interface.

## Editor (`js/editor.js`)

A transparent `textarea` over a highlighted layer. Tab and Shift+Tab indent, Enter keeps indentation and adds a level after a colon, Backspace removes a whole indent, Escape releases the Tab key for keyboard users. It was written for this app instead of using a library so that the page depends on no outside scripts.

## Content pipeline

```
content/u1.py, u2.py  --dsl.py-->  build.py  -->  app/curriculum/python-fundamentals.js
                                              -->  app/js/harness-src.js
                                              -->  tests/course.json
```

Each competency declares one exercise family: a prompt, a data template, a reference solution, a guided starter and several variants. The build expands the variants and executes everything.

## Test hooks

Two globals exist only for the tests and are never set in the published page:

- `window.__PY_ENDPOINT__`: send run and grade requests to a local CPython server instead of Pyodide.
- `window.__PY_INDEX__`: load the runtime from another folder (used with a stand-in to test worker start-up, the kill timer and failure handling).

`App.Player.current()` is a read-only view of the open session used by the walkthrough test.

## Limits of this design

- The app lives inside Claude. It is not a standalone site and has no offline mode.
- Only the Python standard library is bundled. pandas and numpy need about 20 MB more and are not included.
- No network access from learner code, by design of the host. API lessons will need recorded responses.
- No SQL engine.
- Single user. There are no accounts, roles or sharing rules beyond the page being private.

## Additions for the WGU track

**Several subjects.** Each subject is a course bundle registered with `App.registerCourse`. Section and competency ids carry a subject prefix (`pc.s2.lin`, `oo.s3.sub`, `ai.s1.fit`; Python fundamentals keeps its original unprefixed ids) so one state object holds them all. `state.focus` is the selected subject. `UI.tasks()` builds the queue: reviews from every subject, then the selected subject's own queue.

**Typed maths answers (`js/mathcheck.js`).** A small recursive-descent parser for arithmetic, powers, roots, logs, trig, pi and implicit multiplication. Four answer types: a number (compared with a tolerance, optionally required to be exact), a set of numbers (order ignored), an expression (compared with the reference at eight fixed sample points, so any equivalent form passes), and an inequality. Some parts carry a form rule, for example an expanded product may not contain brackets. No language model takes part in grading. The same file runs in the build under node, where every reference answer must be accepted and a deliberately wrong one rejected.

**Maths text.** Written between `[[` and `]]` in content and rendered to HTML with superscripts and symbols by `MathCheck.pretty`. No typesetting library is loaded; the page host blocks outside stylesheets and fonts, and this level of mathematics reads acceptably in plain notation. Calculus will strain it: integrals and limits with bounds are the point at which bundling a typesetting library becomes worth doing.

**Quiz questions.** Options are shuffled per visit with a seeded shuffle, so the position of the right answer carries no information.

**Code tests with setup.** A test's `call` may be several statements followed by one expression; the statements run, then the expression's value is checked. That is how object behaviour is tested (`b = Budget(100)`, `b.spend(30)`, then `b.remaining()`). A `require_calls` rule checks that a named function is called, used to require `super()`.

**Degree map (`content/wgu.py` → `curriculum/wgu-bsaie.js`).** The 40 courses with units, term, paraphrased competencies and, per competency, the lessons that cover it or are foundation for it. The build fails if a mapping points at a section that does not exist, or if the totals are not 40 courses and 121 units. Course statuses live in `state.wgu`, practice assessment results in `state.sims`.

**Still Python only.** The C# courses cannot be practised with code execution in this design. Options when they come up: concept and code-reading items here, with the coding done in a real .NET environment; or a C# runtime compiled to WebAssembly, which is large and unproven in this host.
