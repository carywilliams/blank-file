# IMPLEMENTATION_STATUS

As of 28 Nov 2026, second build. Published as the private page "Blank File Python Trainer" (the page title was left unchanged).

## Done

**Phase 1: learning engine**
- Lesson player with instruction, editor, output, test feedback and help on one screen.
- Real Python 3.12 in the browser: run, step-through with variables, structured errors with plain-language explanations.
- Endless-loop protection: step limit plus a wall-clock kill and automatic restart.
- Deterministic grading by execution: output, variables, function return values, swapped data, required and forbidden constructs.
- Any correct solution passes.
- Drafts saved as you type, reset to starter, history of the last three submissions.
- Progress saved in the browser and mirrored to your Claude account.

**Phase 2: Python fundamentals**
- 10 sections, 30 competencies, 190 exercises, 2 projects. See `CURRICULUM.md`.
- Exercise formats: predict the output, complete code, write from scratch, debug, function-writing with edge cases, staged business projects. "Modify code" appears as debug and project stages. Refactoring is not a separate format yet.

**Phase 3: adaptive and retention**
- Placement check.
- Six competency statuses with the transition rules in `LEARNING_METHODOLOGY.md`.
- Assistance classification and the rule that assisted solves are not evidence.
- Remediation: recap, extra predict and guided items, prerequisite recap, fresh variants.
- Section checks with a cumulative item; partial retakes.
- Retention schedule 1, 3, 7, 14, 30, then 60 days, with demotion on a miss.
- Tutor with context, limits and counting; off in every assessment.
- Daily queue and dashboard.

**Phase 4: validation**
See the next section.

## How it was tested

| What | How | Result |
|---|---|---|
| Every reference solution passes its tests; every starter fails; every alternative solution passes; every example runs | Build script, CPython 3.13 | 190 items, no errors |
| Every reference solution passes and every starter fails **on the bundled browser runtime** | Headless Chromium, real Pyodide, page policy that blocks all network requests | 132 of 132 code exercises correct |
| Engine rules: status transitions, gating, check and retake, cumulative item, retention ladder, variant rotation, placement, queue order, dashboard numbers | Node, 42 assertions | all pass |
| Learner journey: concept, run, step, endless loop, syntax error, predict, guided, wrong answer feedback, hint, assisted versus independent, practice, saved drafts, reload, section check with a miss, review, course map, progress, reset, placement, phone width | Headless Chromium on the bundled runtime, 41 checks | all pass |
| Whole course start to finish in the order the queue gives it, then five rounds of aged reviews | Headless Chromium on the bundled runtime | 42 sessions, 30 of 30 mastered, both projects done, intervals 1, 3, 7, 14, 30, 60 confirmed, 159 reviews passed, no page errors |
| Runner: worker start, kill at the time limit, restart, main-thread fallback, failure message and retry | Headless Chromium with a stand-in runtime, 10 checks | all pass |
| Tutor request contents, assisted classification after a tutor message, account save, pickup on a fresh browser | Headless Chromium with stand-ins for the Claude page capabilities, 7 checks | all pass |
| **The published page in your Chrome** | Opened the real page; ran and stepped the first example | Python 3.12.1 started in a worker in 5.5 s; Run and Step worked; header showed "Python ready" and "Synced"; a record written by the page was read back from your account storage |

Run everything with `./tests/run_all.sh`.

## Defects found and fixed during validation

1. **Python did not start in the published page.** The host blocks requests to the Pyodide CDN, and Pyodide then waits forever instead of failing. Fixed by bundling the runtime (`ARCHITECTURE.md`, Python runtime). Found only by opening the real page; local tests could not have shown it.
2. **A fresh browser ignored progress saved to the account**, and would later have overwritten it. Fixed: a browser with no progress always takes the account copy.
3. Reset could leave the old account copy in place to be picked up again. Fixed: reset writes through immediately.
4. Wrong-answer feedback did not say where the output first differed. Added.
5. Python start-up failures were silent. Added the header status, retry, and a start-up log.

## Not verified

