# ARCHITECTURE

## Shape

A static website plus a hosted database. There is no application server.

```
 browser ──────────────────────────────────────────────────────────────────────
  screens (ui-core, ui-degree)      lesson player (ui-player) ── editor
            \                          /        |         \
             engine.js (rules)   runner.js   sql-runner.js   mathcheck.js   tutor.js
                  |                  |            |                             |
              store.js           Pyodide      DuckDB-Wasm                       |
             /    |    \         (worker)      (worker)                         |
   localStorage outbox cloud.js                                                 |
 ─────────────────────────|─────────────────────────────────────────────────────|──
 Supabase            Postgres + row-level security + sign-in        edge function "tutor"
                                                                    (holds the model key)
```

- **Hosting**: any static host. `public/` is the whole site.
- **Python**: Pyodide 0.26.4 (CPython 3.12 compiled to WebAssembly), served from `public/py/`, run in a Web Worker. A step limit in the harness and a 10 second kill timer stop runaway code.
- **SQL**: DuckDB-Wasm 1.29.0 from the jsDelivr CDN, run in a worker, started only when a SQL lesson opens.
- **Database and sign-in**: Supabase (Postgres). The browser talks to it over HTTPS with the public key; every table is restricted to its owner by row-level security.
- **Tutor**: a Supabase edge function. The model API key is a server-side secret and never reaches the browser.

## The stack that was asked for, and what was chosen

| Proposed | Decision | Reason |
|---|---|---|
| React + TypeScript, Vite or Next.js, Tailwind | **Not used.** Plain JavaScript modules, no build step | The app already existed as about 4,000 lines of tested plain JavaScript in separate modules with a pure rules engine. Rewriting it would replace tested code with untested code and add a build pipeline, for no change in what the learner gets. The workspace this was built in also could not install npm packages, so a rewrite could not have been built or tested at all. With no build step, deploying is copying a folder. |
| Supabase | **Used** | Free tier covers a single learner many times over; gives Postgres, sign-in and row-level security with no server to run. |
| Pyodide | **Used** | Real CPython, so error messages and behaviour match what you will meet elsewhere. |
| DuckDB-Wasm | **Used** | An analytical SQL engine close in feel to BigQuery. Loaded from a CDN because its files are larger than static hosts' per-file limits. |
| Monaco or CodeMirror | **Not used.** A small purpose-built editor | The existing editor (highlighting, indentation, tab handling) is about 90 lines and already tested. Monaco is several megabytes and works poorly on phones. CodeMirror 6 is the right upgrade if richer editing is wanted later; it needs a bundler. |
| Cloudflare Pages or Vercel | **Either works**, as does GitHub Pages | The site is static. See `OPERATIONS.md`. |
| GitHub | **Used** | Version control, and the trigger for deployment. |

If a React and TypeScript codebase matters to you for its own sake (for a portfolio, say), the clean route is to port one screen at a time around the existing `engine.js`, which has no dependency on the page. That needs an environment where packages can be installed.

## Modules (`public/js/`)

| File | Role |
|---|---|
| `engine.js` | All learning rules as pure functions over one state object: statuses, assistance, retention schedule, session building, queue. No access to the page, so it is tested in Node. |
| `store.js` | Persistence. Writes to the browser first, then to the database. Holds the outbox, backup and restore. |
| `cloud.js` | A small client for Supabase's HTTP interfaces (sign-in, table reads and upserts, function calls) using `fetch`. No third-party script. |
| `runner.js`, `py-worker.js`, `py-boot.js` | Start Python, run and grade code, enforce time limits. |
| `sql-runner.js` | Start DuckDB, run queries, grade by comparing result sets. |
| `mathcheck.js` | Parse and grade typed maths answers; render maths text. |
| `tutor.js` | Sends exercise context to the tutor function. |
| `editor.js` | Code editor. |
| `ui-core.js`, `ui-degree.js`, `ui-player.js` | Today, Course, Progress and Degree screens; the lesson player. |
| `app.js` | Loads the curriculum, then routes between screens. |

## Curriculum as data

`public/curriculum/index.json` lists the subjects. Each subject is one JSON file. The app fetches them at start-up, so adding or changing a subject never touches application code. The Python files in `content/` are a convenience for authoring: they generate the JSON and prove every exercise is solvable. See `ADDING_COURSES.md`.

## Grading

| Kind | How it is graded |
|---|---|
| Python | The code is executed against tests: printed output, variables, return values of calls (with setup statements), swapped input data, and rules on the syntax tree such as "must call `super()`". Any program that produces the right results passes. |
| SQL | The learner's query and a reference query both run on the rows shown and on hidden rows with the same columns. Results must match: same number of columns, same rows, same order where the task says order matters. Column names are free. Only a single `SELECT` or `WITH` statement is accepted. |
| Maths | Numbers by value with a tolerance, sets ignoring order, expressions by value at fixed sample points, inequalities by boundary and direction. |
| Quiz | One attempt, options shuffled. |

No language model takes part in grading.

## Data

Everything is saved in the browser immediately. When signed in:

- `learner_state`: the full state document, one row. This is what a new device loads.
- `competencies`: one row per competency with status, review stage and next review date.
- `attempts`: one row per finished exercise, with assistance level, hints, tutor messages, time.
- `submissions`: one row per press of Check answer, with the submitted code, query or answer.
- `assessments`: one row per section check, review session, placement check or practice assessment.
- `drafts`: unfinished work per exercise.

Rows for the last three tables are queued in an outbox in the browser and sent in order; if the database cannot be reached they wait and are retried. Each row has an id generated in the browser, so a retry cannot create a duplicate.

Two devices: a browser with no progress takes the account's copy; otherwise the newer state wins as a whole. There is no merge, so do not practise on two devices at the same moment.

## Security

- The Supabase key in `config.js` is the public key and is meant to be shipped. Access is controlled by row-level security: every policy is `user_id = auth.uid()`.
- No secret is stored in the repository or the site.
- Learner code and queries run inside the browser's WebAssembly sandbox, in workers. They cannot reach the database credentials' scope beyond what the signed-in user can already do, and SQL exercises accept read-only statements only.
- After you create your account, switch off new sign-ups in Supabase so nobody else can register.

## Test hooks

Set only by the tests: `window.__PY_ENDPOINT__` and `window.__SQL_ENDPOINT__` send execution to the local test server (CPython and SQLite), `window.__PY_INDEX__` loads a stand-in Python runtime, and `window.BLANKFILE_CONFIG` can be preset to point at the imitation database.

## Limits

- DuckDB has not been exercised by the automated tests, which run offline with SQLite standing in. The reference queries use only syntax common to both.
- SQL exercises cover reading data. `CREATE`, `INSERT`, `UPDATE` and `DELETE` are not practised.
- Only the Python standard library is available. No pandas or numpy yet.
- C# cannot be run.
- The site needs a connection for the first load of each engine. There is no offline mode.
