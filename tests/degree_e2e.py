"""Degree dashboard, maths answers, quiz questions and practice assessments in a real browser."""
import os, sys, json, subprocess, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); PORT = 8771; BASE = "http://127.0.0.1:%d" % PORT
CUR = os.path.join(HERE, "..", "public", "curriculum")
courses = {c["id"]: json.load(open(os.path.join(CUR, c["file"]))) for c in json.load(open(os.path.join(CUR, "index.json")))["courses"]}
wgu = json.load(open(os.path.join(CUR, "wgu-bsaie.json")))
items = {}
for c in courses.values(): items.update(c["items"])
res = []
def ok(n, c): res.append(bool(c)); print(("PASS " if c else "FAIL ") + n)
srv = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "server.py"), str(PORT)]); time.sleep(1)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(); ctx = b.new_context(viewport={"width": 1400, "height": 900})
        ctx.add_init_script("window.__PY_ENDPOINT__ = '/api/exec';")
        ctx.add_init_script("window.__SQL_ENDPOINT__ = '/api/sql';")
        p = ctx.new_page(); errs = []; p.on("pageerror", lambda e: errs.append(str(e)))
        p.goto(BASE + "/index.html"); p.wait_for_selector("#continue-btn")
        ok("the degree track starts with precalculus", "precalculus" in p.inner_text(".next").lower() and p.evaluate("App.course.id") == "pre-calc")
        ok("subject switcher lists five subjects", p.locator(".subjects .switcher button").count() == 5)

        # --- degree dashboard ---------------------------------------------------------------
        p.click("nav a[href='#degree']"); p.wait_for_selector(".deg-row")
        ok("40 courses and 121 units", p.locator(".deg-row").count() == 40 and "0 / 121" in p.inner_text(".tiles") and len(wgu["courses"]) == 40)
        ok("six statuses to choose from", p.locator("#wgu-calculus-i select.status option").count() == 6)
        ok("admission requirements and the caveat are shown", "precalculus course from a WGU-approved" in p.inner_text("main") and "does not satisfy an admission requirement" in p.inner_text("main"))
        p.select_option("select[data-wgu='health-fitness-and-wellness']", "planned_transfer")
        p.select_option("select[data-wgu='composition-successful-self-expression']", "transferred")
        p.wait_for_timeout(200)
        ok("statuses change the unit totals", "3 / 121" in p.inner_text(".tiles") and "4 CU" in p.inner_text(".tiles"))
        p.reload(); p.wait_for_selector(".deg-row")
        ok("statuses persist", p.input_value("select[data-wgu='health-fitness-and-wellness']") == "planned_transfer" and p.input_value("select[data-wgu='composition-successful-self-expression']") == "transferred")
        p.click("#wgu-introduction-to-ai-engineering summary .deg-name")
        t = p.inner_text("#wgu-introduction-to-ai-engineering")
        ok("competencies are mapped to existing lessons", "covered by" in t.lower() and "Python fundamentals, sections 2, 3, 4, 5, 6, 7, 8, 9" in t and "Introduction to AI engineering, section 1" in t)
        p.click("#wgu-calculus-i summary .deg-name")
        ok("unbuilt courses say so", "foundation" in p.inner_text("#wgu-calculus-i").lower() and "Foundations only so far" in p.inner_text("#wgu-calculus-i"))
        p.screenshot(path=os.path.join(HERE, "shot-degree.png"), full_page=False)

        # --- maths level ------------------------------------------------------------------------
        p.click("nav a[href='#home']"); p.wait_for_selector("#continue-btn"); p.click("#continue-btn"); p.wait_for_selector(".p-left.wide")
        ok("maths concept page has no code editor", p.locator(".ed-ta").count() == 0 and p.locator(".math").count() > 3)
        p.click("#next-btn"); p.wait_for_selector(".p-left.wide"); p.click("#next-btn"); p.wait_for_selector("#ans-0")
        ok("guided maths problem shows the method", p.locator(".method").count() == 1 and "common denominator" in p.inner_text(".method"))
        p.fill("#ans-0", "five sixths"); p.click("#check-btn")
        ok("unreadable input is not counted as a try", "Nothing was submitted" in p.inner_text(".feedback") and p.evaluate("App.Store.state.stats.submissions") == 0)
        p.fill("#ans-0", "0.8333"); p.click("#check-btn")
        ok("a decimal is refused where an exact answer is wanted", "exact answer" in p.inner_text(".feedback"))
        p.fill("#ans-0", "2/5"); p.click("#check-btn"); p.wait_for_selector("#result-banner")
        ok("wrong answer is marked and next stays locked", "Not correct yet" in p.inner_text("#result-banner") and p.is_disabled("#next-btn"))
        p.click("#hint-btn")
        ok("hints work on maths problems", "hint 1" in p.inner_text(".panels").lower())
        p.fill("#ans-0", "10/12"); p.click("#check-btn"); p.wait_for_selector("#outcome")
        ok("an unreduced correct fraction is accepted, and the hint makes it assisted", "Correct" in p.inner_text("#result-banner") and "minor assistance" in p.inner_text("#outcome"))
        p.screenshot(path=os.path.join(HERE, "shot-math.png"))
        p.click("#next-btn"); p.wait_for_selector("#ans-0")
        ok("independent maths problem hides the method", p.locator(".method").count() == 0)
        it = items[p.evaluate("App.Player.current().page.id")]
        p.fill("#ans-0", it["parts"][0]["answer"]); p.press("#ans-0", "Enter"); p.wait_for_selector("#outcome")
        ok("Enter submits; unassisted solve demonstrates the competency", "demonstrated" in p.inner_text("#outcome").lower())
        p.click("#next-btn"); p.wait_for_selector("#end-title"); p.click("#end-home"); p.wait_for_selector("#continue-btn")

        # --- quiz question: one attempt --------------------------------------------------------------
        p.evaluate("App.UI.setFocus('ai-intro'); App.render()"); p.wait_for_selector("#continue-btn"); p.click("#continue-btn")
        p.wait_for_selector(".p-left.wide"); p.click("#next-btn"); p.wait_for_selector(".p-left.wide"); p.click("#next-btn"); p.wait_for_selector(".choice")
        it = items[p.evaluate("App.Player.current().page.id")]
        ok("check is disabled until an option is chosen", p.is_disabled("#check-btn"))
        wrong = (it["correct"] + 1) % len(it["options"])
        p.click('.choice[data-n="%d"]' % wrong); p.click("#check-btn"); p.wait_for_selector("#result-banner")
        ok("a wrong choice ends the question and shows the explanation", "Not correct" in p.inner_text("#result-banner") and it["explain"][:30] in p.inner_text(".feedback") and p.locator(".choice.right").count() == 1 and p.is_disabled("#check-btn"))
        p.screenshot(path=os.path.join(HERE, "shot-quiz.png"))
        p.click("#exit-btn"); p.wait_for_selector("#continue-btn")

        # --- practice assessment for a degree course ----------------------------------------------------
        p.click("nav a[href='#degree']"); p.wait_for_selector(".deg-row")
        p.click("#wgu-object-oriented-programming-in-python summary .deg-name"); p.click("button[data-sim='object-oriented-programming-in-python']")
        p.wait_for_function("App.Player.current() !== null")
        cur = p.evaluate("App.Player.current()")
        ok("practice assessment draws one item per mapped competency, capped", cur["kind"] == "sim" and 8 <= cur["pages"] <= 14)
        ok("no hints or tutor in a practice assessment", p.locator("#hint-btn").count() == 0 and p.locator("#tutor-btn").count() == 0 and "Practice assessment" in p.inner_text(".p-head"))
        for i in range(cur["pages"]):
            it = items[p.evaluate("App.Player.current().page.id")]
            if i % 3 == 2: p.click("#skip-btn")
            else:
                p.fill(".p-right .ed-ta", it["solution"]); p.click("#check-btn"); p.wait_for_selector("#outcome")
            p.click("#next-btn")
        p.wait_for_selector("#end-title")
        end = p.inner_text(".end")
        ok("result is reported with the disclaimer", "Practice assessment complete" in end and "not WGU's assessment" in end)
        st = p.evaluate("App.Store.state")
        ok("the result is recorded and changes no competency status", len(st["sims"]["object-oriented-programming-in-python"]) == 1 and not any(k.startswith("oo.") and v["s"] != "not_introduced" for k, v in st["comp"].items()))
        p.click("#end-home"); p.wait_for_selector("#continue-btn")
        p.click("nav a[href='#degree']"); p.wait_for_selector(".deg-row"); p.click("#wgu-object-oriented-programming-in-python summary .deg-name")
        ok("last practice score shows on the course", "Last practice assessment" in p.inner_text("#wgu-object-oriented-programming-in-python"))
        p.click("button[data-study-for='object-oriented-programming-in-python']"); p.wait_for_selector("#continue-btn")
        ok("study-for switches subject and marks the course Studying", p.evaluate("App.course.id") == "py-oop" and p.evaluate("App.Store.state.wgu['object-oriented-programming-in-python']") == "studying")
        p.set_viewport_size({"width": 390, "height": 800}); p.click("nav a[href='#degree']"); p.wait_for_selector(".deg-row")
        ok("degree page fits a phone width", p.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
        p.screenshot(path=os.path.join(HERE, "shot-degree-mobile.png"))
        ok("no page errors", not errs); print(errs if errs else "")
        b.close()
finally:
    srv.terminate()
print("%d of %d degree checks passed" % (sum(res), len(res))); sys.exit(0 if all(res) else 1)
