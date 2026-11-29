"""Start the bundled Pyodide runtime in a real browser and grade
every exercise's reference solution with it."""
import os, sys, subprocess, time, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); PORT = 8770; BASE = "http://127.0.0.1:%d" % PORT
env = dict(os.environ)
srv = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "server.py"), str(PORT)], env=env); time.sleep(1)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(); p = b.new_page()
        msgs = []; p.on("console", lambda m: msgs.append(m.text)); p.on("pageerror", lambda e: msgs.append("PAGEERROR " + str(e)))
        t = time.time(); p.goto(BASE + "/index.html")
        try:
            p.wait_for_function("App.Runner.status === 'ready' || App.Runner.status === 'failed'", timeout=120000)
        finally:
            print("status:", p.evaluate("App.Runner.status"), "|", p.evaluate("App.Runner.detail"), "| %.1fs" % (time.time() - t))
            print("log:", json.dumps(p.evaluate("App.Runner.log"), indent=1)); print("console:", msgs[:8])
        assert p.evaluate("App.Runner.status") == "ready" and p.evaluate("App.Runner.detail") == "worker"
        r = p.evaluate("App.Runner.run('import sys\\nprint(sys.version_info[:2])\\nx = 2 ** 10\\nprint(f\"{x:,}\")', true)")
        print("run:", r["stdout"].strip().replace("\n", " | "), "| steps", len(r["steps"]))
        r = p.evaluate("App.Runner.run('while True:\\n    pass', false)")
        print("endless loop:", r["error"]["type"])
        r = p.evaluate("App.Runner.run('print(\"a\"\\nprint(1)', false)")
        print("syntax error:", r["error"]["msg"], "line", r["error"]["line"])
        out = p.evaluate("""async () => { const bad = []; let n = 0, t0 = performance.now();
            const all = [].concat(...Object.values(App.courses).map(c => Object.values(c.items)));
            for (const it of all) { if (it.kind !== 'write') continue; n++;
              const g = await App.Runner.grade(it.solution, it.spec); if (!g.passed) bad.push(it.id);
              const s = await App.Runner.grade(it.starter || '', it.spec); if (s.passed) bad.push(it.id + ' (starter passes)'); }
            return { n, bad, ms: Math.round(performance.now() - t0) }; }""")
        print("reference solutions graded by Pyodide: %d, wrong results: %s, %d ms" % (out["n"], out["bad"], out["ms"]))
        assert not out["bad"]
        b.close()
finally:
    srv.terminate()
print("PYODIDE OK")
