"""Walk a learner through every subject in a real browser, solving every page with the
reference answer, then age the schedule to exercise the full retention ladder."""
import os, sys, json, subprocess, time, urllib.request
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8767
BASE = "http://127.0.0.1:%d" % PORT
CUR = os.path.join(HERE, "..", "public", "curriculum")
courses = {c["id"]: json.load(open(os.path.join(CUR, c["file"]))) for c in json.load(open(os.path.join(CUR, "index.json")))["courses"]}
items = {}
for c in courses.values():
    items.update(c["items"])
ORDER = list(courses)


def run_py(code):
    req = urllib.request.Request(BASE + "/api/exec", data=json.dumps({"fn": "run", "code": code}).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())


srv = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "server.py"), str(PORT)])
time.sleep(1.0)
seen, sessions, fails = set(), [], []
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 1400, "height": 900})
        ctx.add_init_script("window.__SQL_ENDPOINT__ = '/api/sql';")      # DuckDB loads from a CDN, so SQLite stands in offline
        if not os.environ.get("REAL"):      # REAL=1 runs the bundled Pyodide runtime instead of the CPython stand-in
            ctx.add_init_script("window.__PY_ENDPOINT__ = '/api/exec';")
        page = ctx.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(BASE + "/index.html")

        def solve(it):
            seen.add(it["id"])
            if it["kind"] == "predict":
                page.wait_for_selector("#predict-input")
                if not page.is_disabled("#check-btn"):
                    page.fill("#predict-input", run_py(it["code"])["stdout"])
                    page.click("#check-btn")
            elif it["kind"] == "answer":
                page.wait_for_selector("#ans-0")
                if page.is_disabled("#next-btn"):
                    for i, part in enumerate(it["parts"]):
                        ans = part["answer"]
                        page.fill("#ans-%d" % i, (", ".join(ans) if ans else "none") if isinstance(ans, list) else str(ans))
                    page.click("#check-btn")
            elif it["kind"] == "choice":
                page.wait_for_selector(".choice")
                if page.is_disabled("#next-btn"):
                    page.click('.choice[data-n="%d"]' % it["correct"])
                    page.click("#check-btn")
            else:
                page.wait_for_selector("#check-btn")
                if page.is_disabled("#next-btn"):
                    page.fill(".p-right .ed-ta", it["solution"])
                    page.click("#check-btn")
            try:
                page.wait_for_function("!document.querySelector('#next-btn').disabled", timeout=15000)
            except Exception:
                fails.append(it["id"] + " :: " + page.inner_text(".p-right")[-300:])
                raise
            banner = page.query_selector("#result-banner")
            if banner and not (banner.inner_text().startswith("All") or "Correct" in banner.inner_text()):
                fails.append(it["id"] + " :: " + banner.inner_text())

        def play_session():
            cur = page.evaluate("App.Player.current()")
            sessions.append(cur["kind"] + ":" + str(cur["id"]))
            guard = 0
            while True:
                guard += 1
                assert guard < 80, "session did not end"
                cur = page.evaluate("App.Player.current()")
                if cur is None or cur["ended"]:      # the end screen clears the session once it has rendered
                    page.wait_for_selector("#end-title")
                    return page.inner_text("#end-title")
                pg = cur["page"]
                if pg["t"] == "item":
                    solve(items[pg["id"]])
                else:
                    page.wait_for_selector("#next-btn")
                page.click("#next-btn")

        # ---- every subject, in the order the queue gives it ------------------------
        for cid in ORDER:
            page.wait_for_selector(".next h1")
            page.evaluate("App.UI.setFocus('%s'); App.render()" % cid)
            before = len(sessions)
            for n in range(200):
                page.wait_for_selector(".next h1")
                first = page.evaluate("App.UI.tasks(Date.now())[0]")
                if first["type"] in ("switch", "done"):
                    break
                page.click("#continue-btn")
                page.wait_for_function("App.Player.current() !== null")
                play_session()
                page.click("#end-home")
            st = page.evaluate("App.Store.state")
            comps = courses[cid]["comps"]
            got = sum(1 for k in comps if st["comp"].get(k, {}).get("s") == "mastered")
            kinds = [s.split(":")[0] for s in sessions[before:]]
            print("%-10s %3d sessions (levels %d, checks %d, projects %d, practice %d): %d of %d competencies mastered" % (
                cid, len(kinds), kinds.count("level"), kinds.count("check"), kinds.count("project"), kinds.count("practice"), got, len(comps)))
            assert got == len(comps), "not every competency was mastered in " + cid
        st = page.evaluate("App.Store.state")
        n_proj = sum(len(c["projects"]) for c in courses.values())
        assert len([k for k, v in st["projects"].items() if v.get("done")]) == n_proj, "projects not all done"
        print("projects done: %d of %d" % (n_proj, n_proj))

        # ---- retention ladder: age the schedule and pass every review -------------
        probe = "s10.cases"   # last competency of its subject: no cumulative item has touched its schedule yet
        days = "Math.round((App.Store.state.comp['%s'].due - Date.now()) / 86400000)" % probe
        ladder = [page.evaluate(days)]
        for rnd in range(5):
            page.evaluate("""() => { const s = App.Store.state;
                Object.values(s.comp).forEach(c => { if (c.due) c.due = Date.now() - 1000; });
                App.Store.save('main'); App.go('home'); App.render(); }""")
            for n in range(40):
                page.wait_for_selector(".next h1")
                if page.evaluate("App.UI.tasks(Date.now())[0].type") != "review":
                    break
                page.click("#continue-btn")
                page.wait_for_function("App.Player.current() !== null")
                play_session()
                page.click("#end-home")
            ladder.append(page.evaluate(days))
        print("days until the next review of one competency, after mastery and after each passed review:", ladder)
        assert ladder == [1, 3, 7, 14, 30, 60], ladder
        st = page.evaluate("App.Store.state")
        print("reviews taken %d, passed %d" % (st["stats"]["reviews"], st["stats"]["reviewsPassed"]))
        graded = set(k for k, v in items.items() if v["kind"] != "predict")
        print("distinct exercises met in the browser: %d of %d (%d graded items of %d)" % (len(seen), len(items), len(seen & graded), len(graded)))
        print("page errors:", errors)
        print("grading failures:", fails)
        assert not errors and not fails
        b.close()
finally:
    srv.terminate()
print("JOURNEY OK")
