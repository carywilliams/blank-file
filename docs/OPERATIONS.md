# OPERATIONS

How to run the app, publish it, keep its database, and protect your progress.

**Current deployment:** GitHub Pages, from the public repository `carywilliams/blank-file`, published by the workflow on every push to `main`. Address: https://carywilliams.github.io/blank-file/. No database is configured yet, so progress is saved per browser; use backup files (section 5) to move it between devices until section 3 is done.

## 1. Run it locally

```
python3 tests/server.py 8765
```

Open http://127.0.0.1:8765/. With `config.js` empty the app runs without an account and saves progress in that browser.

To rebuild the curriculum after editing anything in `content/`:

```
python3 -I content/build.py
```

To run every test: `sh tests/run_all.sh` (Python 3 with Playwright, a Chromium, and Node).

## 2. Publish it

The site is the `public/` folder. Three ways to host it, all free.

**GitHub Pages** (needs a public repository on a free GitHub plan)

1. Push this repository to GitHub.
2. Repository Settings → Pages → Source: **GitHub Actions**.
3. The workflow in `.github/workflows/pages.yml` publishes `public/` on every push to `main`. The address is `https://<user>.github.io/<repository>/`.

**Cloudflare Pages** (works with a private repository)

1. In the Cloudflare dashboard: Workers & Pages → Create → Pages → Connect to Git, and pick the repository.
2. Framework preset: None. Build command: leave empty. Build output directory: `public`.
3. Every push to `main` deploys. The address is `https://<project>.pages.dev`.

**Without Git**: Cloudflare Pages (Direct Upload) and Netlify (Drop) both accept the `public/` folder dragged into the browser.

### Deploying an update

Commit and push to `main`. Nothing else. Browsers re-check the course files on each visit; for changed scripts, a normal reload picks them up within the host's cache time (a hard reload forces it).

### Use it like an app on a phone or tablet

Open the address in Safari or Chrome, then Share → Add to Home Screen. It opens full-screen with its own icon.

## 3. Database (Supabase)

Without a database the app still works; progress just stays in each browser, and you move it with backup files (section 5).

### One-time setup

1. Create a project at supabase.com (free plan). Pick a region near you.
2. SQL Editor → paste the whole of `supabase/migrations/0001_init.sql` → Run. It is safe to run more than once.
3. Project Settings → API. Copy the **Project URL** and the **public key** (labelled `anon` or `publishable`). Never use the `service_role` or secret key in the site.
4. Put both in `public/config.js`, commit, push.
5. Open the site → Progress → Create account. If Supabase asks you to confirm by email, click the link, then sign in.
6. Authentication → Sign In / Providers → switch **Allow new users to sign up** off. From then on only your account exists.

### What is stored

Six tables, described in `ARCHITECTURE.md` under Data. Each row carries your user id, and row-level security limits every read and write to your own rows.

### Maintenance

- **Free-plan pausing**: Supabase pauses a free project after about a week with no activity. Using the app counts as activity. If it is paused, the app keeps working from the browser copy and queues what it cannot send; restore the project from the Supabase dashboard and press Sync now on the Progress page.
- **Size**: a year of daily use is a few megabytes. No pruning is needed. To trim anyway: `delete from submissions where created_at < now() - interval '1 year';`
- **Looking at your data**: Table Editor in the dashboard, or SQL. Useful queries:

```sql
-- reviews due in the next week
select comp_id, status, review_stage, due_at from competencies where due_at < now() + interval '7 days' order by due_at;
-- independent solve rate by subject
select course_id, round(100.0 * avg((assist_level = 'independent')::int)) as pct_independent, count(*) from attempts where solved and kind <> 'predict' group by course_id;
-- everything you submitted for one exercise
select created_at, passed, content from submissions where item_id = 's6.accumulate.v1' order by created_at;
```

- **Schema changes**: add a new numbered file under `supabase/migrations/` and run it in the SQL Editor. The state document carries a version number (`state.v`) for the app's own format.
- **Starting over**: Progress → Reset all progress clears the state, competencies and drafts. Attempts, submissions and assessments are history and are kept; delete them in SQL if you want them gone.

## 4. Tutor (optional, the only part with a running cost)

The tutor calls a language model, which is billed by use to your own Anthropic API account. At roughly a few hundred words in and under a hundred out per message, light use costs cents per month. Until it is set up, the Tutor button says so and everything else works.

1. In Supabase: Edge Functions → create a function named `tutor` and paste `supabase/functions/tutor/index.ts` (or `supabase functions deploy tutor` with the Supabase CLI). Leave "Verify JWT" on.
2. Edge Functions → Secrets → add `ANTHROPIC_API_KEY` with a key you create at console.anthropic.com. Optionally `TUTOR_MODEL` (default `claude-haiku-5-5`).
3. Set a monthly spend limit on the API account.

The key lives only in Supabase's secret store. The site never sees it, and only a signed-in user can call the function.

## 5. Back up your progress

Three layers, in order of how much to rely on them:

1. **The database.** Once signed in, every change is saved to Supabase within seconds. This is the copy other devices read.
2. **A backup file.** Progress → Download a backup file saves one JSON file with your full state, drafts, recent history and anything still waiting to be sent. Do this monthly and before any reset. Restore from a backup file reads it back, on any device, signed in or not.
3. **A database export.** In Supabase: Database → Backups on paid plans; on the free plan export each table as CSV from the Table Editor, or run `pg_dump` with the connection string from Project Settings → Database.

The browser copy alone is not a backup: clearing site data or losing the device loses it.

## 6. If something breaks

- Progress → Run a self-test checks Python, SQL and the database from inside the site and prints one line for each.
- Progress → System → Python start-up log shows where Python start-up stopped.
- "Sign in to sync" in the header means you are signed out; progress is still being saved in the browser and will be sent after you sign in, if the browser copy is the newer one.