- **The tutor with the real model.** Only the request, the counting and the error handling were tested, with a stand-in. Whether Claude reliably obeys "never write the solution" inside this app has not been observed. The first use will ask for your consent.
- **A full graded exercise in the published page.** Run and Step were exercised there; Check answer was not, to keep your record empty. It uses the same runtime and code path that passed 132 of 132 locally.
- **Account sync of real progress across two of your devices.** The connection and a write were confirmed; the pickup logic was tested with a stand-in only.
- **Safari, Firefox and the Claude mobile app.** Tested in Chromium and your desktop Chrome only. The runtime needs `DecompressionStream` (Safari 16.4 or later, Firefox 113 or later). The layout was checked at phone width; typing code on a phone was not.
- **Whether you learn.** Everything above shows the software works. It says nothing about retention. The test is the independent solve rate and retention reviews passed after three to four weeks of use.

## Not built

- Degree courses beyond the four subjects listed in `WGU_PATHWAY.md`: Calculus I is next.
- pandas, numpy or any third-party package.
- SQL execution, C# execution, a git environment.
- Refactoring exercises as their own format.
- Typeset mathematics (plain notation is used).
- Export of progress to a file.
- Merge of progress from two devices used at the same time.
- A standalone version outside Claude.

## Assumptions made without asking

- A page inside Claude rather than a hosted site, because it gives private storage and a tutor with no key to manage and nothing to pay for.
- Name and visual identity ("Blank File", teal and amber, Archivo and IBM Plex).
- 2 to 4 competencies per section rather than NCLab's 9 levels.
- All thresholds marked (judgement) in `LEARNING_METHODOLOGY.md`.
- Placement is optional and never grants mastery.
- Projects do not affect competency status.

## Open questions for you

1. The three NCLab checks still waiting for a yes or no: advance Computational Thinking 1 into Section 2 to see hints and wrong-answer feedback; send one question to NCLab's tutor; open the unread NCLab message. `NCLAB_REFERENCE.md` section 5 depends on them.
2. Which course comes next: Python for data work (files, errors, then pandas) is the recommendation.
3. After a week of use: are checks too easy, and are three variants enough.

## Next steps, in order

1. You: use it for a week. Tell me where an explanation is unclear, a test rejects a reasonable answer, or feedback does not help.
2. Verify the tutor's behaviour on real exercises and tighten its rules if it leaks code.
3. Add variants to the competencies you review most.
4. Build course 2.

## Second build: WGU degree pathway (28 Nov 2026)

**Added**
- Degree dashboard: all 40 courses and 121 units from the official guide, six statuses per course, unit totals, admission requirements, lesson mapping per published competency, practice assessments.
- Precalculus and admission prep: 9 sections, 25 competencies, 132 problems.
- Object-oriented programming in Python: 5 sections, 13 competencies, 71 exercises, 1 project.
- Introduction to AI engineering: 2 sections, 7 competencies, 36 items.
- Typed-answer maths grading, quiz questions, several subjects with a combined queue, a placement check per subject.

**Tested**

| What | Result |
|---|---|
| Build: every code solution executed; every typed answer accepted by the app's grader and a wrong one rejected; degree map totals and references checked | 429 items across 4 subjects, no errors |
| Maths grader, 36 assertions (fractions, roots, pi, sets, expressions, inequalities, unreadable input) | all pass |
| All 201 code solutions graded by the bundled Python runtime in a browser | all correct |
| Every subject start to finish in a browser on the bundled runtime, then five rounds of aged reviews | 104 sessions, 75 of 75 competencies mastered, 3 projects done, all 354 graded items solved, 397 reviews passed, no page errors |
| Degree dashboard, statuses persisting, mapping display, maths and quiz behaviour, practice assessment, phone width: 28 checks | all pass |
| Earlier suites (learner journey 42, runner 10, account storage and tutor 7, engine 42) | all pass |
| Published page in your Chrome | Degree page loads with 0 / 121 units, Python ready, account storage connected |

