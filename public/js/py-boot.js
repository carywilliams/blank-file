/* Starts the Python runtime (Pyodide 0.26.4: CPython 3.12 compiled to WebAssembly) from
   this site's own py/ folder, then loads the grading harness. Shared by the worker and
   by the main-thread fallback. */
(function (g) {
  "use strict";
  /* base: absolute URL of py/. load(url) loads one script and returns a promise. note(text) reports progress. */
  function start(base, load, harness, note) {
    return load(base + "pyodide.js")
      .then(function () { note("starting the interpreter"); return g.loadPyodide({ indexURL: base }); })
      .then(function (py) {
        py.runPython(harness);
        note("python " + py.runPython("import sys; sys.version.split()[0]") + " ready");
        return py.globals.get("api");
      });
  }
  g.PyBoot = { start: start };
})(self);
