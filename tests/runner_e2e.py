"""Exercise js/runner.js itself (worker start-up, hard time limit, main-thread fallback,
failure and retry) against a stand-in for pyodide.js. Real Pyodide is not reachable here."""
import os, sys, subprocess, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); PORT = 8768; BASE = "http://127.0.0.1:%d" % PORT
res = []
def ok(n, c): res.append(c); print(("PASS " if c else "FAIL ") + n)
srv = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "server.py"), str(PORT)]); time.sleep(1)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        # 1. worker path
        c = b.new_context(); c.add_init_script("window.__PY_INDEX__ = '/fakepy/';"); p = c.new_page(); p.goto(BASE + "/index.html")
        p.wait_for_function("App.Runner.status === 'ready'")
        ok("python starts in a worker on page load", p.evaluate("App.Runner.detail") == "worker" and "Python ready" in p.inner_text("#engine"))
        r = p.evaluate("App.Runner.run('print(6 * 7)', false)")
        ok("code runs through the worker", r["stdout"] == "42\n")
        g = p.evaluate("App.Runner.grade(App.courses['py-fund'].items['s1.seq.v1'].solution, App.courses['py-fund'].items['s1.seq.v1'].spec)")
        ok("grading runs through the worker", g["passed"] is True)
        p.evaluate("App.Runner.__t = Date.now()")
        r = p.evaluate("App.Runner.run('# HANG_FOREVER', false)")
        ok("a hung program is killed at the time limit", r.get("timeout") is True and r["error"]["type"] == "Timeout")
        r = p.evaluate("App.Runner.run('print(1)', false)")
        ok("python restarts by itself after a kill", r["stdout"] == "1\n")
        h = p.evaluate("JSON.parse(localStorage.getItem('blankfile.v1.health'))")
        ok("health record written", h["status"] == "ready" and h["how"] == "worker")
        c.close()
        # 2. worker blocked -> main thread fallback
        c = b.new_context(); c.add_init_script("window.__PY_INDEX__ = '/fakepy/'; window.Worker = function () { throw new Error('workers blocked'); };")
        p = c.new_page(); p.goto(BASE + "/index.html"); p.wait_for_function("App.Runner.status === 'ready'")
        r = p.evaluate("App.Runner.run('x = 5\\nprint(x)', true)")
        ok("falls back to the main thread when workers are blocked", p.evaluate("App.Runner.detail") == "main thread" and r["stdout"] == "5\n" and len(r["steps"]) >= 2)
        c.close()
        # 3. python unreachable -> clear failure, retry, exercise page explains
        c = b.new_context(); c.add_init_script("window.__PY_INDEX__ = '/missing/';"); p = c.new_page(); p.goto(BASE + "/index.html")
        p.wait_for_function("App.Runner.status === 'failed'", timeout=120000)
        ok("failure is shown with a retry control", "did not start" in p.inner_text("#engine") and p.is_visible("#engine-retry"))
        p.evaluate("App.UI.setFocus('py-fund'); App.render()")
        p.click("#continue-btn"); p.wait_for_selector("#run-btn"); p.click("#run-btn"); p.wait_for_selector(".out-wrap .err")
        ok("run explains that python is unavailable instead of failing silently", "could not start" in p.inner_text(".out-wrap"))
        h = p.evaluate("JSON.parse(localStorage.getItem('blankfile.v1.health'))")
        ok("failure recorded with both error messages", h["status"] == "failed" and h["mainError"] != "")
        c.close(); b.close()
finally:
    srv.terminate()
print("%d of %d runner checks passed" % (sum(res), len(res))); sys.exit(0 if all(res) else 1)
