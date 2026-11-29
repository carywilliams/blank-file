"""End-to-end test of the learner journey in a real browser."""
import os, sys, json, subprocess, time
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8765
URL = "http://127.0.0.1:%d/index.html" % PORT
course = json.load(open(os.path.join(HERE, "..", "public", "curriculum", "py-fund.json")))
checks = []


def ok(name, cond):
    checks.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name)


def code(page, text):
    page.fill(".p-right .ed-ta", text)


def body_of(item):
    sol = item["solution"]
    return sol


srv = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "server.py"), str(PORT)])
time.sleep(1.0)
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
        page.goto(URL)
        page.wait_for_selector("#continue-btn")
        page.evaluate("App.UI.setFocus('py-fund'); App.render()")     # this suite walks the Python fundamentals subject
        ok("home shows Start learning and the placement offer", page.inner_text("#continue-btn") == "Start learning" and page.is_visible("#diag-btn"))
        page.screenshot(path=os.path.join(HERE, "shot-home.png"), full_page=True)

        # --- level 1.1: concept page, run and step -------------------------------
        page.click("#continue-btn")
        page.wait_for_selector("#run-btn")
        ok("concept page opens with editable example", "A program is a list of steps" in page.inner_text(".p-left"))
        page.click("#run-btn"); page.wait_for_selector("#output")
        ok("run shows real output", "Campaign report" in page.inner_text("#output") and "4200" in page.inner_text("#output"))
        page.click("#step-btn"); page.wait_for_selector("#trace-note")
        ok("step-through starts before line 1", "Ready to run line 1" in page.inner_text("#trace-note"))
        page.click("#trace-next")
        ok("step narrates what the line did", "Line 1 ran" in page.inner_text("#trace-note") and "printed" in page.inner_text("#trace-note"))
        code(page, "x = 1\nwhile True:\n    x += 1")
        page.click("#run-btn"); page.wait_for_function("/did not finish/.test(document.querySelector('.out-wrap').textContent)")
        ok("endless loop is stopped and explained", "loop never ends" in page.inner_text(".out-wrap"))
        code(page, 'print("a"\nprint("b")')
        page.click("#run-btn"); page.wait_for_function("/SyntaxError/.test(document.querySelector('.out-wrap').textContent)")
        o = page.inner_text(".out-wrap")
        ok("syntax error is explained in plain language", "Line 1" in o and "opened and never closed" in o)
        page.click("#next-btn"); page.wait_for_selector("#run-btn")
        ok("worked example page", "worked example" in page.inner_text(".p-left").lower())

        # --- predict -----------------------------------------------------------------
        page.click("#next-btn"); page.wait_for_selector("#predict-input")
        ok("run is locked until a prediction is made", page.is_disabled("#run-btn") and page.is_disabled("#next-btn"))
        page.fill("#predict-input", "A\nB\nC"); page.click("#check-btn"); page.wait_for_selector("#result-banner")
        ok("wrong prediction gets a pointed message", "line 1 does not match" in page.inner_text("#result-banner"))
        page.fill("#predict-input", "B\nA\nC"); page.click("#check-btn"); page.wait_for_function("document.querySelector('#result-banner').textContent.includes('Correct')")
        ok("correct prediction unlocks next", not page.is_disabled("#next-btn"))

        # --- guided -------------------------------------------------------------------
        page.click("#next-btn"); page.wait_for_selector("#hint-btn")
        ok("guided exercise has a starter with a blank", "____" in page.input_value(".p-right .ed-ta"))
        page.click("#check-btn"); page.wait_for_selector("#result-banner")
        ok("blanks must be filled first", "____" in page.inner_text("#result-banner"))
        code(page, 'print("Newsletter")\nprint("Sent", 5000)\nprint("Bounced", 40)')
        page.click("#check-btn"); page.wait_for_selector("#outcome")
        ok("alternative correct solution is accepted", "tests pass" in page.inner_text("#result-banner") and "independent" in page.inner_text("#outcome"))

        # --- independent, with a wrong answer then a hint --------------------------------
        page.click("#next-btn"); page.wait_for_selector("#hint-btn")
        ok("independent exercise starts blank", page.input_value(".p-right .ed-ta").strip() == "")
        code(page, 'print("Launch checklist")\nprint("audience ready")')
        page.click("#check-btn"); page.wait_for_selector(".fail")
        fail_text = page.inner_text(".fail")
        ok("wrong answer shows expected and actual output", "expected output" in fail_text.lower() and "Links tested" in fail_text and "audience ready" in fail_text)
        ok("next stays locked after a wrong answer", page.is_disabled("#next-btn"))
        page.click("#hint-btn")
        ok("hint 1 is revealed and counted", "hint 1" in page.inner_text(".panels").lower() and "Hint 2 of 3" in page.inner_text("#hint-btn"))
        code(page, 'print("Launch checklist")\nprint("Audience ready")\nprint("Links tested")')
        page.click("#check-btn"); page.wait_for_selector("#outcome")
        out = page.inner_text("#outcome")
        ok("solve after a hint is recorded as assisted, not proof", "minor assistance" in out and "not as proof" in out)
        page.click("#next-btn"); page.wait_for_selector("#end-title")
        ok("level end explains the status", "Level 1.1 complete" in page.inner_text("#end-title") and "Practicing" in page.inner_text(".end"))
        ok("next task is targeted practice", "Practice" in page.inner_text("#end-continue"))

        # --- persistence across reload ------------------------------------------------------
        page.reload(); page.wait_for_selector("#continue-btn")
        st = page.evaluate("App.Store.state")
        ok("progress persists after reload", st["comp"]["s1.seq"]["s"] == "practicing" and st["comp"]["s1.seq"]["work"] and st["levels"]["s1.seq"]["done"])
        ok("home leads with the practice task", "Practice" in page.inner_text(".next h1"))

        # --- practice session: recap then a fresh problem solved alone -----------------------------
        page.click("#continue-btn"); page.wait_for_selector(".badge")
        ok("practice opens with a simpler explanation", "simpler explanation" in page.inner_text(".p-left").lower())
        page.click("#next-btn"); page.wait_for_selector("#hint-btn")
        title = page.inner_text(".p-left h1")
        ok("practice gives a different problem", "launch checklist" not in title.lower())
        item = [i for i in course["items"].values() if i.get("comp") == "s1.seq" and i["kind"] == "write" and i["title"] == title][0]
        code(page, item["solution"]); page.click("#check-btn"); page.wait_for_selector("#outcome")
        ok("independent solve demonstrates the competency", "demonstrated" in page.inner_text("#outcome").lower())
        page.click("#next-btn"); page.wait_for_selector("#end-title")
        page.screenshot(path=os.path.join(HERE, "shot-end.png"))

        # --- drafts: unfinished work is kept ----------------------------------------------------------
        page.click("#end-home"); page.wait_for_selector("#continue-btn")
        page.click("#continue-btn"); page.wait_for_selector("#run-btn")      # level 1.2 concept
        page.click("#next-btn"); page.wait_for_selector("#run-btn"); page.click("#next-btn"); page.wait_for_selector("#predict-input")
        page.fill("#predict-input", "15\n10 + 5"); page.click("#check-btn"); page.wait_for_function("document.querySelector('#result-banner') && document.querySelector('#result-banner').textContent.includes('Correct')")
        page.click("#next-btn"); page.wait_for_selector("#hint-btn")
        code(page, "# my unfinished work\nprint(1)")
        page.wait_for_timeout(1200)
        page.click("#exit-btn"); page.wait_for_selector("#continue-btn"); page.reload(); page.wait_for_selector("#continue-btn")
        page.click("#continue-btn"); page.wait_for_selector("#hint-btn")
        ok("unfinished code is restored and the level resumes on the same page", "my unfinished work" in page.input_value(".p-right .ed-ta"))
        page.click("#reset-code-btn")
        ok("reset restores the starter", "my unfinished work" not in page.input_value(".p-right .ed-ta") and "____" in page.input_value(".p-right .ed-ta"))
        page.screenshot(path=os.path.join(HERE, "shot-player.png"), full_page=True)
        page.click("#exit-btn"); page.wait_for_selector("#continue-btn")

        # --- section check: independent assessment --------------------------------------------------------
        page.evaluate("""() => { const s = App.Store.state, E = App.Engine;
            ['s1.seq','s1.plan','s1.fix'].forEach(c => { const x = E.comp(s, c); x.s = 'demonstrated'; x.work = false; });
            App.Store.save('main'); App.render(); }""")
        page.wait_for_selector("#continue-btn")
        ok("check is offered when every competency is demonstrated", "check" in page.inner_text(".next h1").lower())
        page.click("#continue-btn"); page.wait_for_selector("#check-btn")
        ok("no hints or tutor in an assessment", page.query_selector("#hint-btn") is None and page.query_selector("#tutor-btn") is None and "off" in page.inner_text(".strictnote"))
        for i in range(3):
            title = page.inner_text(".p-left h1")
            cands = [it for it in course["items"].values() if it["kind"] == "write" and it["title"] == title and it["role"] != "guided"]
            if i == 2:
                code(page, "print('wrong')")
                for _ in range(3):
                    page.click("#check-btn"); page.wait_for_timeout(500)
                page.wait_for_selector("#outcome")
                ok("three failed submissions end the assessment item", "Not solved" in page.inner_text("#outcome") and page.is_disabled("#check-btn"))
            else:
                code(page, cands[0]["solution"]); page.click("#check-btn"); page.wait_for_selector("#outcome")
            page.click("#next-btn")
        page.wait_for_selector("#end-title")
        ok("check with a miss is not passed", "not passed" in page.inner_text("#end-title"))
        st = page.evaluate("App.Store.state")
        ok("solved items are mastered with a review due tomorrow; the miss goes to practice",
           st["comp"]["s1.seq"]["s"] == "mastered" and st["comp"]["s1.seq"]["due"] > 0 and st["comp"]["s1.fix"]["s"] == "practicing" and st["comp"]["s1.fix"]["work"])

        # --- retention review after time passes ------------------------------------------------------------
        page.evaluate("""() => { const s = App.Store.state; Object.values(s.comp).forEach(c => { if (c.due) c.due = Date.now() - 1000; });
            App.Store.save('main'); App.go('home'); App.render(); }""")
        page.wait_for_selector("#continue-btn")
        ok("overdue reviews lead the queue", "review" in page.inner_text(".next h1").lower())
        page.click("#continue-btn"); page.wait_for_selector("#check-btn")
        title = page.inner_text(".p-left h1")
        cands = [it for it in course["items"].values() if it["kind"] == "write" and it["title"] == title and it["role"] != "guided"]
        code(page, cands[0]["solution"]); page.click("#check-btn"); page.wait_for_selector("#outcome")
        ok("passed review moves the schedule out", "Review passed" in page.inner_text("#outcome"))
        page.click("#exit-btn"); page.wait_for_selector("#continue-btn")

        # --- course and progress screens ---------------------------------------------------------------------
        page.click("nav a[href='#course']"); page.wait_for_selector(".sec")
        ok("course map shows locked later sections", "Locked" in page.inner_text("main"))
        page.screenshot(path=os.path.join(HERE, "shot-course.png"))
        page.click("nav a[href='#progress']"); page.wait_for_selector("#reset-btn")
        ok("progress lists attempts", "recent attempts" in page.inner_text("main").lower() and page.locator("table.grid tbody tr").count() >= 30 + 8)

        # --- placement check on a fresh profile ------------------------------------------------------------------
        page.click("#reset-btn"); page.click("#reset-yes"); page.wait_for_selector("#diag-btn")
        ok("after a reset the first subject of the degree track is selected", page.evaluate("App.course.id") == "pre-calc")
        page.evaluate("App.UI.setFocus('py-fund'); App.render()"); page.wait_for_selector("#diag-btn")
        page.click("#diag-btn"); page.wait_for_selector("#check-btn")
        title = page.inner_text(".p-left h1")
        cands = [it for it in course["items"].values() if it["kind"] == "write" and it["title"] == title]
        code(page, cands[-1]["solution"]); page.click("#check-btn"); page.wait_for_selector("#outcome")
        page.click("#next-btn"); page.wait_for_selector("#skip-btn")
        page.click("#skip-btn"); page.click("#next-btn"); page.wait_for_selector("#skip-btn")
        page.click("#skip-btn"); page.click("#next-btn"); page.wait_for_selector("#end-title")
        ok("placement stops after two misses and places one section", "1 section" in page.inner_text(".end"))
        ok("placed section goes to its check, not to mastery", "check" in page.inner_text("#end-continue").lower())

        # --- narrow screen ----------------------------------------------------------------------------------------
        page.set_viewport_size({"width": 390, "height": 800}); page.click("#end-home"); page.wait_for_selector("#continue-btn")
        ok("no sideways scroll on a phone-width screen", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        page.screenshot(path=os.path.join(HERE, "shot-mobile.png"))
        ok("no uncaught page errors", not errors)
        if errors:
            print(errors)
        b.close()
finally:
    srv.terminate()

bad = [n for n, c in checks if not c]
print("\n%d of %d checks passed" % (len(checks) - len(bad), len(checks)))
sys.exit(1 if bad else 0)
