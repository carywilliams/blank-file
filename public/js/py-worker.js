/* Runs Python off the main thread so a runaway program can be stopped by
   terminating the worker. Receives the harness source from the page. */
var api = null;
self.addEventListener("securitypolicyviolation", function (v) { self.postMessage({ type: "note", text: "blocked by page policy: " + v.violatedDirective + " " + v.blockedURI }); });
self.onmessage = function (e) {
  var m = e.data;
  if (m.type === "init") {
    try {
      self.postMessage({ type: "note", text: "worker started" });
      importScripts("py-boot.js");
      self.PyBoot.start(m.base, function (url) { try { importScripts(url); return Promise.resolve(); } catch (err) { return Promise.reject(err); } }, m.harness,
        function (t) { self.postMessage({ type: "note", text: t }); })
        .then(function (fn) { api = fn; self.postMessage({ type: "ready" }); },
              function (err) { self.postMessage({ type: "error", message: String((err && err.message) || err) }); });
    } catch (err) {
      self.postMessage({ type: "error", message: String((err && err.message) || err) });
    }
  } else if (m.type === "exec") {
    var out;
    try { out = api(m.payload); }
    catch (err) { out = JSON.stringify({ error: { type: "HarnessError", msg: String((err && err.message) || err), phase: "run" } }); }
    self.postMessage({ type: "result", id: m.id, out: out });
  }
};
