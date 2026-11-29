"""Sign-in, database sync, offline outbox, second device, backup and restore, the tutor,
and the SQL exercise screen, against local stand-ins for Supabase and DuckDB."""
import os, sys, json, subprocess, time, urllib.request
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); PORT = 8769; BASE = "http://127.0.0.1:%d" % PORT
CUR = os.path.join(HERE, "..", "public", "curriculum")
items = {}
for c in json.load(open(os.path.join(CUR, "index.json")))["courses"]: items.update(json.load(open(os.path.join(CUR, c["file"])))["items"])
res = []
def ok(n, c): res.append(bool(c)); print(("PASS " if c else "FAIL ") + n)
def db(): return json.loads(urllib.request.urlopen(BASE + "/_fake/state").read())
def setdb(**kw): urllib.request.urlopen(urllib.request.Request(BASE + "/_fake/set", data=json.dumps(kw).encode()))
INIT = "window.BLANKFILE_CONFIG = {supabaseUrl: '%s', supabaseKey: 'public-test-key'}; window.__PY_ENDPOINT__ = '/api/exec'; window.__SQL_ENDPOINT__ = '/api/sql';" % BASE
srv = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "server.py"), str(PORT)]); time.sleep(1)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(); ctx = b.new_context(viewport={"width": 1400, "height": 900}, accept_downloads=True); ctx.add_init_script(INIT)
        p = ctx.new_page(); errs = []; p.on("pageerror", lambda e: errs.append(str(e)))
        p.goto(BASE + "/index.html"); p.wait_for_selector("#continue-btn")
        ok("signed out: the header offers sign-in and the app still works", p.inner_text("#sync") == "Sign in to sync")
        p.click("#sync"); p.wait_for_selector("#auth-email")
        p.fill("#auth-email", "cary@example.com"); p.fill("#auth-password", "wrong"); p.click("#auth-signin")
        p.wait_for_function("document.querySelector('#account-msg').textContent.includes('Invalid login')")
        ok("a wrong password is reported", True)
        p.fill("#auth-password", "a-long-test-password"); p.click("#auth-signup"); p.wait_for_selector("#account-who")
        ok("account created and signed in", "cary@example.com" in p.inner_text("#account-who") and p.inner_text("#sync") == "Synced")

        # --- Python exercise with a wrong try and a tutor message ---------------------------------
        p.evaluate("App.UI.setFocus('py-fund'); App.go('home'); App.render()"); p.wait_for_selector("#continue-btn"); p.click("#continue-btn")
        p.wait_for_selector("#run-btn"); p.click("#next-btn"); p.wait_for_selector("#run-btn"); p.click("#next-btn"); p.wait_for_selector("#predict-input")
        p.fill("#predict-input", "B\nA\nC"); p.click("#check-btn"); p.wait_for_function("!document.querySelector('#next-btn').disabled"); p.click("#next-btn"); p.wait_for_selector("#tutor-btn")
        p.fill(".p-right .ed-ta", 'print("Newsletter")\nprint("sent 5000")'); p.click("#check-btn"); p.wait_for_selector(".fail")
        p.click("#tutor-btn"); p.wait_for_selector("#tutor-input"); p.fill("#tutor-input", "why is this wrong?"); p.click("#tutor-send")
        p.wait_for_function("/which should it keep/.test(document.querySelector('.panels').textContent)")
        t = db()["tutor"][0]
        ok("the tutor request goes to the server function with the work and the question, and the rules stay on the server",
           t["question"] == "why is this wrong?" and "sent 5000" in t["context"]["learner_work"] and "reference_solution_private" in t["context"] and "Never" not in json.dumps(t))
        p.fill(".p-right .ed-ta", 'print("Newsletter")\nprint("Sent 5000")\nprint("Bounced 40")'); p.click("#check-btn"); p.wait_for_selector("#outcome")
        ok("a tutor message makes the solve assisted", "assist" in p.inner_text("#outcome").lower())
        p.click("#exit-btn"); p.wait_for_selector("#continue-btn"); p.wait_for_timeout(2500)
        d = db()["tables"]
        ok("learner state is saved to the database", len(d["learner_state"]) == 1 and d["learner_state"][0]["state"]["stats"]["tutor"] == 1)
        ok("one row per competency with status and schedule fields", any(r["comp_id"] == "s1.seq" and r["status"] == "practicing" and r["course_id"] == "py-fund" and r["review_stage"] == 0 and r["due_at"] is None for r in d["competencies"]))
        ok("finished attempts are saved with their assistance level", any(a["item_id"] == "s1.seq.g" and a["solved"] and a["assist_level"] == "minor" and a["tutor_messages"] == 1 for a in d["attempts"]) and any(a["kind"] == "predict" for a in d["attempts"]))
        ok("every submission is saved with the submitted code", any("sent 5000" in s["content"] and not s["passed"] for s in d["submissions"]) and any("Bounced 40" in s["content"] and s["passed"] for s in d["submissions"]))

        # --- SQL ------------------------------------------------------------------------------------------
        p.evaluate("App.UI.setFocus('sql-found'); App.render()"); p.wait_for_selector("#continue-btn"); p.click("#continue-btn"); p.wait_for_selector("#run-btn")
        ok("SQL concept page shows the tables", p.locator(".tables details").count() == 2 and "customers (6 rows)" in p.inner_text(".tables"))
        p.click("#run-btn"); p.wait_for_selector("#output")
        ok("Run shows a result table", "Ana" in p.inner_text("#output") and "Cy" in p.inner_text("#output") and p.locator("#output tbody tr").count() == 2)
        p.fill(".p-right .ed-ta", "SELECT nme FROM customers"); p.click("#run-btn"); p.wait_for_selector(".out-wrap .err")
        ok("a query error is shown", "nme" in p.inner_text(".out-wrap .err"))
        p.click("#next-btn"); p.wait_for_selector("#run-btn"); p.click("#next-btn"); p.wait_for_selector("#hint-btn")
        it = items[p.evaluate("App.Player.current().page.id")]
        p.click("#check-btn"); p.wait_for_selector("#result-banner")
        ok("blanks must be filled before a query is graded", "____" in p.inner_text("#result-banner") and len([x for x in db()["tables"]["submissions"] if x["course_id"] == "sql-found"]) == 0)
        p.fill(".p-right .ed-ta", "DELETE FROM customers"); p.click("#check-btn"); p.wait_for_timeout(300)
        ok("statements that change data are refused", "must start with SELECT" in p.inner_text("#result-banner"))
        p.fill(".p-right .ed-ta", "SELECT name, city FROM customers WHERE plan = 'free'"); p.click("#check-btn"); p.wait_for_selector(".fail")
        ok("a wrong query shows expected and actual rows", "expected result" in p.inner_text(".fail").lower() and "Bo" in p.inner_text(".fail") and "Ana" in p.inner_text(".fail"))
        p.fill(".p-right .ed-ta", "SELECT name, city FROM customers WHERE name IN ('Ana', 'Dee')"); p.click("#check-btn"); p.wait_for_function("/1 of 2 tests/.test(document.querySelector('#result-banner').textContent)")
        ok("an answer fitted to the visible rows fails on the hidden rows", "right for the rows you can see" in p.inner_text(".fail"))
        p.fill(".p-right .ed-ta", "select c.city AS town, c.name from customers c where c.plan = 'pro'"); p.click("#check-btn"); p.wait_for_function("/1 of 2|0 of 2/.test(document.querySelector('#result-banner').textContent)")
        ok("column order is checked", "tests pass" in p.inner_text("#result-banner") and not p.inner_text("#result-banner").startswith("All"))
        p.fill(".p-right .ed-ta", "select c.name AS customer, c.city\nfrom customers AS c\nwhere c.plan IN ('pro');"); p.click("#check-btn"); p.wait_for_selector("#outcome")
        ok("a differently written correct query passes", p.inner_text("#result-banner").startswith("All 2 tests pass"))
        p.click("#exit-btn"); p.wait_for_selector("#continue-btn")

        # --- the database is unreachable: rows wait, then go -----------------------------------------------
        n_before = len(db()["tables"]["submissions"]); setdb(fail_writes=True)
        p.click("#continue-btn"); p.wait_for_selector("#hint-btn")
        p.fill(".p-right .ed-ta", "SELECT 1"); p.click("#check-btn"); p.wait_for_selector(".fail"); p.wait_for_timeout(600)
        ok("while saving fails, records wait in an outbox", p.evaluate("App.Store.outbox.length") >= 1 and len(db()["tables"]["submissions"]) == n_before)
        p.click("#exit-btn"); p.wait_for_selector("#continue-btn"); setdb(fail_writes=False)
        p.click("#sync"); p.wait_for_selector("#sync-now"); p.click("#sync-now"); p.wait_for_function("App.Store.outbox.length === 0")
        ok("the outbox drains when the database is back", len(db()["tables"]["submissions"]) > n_before)

        # --- placement check is recorded as an assessment -----------------------------------------------------
        p.evaluate("App.UI.setFocus('ai-intro'); App.go('home'); App.render()"); p.wait_for_selector("#diag-btn"); p.click("#diag-btn"); p.wait_for_selector(".choice")
        for i in range(2):
            p.wait_for_selector("#skip-btn, .choice")
            cur = items[p.evaluate("App.Player.current().page.id")]
            if cur["kind"] == "choice":
                p.click('.choice[data-n="%d"]' % ((cur["correct"] + 1) % len(cur["options"]))); p.click("#check-btn"); p.wait_for_selector("#result-banner")
            else: p.click("#skip-btn")
            p.click("#next-btn")
        p.wait_for_selector("#end-title"); p.click("#end-home"); p.wait_for_selector("#continue-btn"); p.wait_for_timeout(2500)
        ok("assessments are saved", any(a["kind"] == "diag" and a["total"] == 2 and a["solved"] == 0 for a in db()["tables"]["assessments"]))

        # --- a second device ---------------------------------------------------------------------------------------
        ctx2 = b.new_context(viewport={"width": 390, "height": 800}); ctx2.add_init_script(INIT); q = ctx2.new_page(); q.goto(BASE + "/index.html#progress"); q.wait_for_selector("#auth-email")
        ok("a new device starts empty", q.evaluate("Object.keys(App.Store.state.comp).length") == 0)
        q.fill("#auth-email", "cary@example.com"); q.fill("#auth-password", "a-long-test-password"); q.click("#auth-signin"); q.wait_for_selector("#account-who")
        q.wait_for_function("Object.keys(App.Store.state.comp).length > 0")
        ok("signing in on a new device brings the progress, the subject and the attempt history", q.evaluate("App.Store.state.stats.tutor") == 1 and q.evaluate("App.course.id") == "ai-intro" and q.evaluate("App.Store.log.length") >= 3)
        ctx2.close()

        # --- backup and restore -----------------------------------------------------------------------------------------
        p.click("#sync"); p.wait_for_selector("#backup-download")
        with p.expect_download() as dl: p.click("#backup-download")
        path = dl.value.path(); backup = json.load(open(path))
        ok("a backup file downloads with the full state", backup["app"] == "blank-file" and backup["state"]["stats"]["tutor"] == 1 and "blank-file-backup-" in dl.value.suggested_filename)
        p.click("#reset-btn"); p.click("#reset-yes"); p.wait_for_function("Object.keys(App.Store.state.comp).length === 0")
        p.click("nav a[href='#progress']"); p.wait_for_selector("#backup-restore")
        p.set_input_files("#backup-file", path); p.wait_for_function("Object.keys(App.Store.state.comp).length > 0")
        ok("restoring the file brings the progress back", p.evaluate("App.Store.state.stats.tutor") == 1); p.wait_for_timeout(2200)
        ok("and it is saved to the account again", db()["tables"]["learner_state"][0]["state"]["stats"]["tutor"] == 1)
        p.click("nav a[href='#progress']"); p.wait_for_selector("#selftest-btn"); p.click("#selftest-btn"); p.wait_for_function("/Database: ok/.test(document.querySelector('#account-msg').textContent)")
        ok("self-test reports Python, SQL and the database", "Python: ok" in p.inner_text("#account-msg") and "SQL: ok" in p.inner_text("#account-msg"))
        p.click("#auth-signout"); p.wait_for_selector("#auth-email")
        ok("signing out keeps local progress and stops syncing", p.inner_text("#sync") == "Sign in to sync" and p.evaluate("App.Store.state.stats.tutor") == 1)
        ok("no page errors", not errs); print(errs if errs else "")
        b.close()
finally:
    srv.terminate()
print("%d of %d cloud checks passed" % (sum(res), len(res))); sys.exit(0 if all(res) else 1)