**Not verified in this build**
- Nobody has worked a maths problem or quiz question on the published page by hand; only the automated browser has.
- The tutor on maths problems with the real model.
- The term numbers of the standard path, which came from a scrambled table extraction. The totals are consistent, but check the PDF.
- Whether the quiz content matches what WGU's Introduction to AI Engineering emphasises. It was written from one sentence of published competency, not from course material.
- The approved precalculus providers, which the admissions page did not list where I could read it.

**Limits to be plain about**
- Four of twelve priority areas are built. Calculus I, the largest first-term course, is not.
- Mastering a subject here earns no credit and meets no admission requirement.
- Precalculus here is the algebra, functions, exponentials, logarithms and trigonometry that Calculus I leans on. It leaves out conic sections, vectors, complex numbers, matrices and most trigonometric identities, which an approved precalculus course will include.
- Each competency has three to five independent variants. Reviews will start repeating problems within a few months.

## Third build: standalone application (28 Nov 2026)

**What changed**
- The app no longer depends on Claude. It is a static site in `public/` with its own repository.
- Courses are JSON files listed in a manifest and loaded at start-up.
- Python runs from the site's own copy of Pyodide. SQL runs in DuckDB-Wasm.
- New subject: SQL foundations (3 sections, 8 competencies, 41 items), graded on shown and hidden rows.
- Supabase schema with row-level security: state, competencies, attempts, submissions, assessments, drafts. Sign-in, offline outbox, second-device pickup.
- Backup file download and restore. A self-test on the Progress page.
- Tutor moved to a server-side function that holds the model key.

**Tested locally (no network)**

| What | Result |
|---|---|
| Build: 470 items across 5 subjects; every code and SQL reference solution executed | no errors |
| Engine rules 42, maths grader 36 | all pass |
| Sign-in, wrong password, state and per-competency rows, attempts, submissions with submitted code, assessments, outbox while the database is down, second device, backup and restore, self-test, sign-out, tutor request, SQL screen and grading: 29 checks against an imitation of Supabase | all pass |
| Degree dashboard, maths, quizzes, practice assessments: 28 checks | all pass |
| Real Python runtime served as ordinary files: 201 code solutions graded | all correct |
| Every subject start to finish on the real Python runtime, then the retention ladder | 115 sessions, 83 of 83 competencies, 395 of 395 graded items, 439 reviews, no page errors |

**Not verified**
- **DuckDB in a real browser.** The workspace has no network, so SQL tests ran against SQLite as a stand-in. The DuckDB loading code and the conversion of its results are untested until the site is opened in a browser with a connection. The self-test on the Progress page checks it in one press.
- **A real Supabase project.** Sync was tested against a local imitation of Supabase's HTTP interface, written from its documented behaviour. The schema file has not been run on a real project.
- **The tutor function.** Written, not deployed, not run.
- **The live site.** Nothing has been deployed yet; see the deployment status at the top of `OPERATIONS.md` once it is.
- Safari and Firefox.

## Deployment (28 Nov 2026)

Live at https://carywilliams.github.io/blank-file/ from the public repository `carywilliams/blank-file`, published by GitHub Actions on every push to `main`.

**Verified on the live site, in Chrome on Windows**
- The five subjects load from the curriculum manifest.
- Python 3.12.1 starts in a worker in about 5 seconds.
- DuckDB 1.29.0 starts and runs queries. This closes the largest open item above: SQL had only been tested against SQLite.
- The built-in deep self-test graded all 201 Python and all 30 SQL reference solutions correctly, SQL on both the shown and the hidden rows.
- With real DuckDB: a query fitted to the visible rows fails on the hidden rows; a wrongly ordered result fails; aliases and a differently written correct query pass; a query error shows DuckDB's message; a `DROP` statement is refused.

**Still not verified**
- No database is configured, at your choice, so sign-in and sync have only been tested against the local imitation. Progress on the live site is saved per browser.
- The tutor function is not deployed.
- Cloudflare Pages is not set up.
- Phones, tablets, Safari and Firefox: nobody has opened the live site on them yet.
