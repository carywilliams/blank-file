# Blank File Trainer

**Live site: https://carywilliams.github.io/blank-file/**

A competency-based trainer for programming, SQL and mathematics, organised around preparation for the WGU B.S. in AI Engineering. It is a standalone website: it does not need Claude, a server of your own, or a build step.

You learn one small competency at a time, write and run real code, and are graded by execution. A competency counts only when you solve an unseen problem with no help, then again in a section check, and then at 1, 3, 7, 14 and 30 days.

## What is in it

| Subject | Sections | Competencies | Items | Runs on |
|---|---|---|---|---|
| Precalculus and admission prep | 9 | 25 | 132 | typed maths answers, graded by value |
| Python fundamentals | 10 | 30 | 190 | Python 3.12 in the browser (Pyodide) |
| Object-oriented programming in Python | 5 | 13 | 71 | Python 3.12 in the browser |
| Introduction to AI engineering | 2 | 7 | 36 | quiz questions and Python |
| SQL foundations | 3 | 8 | 41 | DuckDB in the browser |

Plus a degree dashboard for the 40 WGU courses, with a status per course and the lessons mapped to each published competency.

## Quick start

```
python3 tests/server.py 8765        # then open http://127.0.0.1:8765/
```

Any static file server works (`python3 -m http.server -d public 8765`). Opening `public/index.html` straight from disk does not, because browsers block loading the course files that way.

## Layout

```
public/                 the website. This folder is what gets deployed.
  index.html, config.js, manifest.webmanifest
  css/app.css
  js/                   engine, storage, runners, player, screens (plain scripts, no framework)
  curriculum/           one JSON file per subject, index.json (the list), wgu-bsaie.json (degree map)
  py/                   Pyodide 0.26.4, the Python runtime
content/                curriculum sources (Python) and the build script that writes public/curriculum/
py/harness.py           runs and grades Python code; the same file runs in the browser and in the build
supabase/               database schema and the tutor function
tests/                  engine tests and browser suites; server.py is also the local dev server
docs/                   everything else
```

## Documents

- `docs/OPERATIONS.md`: run locally, deploy updates, set up and maintain the database, back up progress, switch the tutor on.
- `docs/ADDING_COURSES.md`: add a subject or exercises without touching application code.
- `docs/ARCHITECTURE.md`: how it works, and why this stack and not the one first proposed.
- `docs/LEARNING_METHODOLOGY.md`: the rules the app enforces.
- `docs/NCLAB_REFERENCE.md`: what was taken from NCLab and what was changed.
- `docs/WGU_PATHWAY.md`, `docs/CURRICULUM.md`: the degree map and every subject, level by level.
- `docs/IMPLEMENTATION_STATUS.md`: what was built, what was tested and how, what was not.

## Tests

```
sh tests/run_all.sh
```

Needs Python 3 with Playwright and a Chromium, and Node. No network is used.

## Third-party software

`public/py/` is Pyodide 0.26.4 (Mozilla Public License 2.0; CPython under the PSF licence). DuckDB-Wasm (MIT) is loaded from the jsDelivr CDN when a SQL lesson is opened. Fonts are loaded from Google Fonts (SIL Open Font License).
