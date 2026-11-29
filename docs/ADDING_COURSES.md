# ADDING_COURSES

Courses are data. The app reads `public/curriculum/index.json`, then each file it lists. Nothing in `public/js/` knows any course by name.

There are two ways to add or change one.

## A. With the authoring tools (recommended)

The files in `content/` generate the JSON and refuse to build anything unsolvable.

1. Copy the closest existing subject as a starting point:
   - code exercises: `content/oop.py`
   - typed maths answers: `content/precalc.py`
   - quiz questions: the first section of `content/ai_intro.py`
   - SQL: `content/sql_foundations.py`
2. Give the course a new id and a short unique prefix: `dsl.new_course("calc-1", "Calculus I", "...", prefix="c1", subject="math")`. The prefix keeps competency ids unique across subjects, and progress is stored by those ids.
3. Add the module name to `MODULES` in `content/build.py`. Position in that list is the position in the subject switcher, unless the degree map's `TRACK` in `content/wgu.py` says otherwise.
4. To show it on the Degree page, add references to it in `content/wgu.py` (`covers` or `foundation` on the relevant competencies).
5. `python3 -I content/build.py`, then `sh tests/run_all.sh`, then commit and push.

What the build checks, and fails on:

| Kind | Checks |
|---|---|
| Code | The reference solution passes its tests; the starter does not; alternative solutions pass; example code runs |
| Maths | The app's own grader accepts the reference answer and rejects a wrong one |
| SQL | The reference query runs on the shown and hidden rows; the hidden rows give a different result, so a hard-coded answer cannot pass |
| All | At least three independent variants per competency; exactly three hints; prerequisites exist; degree-map references exist |

### Building blocks

```python
a = dsl.Author(course)
a.unit("u1", "Unit title")
a.section("Section title", "One-sentence goal.")

a.comp(key, title, recap=..., recap_code=..., pages=[(kind, title, markdown, code)], predicts=[code, ...],
       fam=dict(title, prompt, solution, guided, calls or data, hints=[3], explain, variants=[dict, ...]))   # Python
a.mcomp(key, title, recap=..., pages=[(kind, title, markdown)], fam=function, variants=[dict, ...])          # maths
a.qcomp(key, title, recap=..., pages=[...], questions=[(prompt, [options], correct_index, explanation)])     # quiz
a.dataset(name, shown_sql, [hidden_sql], about_markdown)                                                     # SQL data
a.scomp(key, title, db=name, recap=..., recap_sql=..., pages=[(kind, title, markdown, sql)], fam=dict(...))  # SQL
a.project(key, title, intro, stages=[...])                                                                   # chained code project
```

The first variant of a family becomes the guided exercise; the rest are the independent pool used by levels, practice, checks and reviews. In text, wrap maths in `[[` and `]]`, code in backticks.

## B. By writing JSON directly

Add a file to `public/curriculum/` and one entry to `index.json`:

```json
{ "version": 1,
  "courses": [ { "id": "pre-calc", "file": "pre-calc.json", "title": "Precalculus and admission prep" },
               { "id": "my-course", "file": "my-course.json", "title": "My course" } ],
  "degree": "wgu-bsaie.json" }
```

A course file has this shape (see any existing file for a full example):

```json
{ "id": "my-course", "title": "...", "blurb": "...", "subject": "code | math | concept | sql", "sep": "# ----- your code below this line -----",
  "units":    [ { "id": "u1", "title": "...", "sections": ["mc.s1"] } ],
  "sections": [ { "id": "mc.s1", "n": 1, "title": "...", "goal": "...", "comps": ["mc.s1.first"], "project": null } ],
  "comps":    { "mc.s1.first": { "id": "mc.s1.first", "n": "1.1", "section": "mc.s1", "title": "...", "prereqs": [], "recap": "...", "recapCode": "",
                                  "pages": [ { "t": "concept", "title": "...", "md": "...", "code": "" } ],
                                  "predicts": [], "guided": "mc.s1.first.g", "debug": null, "pool": ["mc.s1.first.v1", "mc.s1.first.v2", "mc.s1.first.v3"] } },
  "items":    { "mc.s1.first.g": { "id": "mc.s1.first.g", "comp": "mc.s1.first", "kind": "choice", "role": "guided", "title": "...", "prompt": "...",
                                    "options": ["...", "...", "..."], "correct": 0, "explain": "...", "hints": [] } },
  "projects": {}, "datasets": {},
  "diag":     [ { "section": "mc.s1", "item": "mc.s1.first.v3" } ] }
```

Item kinds and their extra fields:

| `kind` | Fields |
|---|---|
| `write` | `starter`, `solution`, `spec` (tests), `hints` (3), `explain` |
| `predict` | `code` |
| `answer` | `parts`: list of `{type: number|set|expr|ineq|text, answer, label, exact?, tol?}`, `method`, `hints`, `explain` |
| `choice` | `options`, `correct`, `explain` |
| `sql` | `db` (a key of `datasets`), `starter`, `solution`, `ordered`, `hints`, `explain` |

`role` is `guided`, `independent`, `debug`, `predict` or `project`. Only `independent` and `debug` items count as evidence.

Hand-written JSON is not checked by anything until you load the site, so prefer route A for anything with code.

## Rules that keep progress intact

- Never change the id of a competency or item once you have progress on it. Progress is keyed by id.
- Adding sections, competencies and variants is always safe.
- Removing a competency leaves its old record in your state, where it is ignored.
