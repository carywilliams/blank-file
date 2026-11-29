/* Boot and routing. Views are named in the URL hash: #home, #course, #progress, #lesson. */
(function () {
  "use strict";
  var root, VIEWS = { home: 1, degree: 1, course: 1, progress: 1, lesson: 1 };
  App.go = function (view) { if (window.location.hash !== "#" + view) window.location.hash = view; else App.render(); };
  App.render = function () {
    var view = (window.location.hash || "#home").slice(1);
    if (!VIEWS[view]) view = "home";
    if (view === "lesson" && !App.Player.active()) { view = "home"; }
    if (view !== "lesson" && App.Player.active()) App.Player.abandon();
    document.body.className = "view-" + view;
    Array.prototype.forEach.call(document.querySelectorAll("nav a"), function (a) { a.classList.toggle("on", a.getAttribute("href") === "#" + view); });
    root.innerHTML = "";
    if (view === "lesson") App.Player.render(root);
    else if (view === "course") App.UI.renderCourse(root);
    else if (view === "degree") App.Degree.render(root);
    else if (view === "progress") App.UI.renderProgress(root);
    else App.UI.renderHome(root);
  };
  function badge() {
    var el = document.getElementById("sync");
    if (!el) return;
    var signedOut = App.Cloud.configured && !App.Cloud.session;
    el.textContent = App.Store.mode === "cloud" ? "Synced" : signedOut ? "Sign in to sync" : "This browser";
    el.title = App.Store.note; el.className = "sync " + App.Store.mode + (signedOut ? " signin" : "");
  }
  function engine() {
    var el = document.getElementById("engine"), R = App.Runner; if (!el) return;
    el.className = "sync engine " + R.status; el.innerHTML = "";
    if (R.status === "ready") el.textContent = "Python ready";
    else if (R.status === "loading") el.textContent = "Starting Python…";
    else if (R.status === "failed") {
      el.textContent = "Python did not start ";
      var b = document.createElement("button"); b.type = "button"; b.className = "linkbtn"; b.id = "engine-retry"; b.textContent = "Retry";
      b.onclick = function () { R.start(); }; el.appendChild(b);
    } else el.textContent = "";
    el.title = R.detail || "";
    var lg = document.getElementById("engine-log"); if (lg) lg.textContent = (R.log || []).join("\n");
    if (R.status === "ready" || R.status === "failed") {
      App.Store.reportHealth({ status: R.status, how: R.status === "ready" ? R.detail : "", ms: R.ms || 0, workerError: R.workerError || "", mainError: R.mainError || "", log: (R.log || []).slice(-20),
        ua: String(navigator.userAgent).slice(0, 200), at: Date.now() });
    }
  }
  /* The subject being studied: the saved choice, else the first subject of the degree track. */
  function focus() {
    var st = App.Store.state, list = App.UI.courseList();
    App.course = App.courses[st.focus] || list[0];
  }
  function boot() {
    root = document.getElementById("root");
    App.Store.init();
    focus();
    App.Store.onChange(function (what) { badge(); if (what === "replaced") focus(); if ((what === "replaced" || what === "auth") && !App.Player.active()) App.render(); });
    App.Tutor.init();
    window.addEventListener("hashchange", App.render);
    App.Runner.onChange(engine);
    badge(); App.render();
    setTimeout(function () { App.Runner.start(); }, 400);   // warm Python up so the first Run is instant
  }
  /* Courses are data: the manifest lists the curriculum files, and each is fetched at start-up. */
  function getJson(url) { return fetch(url, { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error(url + " (" + r.status + ")"); return r.json(); }); }
  function load() {
    return getJson("curriculum/index.json").then(function (index) {
      var jobs = index.courses.map(function (c) { return getJson("curriculum/" + c.file); });
      if (index.degree) jobs.push(getJson("curriculum/" + index.degree));
      return Promise.all(jobs).then(function (all) {
        index.courses.forEach(function (c, i) { App.registerCourse(all[i]); });
        if (index.degree) App.WGU = all[all.length - 1];
        App.order = index.courses.map(function (c) { return c.id; });
      });
    });
  }
  function begin() {
    load().then(boot, function (err) {
      document.getElementById("root").innerHTML = '<section class="card"><h1>The courses could not be loaded</h1><p>' + String(err.message || err).replace(/</g, "&lt;") + '</p><p>Check your connection and reload the page.</p></section>';
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", begin); else begin();
})();
