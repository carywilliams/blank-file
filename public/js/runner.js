/* Python execution client. Prefers a Web Worker (hard time limit by terminating
   it); falls back to the main thread, where the harness step limit still stops
   runaway loops. All results are plain objects produced by py/harness.py. */
(function () {
  "use strict";
  var PY = window.__PY_INDEX__ || new URL("py/", document.baseURI).href;   // bundled runtime; the override is a test hook
  var worker = null, readyP = null, seq = 0, pending = {}, mainApi = null, chain = Promise.resolve();
  var R = { status: "idle", detail: "", listeners: [] };

  R.log = [];
  function note(text) { R.log.push(Math.round((Date.now() - (R.t0 || Date.now())) / 100) / 10 + "s " + text); if (R.log.length > 40) R.log.shift(); R.listeners.forEach(function (f) { try { f(R); } catch (e) {} }); }
  try { document.addEventListener("securitypolicyviolation", function (v) { note("blocked by page policy: " + v.violatedDirective + " " + v.blockedURI); }); } catch (e) {}
  function set(status, detail) { R.status = status; R.detail = detail || ""; R.listeners.forEach(function (f) { try { f(R); } catch (e) {} }); }
  R.onChange = function (f) { R.listeners.push(f); };

  function spawnWorker() {
    return new Promise(function (resolve, reject) {
      var w, done = false;
      var timer = setTimeout(function () { if (!done) { done = true; try { w.terminate(); } catch (e) {} reject(new Error("Python took too long to start")); } }, 90000);
      try { w = new Worker("js/py-worker.js"); } catch (e) { clearTimeout(timer); reject(e); return; }
      w.onmessage = function (e) {
        var m = e.data;
        if (m.type === "note") { note(m.text); return; }
        if (m.type === "ready") { if (done) return; done = true; clearTimeout(timer); worker = w; resolve(); }
        else if (m.type === "error") { if (done) return; done = true; clearTimeout(timer); try { w.terminate(); } catch (x) {} reject(new Error(m.message)); }
        else if (m.type === "result" && pending[m.id]) { var p = pending[m.id]; delete pending[m.id]; clearTimeout(p.timer); p.resolve(JSON.parse(m.out)); }
      };
      w.onerror = function (e) { if (done) return; done = true; clearTimeout(timer); reject(new Error((e && e.message) || "worker failed")); };
      w.postMessage({ type: "init", base: new URL(PY, document.baseURI).href, harness: App.HARNESS });
    });
  }

  function loadScript(url) {
    return new Promise(function (resolve, reject) {
      var el = document.createElement("script");
      el.src = url; el.onload = function () { resolve(); }; el.onerror = function () { reject(new Error("could not load " + url.split("/").pop())); };
      document.head.appendChild(el);
    });
  }
  function startMain() {
    return (window.PyBoot ? Promise.resolve() : loadScript("js/py-boot.js")).then(function () {
      return window.PyBoot.start(new URL(PY, document.baseURI).href, loadScript, App.HARNESS, note);
    }).then(function (fn) { mainApi = fn; });
  }

  function start() {
    if (readyP) return readyP;
    if (window.__PY_ENDPOINT__) { set("ready", "test endpoint"); return (readyP = Promise.resolve()); }
    set("loading", "Starting Python. The first start takes a few seconds.");
    var t0 = Date.now(), workerErr = ""; R.t0 = t0; note("starting");
    readyP = spawnWorker().then(function () { R.ms = Date.now() - t0; set("ready", "worker"); }, function (e) {
      workerErr = String((e && e.message) || e); note("worker path failed: " + workerErr + "; trying the main thread");
      return startMain().then(function () { R.ms = Date.now() - t0; R.workerError = workerErr; set("ready", "main thread"); });
    }).catch(function (err) {
      readyP = null;
      R.workerError = workerErr; R.mainError = String((err && err.message) || err); note("main thread failed: " + R.mainError);
      set("failed", "Python could not start (" + R.mainError + "). Reload the page to try again.");
      throw err;
    });
    return readyP;
  }
  R.start = function () { return start().catch(function () {}); };

  function execNow(payload, timeoutMs) {
    if (window.__PY_ENDPOINT__) {
      return fetch(window.__PY_ENDPOINT__, { method: "POST", body: JSON.stringify(payload) }).then(function (r) { return r.json(); });
    }
    if (mainApi) {
      return new Promise(function (resolve) {
        setTimeout(function () {
          try { resolve(JSON.parse(mainApi(JSON.stringify(payload)))); }
          catch (e) { resolve({ error: { type: "HarnessError", msg: String(e), phase: "run" } }); }
        }, 0);
      });
    }
    return new Promise(function (resolve) {
      var id = ++seq;
      var timer = setTimeout(function () {
        delete pending[id];
        try { worker.terminate(); } catch (e) {}
        worker = null; readyP = null;
        resolve({ timeout: true, error: { type: "Timeout", phase: "run", msg: "The program was stopped after " + Math.round(timeoutMs / 1000) + " seconds." } });
        R.start();
      }, timeoutMs);
      pending[id] = { resolve: resolve, timer: timer };
      worker.postMessage({ type: "exec", id: id, payload: JSON.stringify(payload) });
    });
  }

  function exec(payload, timeoutMs) {
    var run = function () {
      return start().then(function () { return execNow(payload, timeoutMs || 10000); }, function () {
        return { unavailable: true, error: { type: "RunnerUnavailable", phase: "run", msg: R.detail || "Python is not available." } };
      });
    };
    chain = chain.then(run, run);
    return chain;
  }

  R.run = function (code, trace) { return exec({ fn: "run", code: code, trace: !!trace }); };
  R.grade = function (code, spec) { return exec({ fn: "grade", code: code, spec: spec }, 15000); };
  App.Runner = R;
})();
