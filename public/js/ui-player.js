/* The lesson player: one screen for levels, practice, reviews, checks, the
   placement check and projects. Instructions and help on the left; editor,
   output, step-through and grading feedback on the right. */
(function () {
  "use strict";
  var E = App.Engine, U = App.UI, h = U.h, P = {}, sess = null, lastActive = 0;
  var ROLE = { guided: "Guided exercise", independent: "Independent exercise", debug: "Debugging exercise", predict: "Predict the output", project: "Project stage" };
  var MODE = { review: "Retention review", check: "Independent assessment", diag: "Placement check", sim: "Practice assessment" };

  P.active = function () { return !!sess; };
  /* Read-only view of the open session, used by the automated walkthrough test. */
  P.current = function () { return sess ? { kind: sess.kind, id: sess.id, idx: sess.idx, pages: sess.pages.length, page: sess.pages[sess.idx], ended: sess.ended } : null; };
  P.open = function (s, start) {
    if (!s.pages.length) { App.go("home"); return; }
    sess = s; sess.idx = start || 0; sess.max = sess.idx; sess.states = {}; sess.results = []; sess.misses = 0; sess.ended = false;
    if (App.courses[s.course] && App.courses[s.course].subject === "sql") App.Sql.start(); else App.Runner.start();
    App.go("lesson");
  };
  P.close = function () { leavePage(); sess = null; App.go("home"); };
  P.abandon = function () { leavePage(); sess = null; };

  function st() { return App.Store.state; }
  /* The course of the page on screen. A practice assessment can mix pages from several courses. */
  function course() { var pg = sess && sess.pages[sess.idx]; return App.courses[(pg && pg.course) || (sess && sess.course)] || App.course; }
  function pstate(i) { return sess.states[i] || (sess.states[i] = { subs: 0, hints: 0, tutor: [], solutionShown: false, solved: false, failed: false, recorded: false, sec: 0, code: null, answer: "" }); }
  function assessed() { return !sess.assist; }

  function finishItem(page, ps, item, solved) {
    if (ps.recorded) return ps.outcome;
    ps.recorded = true;
    var now = Date.now(), mode = page.mode || sess.mode;
    var ev = { item: item.id, mode: mode, solved: solved, submissions: ps.subs, seconds: ps.sec, assist: { hints: ps.hints, tutor: ps.tutor.length, solution: ps.solutionShown } };
    ps.outcome = E.record(st(), course(), ev, now);
    if (mode === "diag" && solved) E.placeSection(st(), course(), page.section, now);
    if (!solved) sess.misses += 1;
    sess.results.push({ item: item, solved: solved, level: ps.outcome.level, events: ps.outcome.events, cumulative: !!page.cumulative });
    App.Store.addLog({ t: now, item: item.id, title: item.title, mode: MODE[mode] || (mode === "project" ? "Project" : "Practice"), ok: solved, lvl: ps.outcome.level, subs: ps.subs, sec: ps.sec });
    App.Store.recordAttempt({ item: item.id, title: item.title, course: course().id, comp: item.comp, kind: item.kind, mode: mode, solved: solved, level: ps.outcome.level,
      submissions: ps.subs, hints: ps.hints, tutor: ps.tutor.length, solution: ps.solutionShown, seconds: ps.sec });
    if (solved && sess.assist) App.Store.clearDraft(item.id);
    App.Store.save("main");
    return ps.outcome;
  }

  /* Leaving an unsolved exercise after three or more failed tries counts as a miss. */
  function leavePage() {
    if (!sess || sess.ended) return;
    var page = sess.pages[sess.idx], ps = sess.states[sess.idx];
    if (page && page.t === "item" && ps && !ps.recorded && !ps.solved) {
      var item = course().items[page.id];
      if (assessed() ? ps.subs >= 1 : ps.subs >= 3) finishItem(page, ps, item, false);
    }
  }

  function startCode(page, item) {
    if (item.chain) {
      var prev = App.Store.lastPassing(item.chain);
      if (prev) return prev.replace(/\s+$/, "") + "\n\n" + (item.stub || "");
    }
    return item.starter;
  }

  // -- rendering ----------------------------------------------------------------
  P.render = function (root) {
    if (!sess) { App.go("home"); return; }
    if (sess.ended) return renderEnd(root);
    var page = sess.pages[sess.idx], c = course();
    sess.max = Math.max(sess.max, sess.idx);
    if (sess.kind === "level") {
      var lv = st().levels[sess.id] || (st().levels[sess.id] = { page: 0, done: false });
      if (sess.idx > lv.page) { lv.page = sess.idx; App.Store.save("main"); }
      E.introduce(st(), sess.id, Date.now());
    }
    var left = h("section", { class: "p-left" }), right = h("section", { class: "p-right" }), foot = h("div", { class: "p-foot" });
    var steps = h("div", { class: "p-steps" }, sess.pages.map(function (p, i) {
      var s = sess.states[i];
      return h("span", { class: "step" + (i === sess.idx ? " on" : "") + (s && s.solved ? " ok" : "") + (s && s.failed ? " miss" : "") });
    }));
    root.appendChild(h("div", { class: "player" },
      h("div", { class: "p-head" },
        h("button", { class: "btn small ghost", id: "exit-btn", onclick: P.close }, "← Exit"),
        h("div", { class: "p-title" }, h("span", { class: "p-kind", text: MODE[sess.mode] || (sess.kind === "project" ? "Project" : sess.kind === "practice" ? "Targeted practice" : "Level") }), h("span", { text: sess.title })),
        steps, h("span", { class: "p-count", text: (sess.idx + 1) + " / " + sess.pages.length })),
      h("div", { class: "p-body" }, left, right), foot));

    var nextBtn = h("button", { class: "btn primary", id: "next-btn", onclick: next }, sess.idx === sess.pages.length - 1 ? "Finish" : "Next →");
    var backBtn = h("button", { class: "btn", id: "back-btn", disabled: sess.idx === 0 || assessed(), onclick: function () { go(sess.idx - 1); } }, "← Back");
    foot.appendChild(backBtn); foot.appendChild(h("span", { class: "grow" })); foot.appendChild(nextBtn);
    var ctx = { left: left, right: right, foot: foot, nextBtn: nextBtn, page: page };

    if (page.t === "item") {
      var item = c.items[page.id];
      if (item.kind === "predict") renderPredict(ctx, item);
      else if (item.kind === "answer") renderAnswer(ctx, item);
      else if (item.kind === "choice") renderChoice(ctx, item);
      else if (item.kind === "sql") renderSql(ctx, item);
      else renderWrite(ctx, item);
    } else renderText(ctx);
  };

  function go(i) { leavePage(); sess.idx = i; App.render(); window.scrollTo(0, 0); }
  function next() {
    var stop = sess.stopAfterMisses && sess.misses >= sess.stopAfterMisses;
    if (sess.idx >= sess.pages.length - 1 || stop) return finish();
    go(sess.idx + 1);
  }
  function finish() {
    leavePage();
    var now = Date.now(), s = st();
    if (sess.kind === "level") { s.levels[sess.id] = { page: sess.pages.length - 1, done: true }; }
    if (sess.kind === "check") sess.passed = E.finishCheck(s, course(), sess.id, now);
    if (sess.kind === "diag") { E.diagOf(s, App.courses[sess.course]).done = true; }
    if (sess.kind === "check" || sess.kind === "review" || sess.kind === "diag" || sess.kind === "sim") {
      App.Store.recordAssessment({ kind: sess.kind, ref: String(sess.id), course: sess.course, solved: sess.results.filter(function (r) { return r.solved; }).length, total: sess.results.length, passed: sess.kind === "check" ? !!sess.passed : undefined });
    }
    if (sess.kind === "sim") E.finishSim(s, sess.id, sess.results.filter(function (r) { return r.solved; }).length, sess.results.length, now);
    s.updatedAt = now;
    App.Store.save("main");
    sess.ended = true;
    App.render(); window.scrollTo(0, 0);
  }

  // -- text pages: concept, worked example, recap, project intro -------------------
  function renderText(ctx) {
    var page = ctx.page, c = course(), title, md, code;
    if (page.t === "recap") {
      var k = c.comps[page.comp];
      title = (page.prereq ? "First, a prerequisite: " : "Recap: ") + k.title; md = k.recap; code = k.recapCode;
      if (k.lang === "sql") { page = { t: page.t, lang: "sql", db: k.db }; }
    } else { title = page.title; md = page.md; code = page.code; }
    ctx.left.appendChild(h("div", { class: "badge", text: page.t === "example" ? "Worked example" : page.t === "recap" ? "Simpler explanation" : page.t === "intro" ? "Project brief" : "Concept" }));
    ctx.left.appendChild(h("h1", { text: title }));
    ctx.left.appendChild(h("div", { class: "prose", html: U.md(md) }));
    if (code && page.lang === "sql") {
      ctx.left.appendChild(h("p", { class: "muted small", text: "The query on the right is yours to change. Run it, edit it, break it. Nothing here is graded." }));
      tablesPanel(ctx.left, c.datasets[page.db]);
      sqlBench(ctx, { sql: code, original: code, db: page.db });
    } else if (code) {
      ctx.left.appendChild(h("p", { class: "muted small", text: "The code on the right is yours to change. Run it, step through it, break it. Nothing here is graded." }));
      workbench(ctx, { code: code, original: code, graded: false });
    } else if (page.t === "intro") ctx.right.appendChild(h("div", { class: "empty", text: "Read the brief, then press Next to start Stage 1." }));
    else { ctx.right.hidden = true; ctx.left.classList.add("wide"); }
  }

  /* Editor + toolbar + output + step-through. Returns handles used by graded pages. */
  function workbench(ctx, o) {
    var out = h("div", { class: "out-wrap" }), tracePanel = h("div", { class: "trace", hidden: true }), feedback = h("div", { class: "feedback" });
    var status = h("span", { class: "run-status muted small", "aria-live": "polite" });
    var edHost = h("div");
    var ed = App.Editor.create(edHost, { value: o.code, readOnly: o.readOnly, minLines: o.minLines || 6, onChange: function (v) { closeTrace(); if (o.onChange) o.onChange(v); } });
    var runBtn = h("button", { class: "btn", id: "run-btn", onclick: run }, "▶ Run");
    var stepBtn = h("button", { class: "btn", id: "step-btn", onclick: step }, "Step");
    var resetBtn = o.readOnly ? null : h("button", { class: "btn ghost", id: "reset-code-btn", title: "Put the starting code back", onclick: function () { ed.setValue(o.original); closeTrace(); out.innerHTML = ""; if (o.onChange) o.onChange(o.original); } }, "Reset");
    var bar = h("div", { class: "toolbar" }, runBtn, stepBtn, resetBtn, status, h("span", { class: "grow" }), o.checkBtn || null);
    ctx.right.appendChild(bar); ctx.right.appendChild(edHost); ctx.right.appendChild(tracePanel); ctx.right.appendChild(out); ctx.right.appendChild(feedback);
    var trace = null, ti = 0;

    function busy(on, msg) {
      [runBtn, stepBtn, o.checkBtn].forEach(function (b) { if (b) b.disabled = on || b._locked; });
      status.textContent = on ? (msg || (App.Runner.status === "ready" ? "Running…" : "Starting Python (first time takes a few seconds)…")) : "";
    }
    function errorBox(err) {
      var where = err.line ? "Line " + err.line + ": " : "";
      var title = err.type === "StepLimit" || err.type === "Timeout" ? "Stopped: the program did not finish" : where + err.type + ": " + err.msg;
      var help = U.explain(err);
      return h("div", { class: "err" }, h("div", { class: "err-title", text: title }),
        err.text ? h("pre", { class: "err-line", text: err.text + (err.col ? "\n" + new Array(err.col).join(" ") + "^" : "") }) : null,
        help ? h("div", { class: "err-help", html: U.md(help) }) : null);
    }
    function showRun(r) {
      out.innerHTML = "";
      if (r.unavailable) { out.appendChild(h("div", { class: "err" }, h("div", { class: "err-title", text: r.error.msg }))); return; }
      out.appendChild(h("div", { class: "out-label", text: "Output" }));
      out.appendChild(h("pre", { class: "out", id: "output", text: r.stdout ? r.stdout.replace(/\n$/, "") : (r.error ? "" : "(the program printed nothing)") }));
      if (r.error) { out.appendChild(errorBox(r.error)); ed.mark({ err: r.error.line }); }
    }
    function run() {
      closeTrace(); busy(true);
      return App.Runner.run(ed.getValue(), false).then(function (r) { busy(false); showRun(r); if (o.onRun) o.onRun(r); return r; });
    }
    function closeTrace() { if (trace) { trace = null; tracePanel.hidden = true; tracePanel.innerHTML = ""; ed.mark({}); } }
    function step() {
      if (trace) { if (ti < trace.steps.length - 1) { ti += 1; drawTrace(); } return; }
      busy(true);
      App.Runner.run(ed.getValue(), true).then(function (r) {
        busy(false);
        if (r.unavailable || !r.steps || (r.error && r.error.phase === "syntax")) { showRun(r); return; }
        out.innerHTML = ""; trace = r; ti = 0; drawTrace(); if (o.onRun) o.onRun(r);
      });
    }
    function drawTrace() {
      var steps = trace.steps, cur = steps[ti], prev = ti > 0 ? steps[ti - 1] : null, last = ti === steps.length - 1;
      var changed = {}, notes = [];
      if (prev) {
        var before = {};
        if (prev.scope === cur.scope) prev.vars.forEach(function (v) { before[v[0]] = v[2]; });
        else notes.push(cur.scope === "main program" ? "Back in the main program." : "Now inside " + cur.scope + ".");
        if (prev.scope === cur.scope) cur.vars.forEach(function (v) {
          if (!(v[0] in before)) { changed[v[0]] = 1; notes.push("`" + v[0] + "` was created with the value `" + v[2] + "`."); }
          else if (before[v[0]] !== v[2]) { changed[v[0]] = 1; notes.push("`" + v[0] + "` changed from `" + before[v[0]] + "` to `" + v[2] + "`."); }
        });
        var printed = trace.stdout.slice(prev.out, cur.out);
        if (printed) notes.push("It printed: `" + printed.replace(/\n$/, "").replace(/\n/g, " / ") + "`");
      }
      var headline = !prev ? "Ready to run line " + cur.line + ". Nothing has happened yet."
        : "Line " + prev.line + " ran." + (notes.length ? "" : " No variable changed.");
      var tail = last ? (trace.error ? "The program stopped here with an error." : "The program has finished.") : "Next: line " + cur.line + ".";
      ed.mark({ cur: last ? null : cur.line, err: last && trace.error ? trace.error.line : null });
      tracePanel.hidden = false; tracePanel.innerHTML = "";
      tracePanel.appendChild(h("div", { class: "trace-head" },
        h("strong", { text: "Step " + (ti + 1) + " of " + steps.length }), h("span", { class: "muted small", text: cur.scope }), h("span", { class: "grow" }),
        h("button", { class: "btn small", disabled: ti === 0, onclick: function () { ti -= 1; drawTrace(); } }, "← Back"),
        h("button", { class: "btn small primary", id: "trace-next", disabled: last, onclick: function () { ti += 1; drawTrace(); } }, "Next step →"),
        h("button", { class: "btn small ghost", onclick: closeTrace }, "Close")));
      tracePanel.appendChild(h("div", { class: "trace-note", id: "trace-note", html: U.md(headline + " " + notes.join(" ") + " " + tail) }));
      if (last && trace.error) tracePanel.appendChild(errorBox(trace.error));
      var rows = cur.vars.map(function (v) { return h("tr", { class: changed[v[0]] ? "chg" : "" }, h("td", { text: v[0] }), h("td", { text: v[1] }), h("td", { text: v[2] })); });
      tracePanel.appendChild(cur.vars.length ? h("table", { class: "vars" }, h("thead", {}, h("tr", {}, h("th", { text: "Name" }), h("th", { text: "Type" }), h("th", { text: "Value" }))), h("tbody", {}, rows))
        : h("p", { class: "muted small", text: "No variables yet." }));
      var sofar = trace.stdout.slice(0, cur.out);
      tracePanel.appendChild(h("div", { class: "out-label", text: "Output so far" }));
      tracePanel.appendChild(h("pre", { class: "out", text: sofar ? sofar.replace(/\n$/, "") : "(nothing yet)" }));
      if (trace.truncated && last) tracePanel.appendChild(h("p", { class: "muted small", text: "Only the first 400 steps are shown." }));
    }
    return { ed: ed, busy: busy, feedback: feedback, out: out, errorBox: errorBox, run: run, runBtn: runBtn, stepBtn: stepBtn, closeTrace: closeTrace };
  }

  // -- predict the output ------------------------------------------------------------
  function renderPredict(ctx, item) {
    var ps = pstate(sess.idx), c = course(), k = c.comps[item.comp];
    ctx.left.appendChild(h("div", { class: "badge", text: ROLE.predict }));
    ctx.left.appendChild(h("h1", { text: "What does this program print?" }));
    ctx.left.appendChild(h("div", { class: "prose", html: U.md("Read the code on the right and trace it in your head. Type exactly what it prints, one line of output per line. **Run** and **Step** unlock after you answer.") }));
    var input = h("textarea", { id: "predict-input", class: "answer", rows: "5", spellcheck: "false", "aria-label": "Your predicted output", placeholder: "Type the output here" });
    input.value = ps.answer;
    input.addEventListener("input", function () { ps.answer = input.value; });
    var fb = h("div", { class: "feedback" });
    var checkBtn = h("button", { class: "btn primary", id: "check-btn", onclick: check }, "Check prediction");
    ctx.left.appendChild(input); ctx.left.appendChild(h("div", { class: "row" }, checkBtn)); ctx.left.appendChild(fb);
    ctx.left.appendChild(h("p", { class: "muted small", text: "Competency: " + k.n + " " + k.title }));
    var wb = workbench(ctx, { code: item.code, original: item.code, readOnly: true });
    function lock() { var open = ps.solved || ps.subs >= 2; [wb.runBtn, wb.stepBtn].forEach(function (b) { b._locked = !open; b.disabled = !open; }); ctx.nextBtn.disabled = !(ps.solved || sess.idx < sess.max); }
    function norm(s) { return s.replace(/\r/g, "").split("\n").map(function (l) { return l.replace(/\s+$/, ""); }).join("\n").replace(/\n+$/, ""); }
    function check() {
      if (!input.value.trim()) { fb.innerHTML = ""; fb.appendChild(h("div", { class: "note warn", text: "Type your prediction first." })); return; }
      wb.busy(true);
      App.Runner.run(item.code, false).then(function (r) {
        wb.busy(false);
        if (r.unavailable || r.timeout) { fb.innerHTML = ""; fb.appendChild(h("div", { class: "note warn", text: r.error.msg })); return; }
        ps.subs += 1;
        var want = norm(r.stdout), got = norm(input.value);
        App.Store.recordSubmission({ item: item.id, course: c.id, mode: ctx.page.mode || sess.mode, content: input.value, passed: want === got, summary: "predicted output" });
        fb.innerHTML = "";
        if (want === got) {
          ps.solved = true; finishItem(ctx.page, ps, item, true);
          fb.appendChild(h("div", { class: "note good", id: "result-banner", text: ps.subs === 1 ? "Correct on the first try." : "Correct." }));
          fb.appendChild(h("p", { class: "muted small", text: "Step through the program now to confirm how each line produced that output." }));
        } else {
          var w = want.split("\n"), g = got.split("\n"), i = 0;
          while (i < w.length && i < g.length && w[i] === g[i]) i++;
          var msg = g.length !== w.length && i >= Math.min(g.length, w.length)
            ? "Not yet. The program prints " + w.length + " line" + (w.length === 1 ? "" : "s") + "; you typed " + g.length + "."
            : "Not yet. Your line " + (i + 1) + " does not match.";
          fb.appendChild(h("div", { class: "note bad", id: "result-banner", text: msg }));
          fb.appendChild(h("p", { class: "muted small", text: ps.subs >= 2 ? "Step is now unlocked. Step through the program, watch the variables, then correct your answer." : "Trace it again line by line. Keep track of each variable on paper if it helps." }));
        }
        lock();
      });
    }
    lock();
  }

  // -- write / fix / project exercises -------------------------------------------------
  function renderWrite(ctx, item) {
    var page = ctx.page, ps = pstate(sess.idx), c = course(), k = item.comp ? c.comps[item.comp] : null, mode = page.mode || sess.mode;
    if (ps.code == null) ps.code = (sess.assist && App.Store.getDraft(item.id)) || startCode(page, item);
    var original = startCode(page, item);
    var left = ctx.left;
    left.appendChild(h("div", { class: "badge" + (assessed() ? " strict" : ""), text: assessed() ? (page.cumulative ? "Cumulative item" : MODE[sess.mode]) : ROLE[item.role] }));
    left.appendChild(h("h1", { text: item.title }));
    if (item.role === "debug" && !/^This program|^The function/.test(item.prompt)) left.appendChild(h("p", { class: "prose", text: "The code on the right has a bug. Find it and fix it." }));
    left.appendChild(h("div", { class: "prose", html: U.md(item.prompt) }));
    if (item.spec.tests[0].pre === null && item.starter.indexOf(c.sep) >= 0)
      left.appendChild(h("p", { class: "muted small", text: "Write below the marked line. The tests replace the data above it with other values, so leave that line in place." }));
    if (assessed()) left.appendChild(h("p", { class: "note strictnote", text: "Hints and the tutor are off. You have " + sess.maxSubmissions + " submissions." + (page.cumulative ? " This item comes from an earlier section." : "") }));

    var checkBtn = h("button", { class: "btn primary", id: "check-btn", onclick: check }, "Check answer");
    var wb = workbench(ctx, { code: ps.code, original: original, minLines: 8, checkBtn: checkBtn,
      onChange: function (v) { ps.code = v; if (sess.assist) saveDraft(); } });
    var draftTimer = null;
    function saveDraft() { clearTimeout(draftTimer); draftTimer = setTimeout(function () { if (!ps.solved) App.Store.setDraft(item.id, ps.code); }, 900); }

    // help row ---------------------------------------------------------------
    var panels = h("div", { class: "panels" }), helpRow = h("div", { class: "help-row" });
    var hintBtn, tutorBtn, histBtn, solBtn, swapBtn;
    if (sess.assist) {
      hintBtn = h("button", { class: "btn small", id: "hint-btn", onclick: hint });
      tutorBtn = h("button", { class: "btn small", id: "tutor-btn", onclick: function () { toggle("tutor"); } }, "Tutor");
      histBtn = h("button", { class: "btn small", id: "history-btn", onclick: function () { toggle("history"); } }, "History");
      solBtn = h("button", { class: "btn small ghost", id: "solution-btn", hidden: true, onclick: function () { toggle("solution"); } }, "Reference solution");
      swapBtn = h("button", { class: "btn small ghost", id: "swap-btn", hidden: true, onclick: swap }, "Try a different problem");
      [hintBtn, tutorBtn, histBtn, solBtn, swapBtn].forEach(function (b) { helpRow.appendChild(b); });
      left.appendChild(helpRow);
    }
    left.appendChild(panels);
    if (k) left.appendChild(h("p", { class: "muted small", text: "Competency: " + k.n + " " + k.title + " (" + E.LABEL[E.status(st(), k.id)] + ")" }));
    var hintsBox = h("div", { class: "panel", hidden: true }), tutorBox = h("div", { class: "panel", hidden: true }), histBox = h("div", { class: "panel", hidden: true }), solBox = h("div", { class: "panel", hidden: true });
    [hintsBox, tutorBox, histBox, solBox].forEach(function (b) { panels.appendChild(b); });
    var boxes = { tutor: tutorBox, history: histBox, solution: solBox };

    function refreshHelp() {
      if (!sess.assist) return;
      var left3 = item.hints.length - ps.hints;
      hintBtn.textContent = left3 > 0 ? "Hint " + (ps.hints + 1) + " of " + item.hints.length : "No more hints";
      hintBtn.disabled = left3 <= 0;
      var stuck = ps.hints >= item.hints.length || ps.subs >= 3;
      solBtn.hidden = !!sess.noSolution || !(stuck || ps.solved);
      swapBtn.hidden = !(E.isEvidence(item) && ps.subs >= 3 && !ps.solved && sess.kind !== "project" && c.comps[item.comp].pool.length > 1);
      drawHints();
    }
    function drawHints() {
      hintsBox.hidden = ps.hints === 0; hintsBox.innerHTML = "";
      for (var i = 0; i < ps.hints; i++) hintsBox.appendChild(h("div", { class: "hint" }, h("div", { class: "hint-n", text: "Hint " + (i + 1) }), h("div", { class: "prose", html: U.md(item.hints[i]) })));
    }
    function hint() { if (ps.hints < item.hints.length) { ps.hints += 1; refreshHelp(); } }
    function toggle(name) {
      var box = boxes[name], show = box.hidden;
      Object.keys(boxes).forEach(function (n) { boxes[n].hidden = true; });
      if (!show) return;
      box.hidden = false;
      if (name === "history") drawHistory();
      if (name === "tutor") drawTutor();
      if (name === "solution") drawSolution();
    }
    function drawHistory() {
      histBox.innerHTML = "";
      var list = App.Store.hist[item.id] || [];
      histBox.appendChild(h("div", { class: "panel-title", text: "Your last submissions" }));
      if (!list.length) { histBox.appendChild(h("p", { class: "muted small", text: "Nothing submitted yet." })); return; }
      list.forEach(function (e) {
        histBox.appendChild(h("div", { class: "hist" }, h("span", { class: "small", text: new Date(e.t).toLocaleString() + (e.ok ? ", passed" : ", not passed") }),
          h("button", { class: "btn small", onclick: function () { wb.ed.setValue(e.c); ps.code = e.c; } }, "Restore")));
      });
    }
    function drawSolution() {
      solBox.innerHTML = "";
      if (!ps.solved && !ps.solutionShown) {
        solBox.appendChild(h("p", { class: "prose", text: "Viewing the answer means this exercise cannot count as independent work. You will be given a different problem on the same idea later." }));
        solBox.appendChild(h("div", { class: "row" },
          h("button", { class: "btn small", id: "solution-yes", onclick: function () { ps.solutionShown = true; drawSolution(); } }, "Show it"),
          h("button", { class: "btn small ghost", onclick: function () { solBox.hidden = true; } }, "Keep trying")));
        return;
      }
      solBox.appendChild(h("div", { class: "panel-title", text: "Reference solution" }));
      solBox.appendChild(h("pre", { class: "sample code", html: App.Editor.highlight(item.solution) }));
      solBox.appendChild(h("div", { class: "prose", html: U.md(item.explain) }));
      if (ps.solved) solBox.appendChild(h("p", { class: "muted small", text: "Yours does not need to match. Any program that passes the tests is correct." }));
    }
    function drawTutor() {
      tutorBox.innerHTML = "";
      tutorBox.appendChild(h("div", { class: "panel-title", text: "Tutor" }));
      if (!App.Tutor.ready) { tutorBox.appendChild(h("p", { class: "muted small", text: App.Tutor.note || "The tutor is not available here." })); return; }
      tutorBox.appendChild(h("p", { class: "muted small", text: "The tutor asks questions and points you to the next step. It will not write the answer. Each message counts as assistance." }));
      var thread = h("div", { class: "thread" });
      ps.tutor.forEach(function (t) { thread.appendChild(h("div", { class: "msg me", text: t.q })); thread.appendChild(h("div", { class: "msg", text: t.a })); });
      var box = h("textarea", { id: "tutor-input", rows: "2", "aria-label": "Question for the tutor", placeholder: "Ask about this exercise" });
      var send = h("button", { class: "btn small primary", id: "tutor-send", onclick: function () { ask(box.value.trim()); } }, "Ask");
      function ask(q) {
        if (!q) return;
        send.disabled = true;
        var mine = h("div", { class: "msg me", text: q }), reply = h("div", { class: "msg", text: "Thinking…" });
        thread.appendChild(mine); thread.appendChild(reply); box.value = "";
        var entry = { q: q, a: "" };
        if (!ps.solved) ps.tutor.push(entry);
        var weak = Object.keys(st().comp).filter(function (id) { return st().comp[id].work && c.comps[id]; }).map(function (id) { return c.comps[id].title; });
        App.Tutor.ask({ task: item.prompt, code: wb.ed.getValue(), result: ps.lastSummary || "not run yet", competency: k ? k.title : "project", status: k ? E.LABEL[E.status(st(), k.id)] : "",
          hintsShown: ps.hints, solution: item.solution, weak: weak, history: ps.tutor.slice(0, -1) }, q, function (text) { reply.textContent = text || "Thinking…"; })
          .then(function (text) { entry.a = text; reply.textContent = text; }, function (err) {
            reply.textContent = err && err.code === "rate_limited" ? "The tutor is busy. Try again in a minute." : "The tutor could not answer just now.";
            if (err && err.code === "not_granted") { App.Tutor.ready = false; App.Tutor.note = "The tutor was not allowed in this view."; }
            var at = ps.tutor.indexOf(entry); if (at >= 0) ps.tutor.splice(at, 1);
          }).then(function () { send.disabled = false; });
      }
      tutorBox.appendChild(thread);
      tutorBox.appendChild(h("div", { class: "row" },
        h("button", { class: "btn small", onclick: function () { ask("Explain the error or failing test I am seeing, in simple terms."); } }, "Explain what went wrong"),
        h("button", { class: "btn small", onclick: function () { ask("Give me one small nudge toward the next step, without code."); } }, "Give me a nudge")));
      tutorBox.appendChild(box); tutorBox.appendChild(h("div", { class: "row" }, send));
    }
    function swap() {
      finishItem(page, ps, item, false);
      page.id = E.pickVariant(st(), c, item.comp, [item.id]);
      sess.states[sess.idx] = null;
      App.render();
    }

    // grading ----------------------------------------------------------------
    function summarize(g) {
      if (g.syntax) return "SyntaxError line " + g.syntax.line + ": " + g.syntax.msg;
      var bad = (g.tests || []).filter(function (t) { return !t.ok; })[0];
      if (!bad) return g.static && g.static.length ? "Tests pass but a requirement is unmet: " + g.static[0] : "All tests pass";
      if (bad.error) return "Test '" + bad.name + "' stopped with " + bad.error.type + " on line " + bad.error.line + ": " + bad.error.msg;
      return "Test '" + bad.name + "' failed: " + bad.diffs.map(function (d) { return d.what + " expected " + JSON.stringify(d.expected) + " got " + JSON.stringify(d.got); }).join("; ");
    }
    function firstDiff(exp, got) {
      var a = exp.replace(/\n$/, "").split("\n"), b = got.replace(/\n$/, "").split("\n");
      if (!got.trim()) return "Your program printed nothing.";
      for (var i = 0; i < Math.max(a.length, b.length); i += 1) {
        if (i >= b.length) return "Your output stops after line " + b.length + ". Line " + (i + 1) + " is missing.";
        if (i >= a.length) return "Your output has an extra line " + (i + 1) + " that is not expected.";
        if (a[i] !== b[i]) return "The first difference is on line " + (i + 1) + " of the output.";
      }
      return "";
    }
    function diffBox(d) {
      if (d.what === "output") return h("div", { class: "diff" },
        d.close ? h("p", { class: "small", text: "Very close: only spacing or capital letters differ." }) : null,
        h("p", { class: "small", text: firstDiff(d.expected || "", d.got || "") }),
        h("div", { class: "cols" }, h("div", {}, h("div", { class: "out-label", text: "Expected output" }), h("pre", { class: "out", text: d.expected || "(nothing)" })),
          h("div", {}, h("div", { class: "out-label", text: "Your output" }), h("pre", { class: "out", text: d.got || "(nothing)" }))));
      if (d.missing) return h("p", { class: "diff", html: U.md("Your code never creates a " + d.what.replace("variable ", "variable named `") + "`. Check the spelling.") });
      return h("p", { class: "diff", html: U.md("The " + d.what.replace(/^variable (.*)$/, "variable `$1`") + " should be `" + U.pyRepr(d.expected) + "` but is `" + U.pyRepr(d.got) + "`.") });
    }
    function drawFeedback(g) {
      var fb = wb.feedback; fb.innerHTML = ""; wb.out.innerHTML = "";
      if (g.marker_missing) { fb.appendChild(h("div", { class: "note warn", html: U.md("The line `" + c.sep + "` is missing, so the tests cannot swap in other data. Press **Reset** to restore the starting code, then add your code below that line.") })); return; }
      if (g.syntax) { fb.appendChild(h("div", { class: "note bad", id: "result-banner", text: "The code could not run." })); fb.appendChild(wb.errorBox(g.syntax)); wb.ed.mark({ err: g.syntax.line }); return; }
      var passedN = g.tests.filter(function (t) { return t.ok; }).length;
      fb.appendChild(h("div", { class: "note " + (g.passed ? "good" : "bad"), id: "result-banner", text: g.passed ? "All " + g.tests.length + " tests pass." : passedN + " of " + g.tests.length + " tests pass." }));
      fb.appendChild(h("ul", { class: "tests" }, g.tests.map(function (t) { return h("li", { class: t.ok ? "ok" : "no" }, h("span", { class: "mark", text: t.ok ? "✓" : "✗" }), h("code", { text: t.name })); })));
      g.static.forEach(function (m) { fb.appendChild(h("div", { class: "note warn", text: m })); });
      var bad = g.tests.filter(function (t) { return !t.ok; })[0];
      if (bad) {
        var box = h("div", { class: "fail" }, h("div", { class: "panel-title", text: "First failing test: " + bad.name }));
        if (bad.pre) { box.appendChild(h("div", { class: "out-label", text: "Data used in this test" })); box.appendChild(h("pre", { class: "sample", text: bad.pre })); }
        if (bad.error) { box.appendChild(wb.errorBox(bad.error)); if (!bad.pre) wb.ed.mark({ err: bad.error.line }); }
        bad.diffs.forEach(function (d) { box.appendChild(diffBox(d)); });
        fb.appendChild(box);
      }
    }
    function drawOutcome() {
      if (!ps.recorded) return;
      var o = ps.outcome, fb = wb.feedback, ev = o.events, lines = [];
      if (ps.solved) {
        lines.push("**Solved: " + E.ASSIST_LABEL[o.level].toLowerCase() + ".**");
        if (ev.indexOf("demonstrated") >= 0) lines.push("Competency demonstrated. The section check will confirm it without hints.");
        if (ev.indexOf("needs_independent") >= 0) lines.push("This counts as practice, not as proof. A fresh problem on the same idea has been added to your queue to solve without help.");
        if (ev.indexOf("recovered") >= 0) lines.push("Back to Mastered. The next review is tomorrow.");
        if (ev.indexOf("mastered") >= 0) lines.push("Mastered. The first retention review is due tomorrow.");
        if (ev.indexOf("review_passed") >= 0) lines.push("Review passed. The next one is further out.");
        if (ev.indexOf("review_slow") >= 0) lines.push("Review passed on the last try. The same interval will be repeated.");
        if (mode === "diag") lines.push("This section can be tested out of with its section check.");
        if (item.role === "guided") lines.push("Next comes a problem with less support.");
      } else {
        lines.push("**Not solved.**");
        if (ev.indexOf("review_failed") >= 0) lines.push("This competency is marked Review required. A short practice session has been added to your queue.");
        if (ev.indexOf("check_failed") >= 0) lines.push("This competency goes back to practice. You can retake the check after the practice session.");
        if (mode === "diag") lines.push("You will start this section from its first level.");
      }
      fb.appendChild(h("div", { class: "outcome " + (ps.solved ? "good" : "bad"), id: "outcome", html: U.md(lines.join(" ")) }));
      if (!sess.noSolution && (assessed() || ps.solved)) {
        fb.appendChild(h("details", { class: "ref" }, h("summary", { text: "Compare with a reference solution" }),
          h("pre", { class: "sample code", html: App.Editor.highlight(item.solution) }), h("div", { class: "prose", html: U.md(item.explain) })));
      }
    }
    function lockIfDone() {
      var done = ps.solved || ps.failed;
      ctx.nextBtn.disabled = !(done || sess.idx < sess.max);
      checkBtn._locked = done && assessed(); checkBtn.disabled = checkBtn._locked;
      if (assessed() && done) wb.ed.setReadOnly(true);
      if (assessed() && !done) checkBtn.textContent = "Check answer (" + (sess.maxSubmissions - ps.subs) + " left)";
    }
    function check() {
      var code = wb.ed.getValue();
      if (code.indexOf("____") >= 0) { wb.feedback.innerHTML = ""; wb.feedback.appendChild(h("div", { class: "note warn", id: "result-banner", text: "Replace every ____ blank with your own code first." })); return; }
      wb.closeTrace(); wb.busy(true, App.Runner.status === "ready" ? "Running the tests…" : null);
      App.Runner.grade(code, item.spec).then(function (g) {
        wb.busy(false);
        if (g.unavailable || g.timeout || !g.tests) {
          wb.feedback.innerHTML = "";
          wb.feedback.appendChild(wb.errorBox(g.error || { type: "Timeout", msg: "" }));
          if (!g.timeout) return;
          g = { passed: false, syntax: null, static: [], marker_missing: false, tests: [{ name: "Program finishes in time", ok: false, diffs: [], error: g.error }] };
        }
        if (g.marker_missing) { drawFeedback(g); return; }
        ps.subs += 1; ps.lastSummary = summarize(g);
        App.Store.addHistory(item.id, code, g.passed);
        App.Store.recordSubmission({ item: item.id, course: c.id, mode: mode, content: code, passed: g.passed, summary: ps.lastSummary });
        drawFeedback(g);
        if (g.passed) { ps.solved = true; finishItem(page, ps, item, true); }
        else if (sess.maxSubmissions && ps.subs >= sess.maxSubmissions) { ps.failed = true; finishItem(page, ps, item, false); }
        drawOutcome(); refreshHelp(); lockIfDone();
        if (!g.passed && !assessed() && ps.subs === 3) wb.feedback.appendChild(h("div", { class: "note", html: U.md("Three tries so far. Use **Step** to watch the variables, take a hint, or ask the tutor. If this problem is not clicking, **Try a different problem** on the same idea.") }));
      });
    }
    if (assessed() && !ps.solved && !ps.failed) {
      ctx.foot.insertBefore(h("button", { class: "btn ghost", id: "skip-btn", onclick: function () { ps.failed = true; finishItem(page, ps, item, false); wb.feedback.innerHTML = ""; drawOutcome(); lockIfDone(); } }, "I can't solve this one"), ctx.nextBtn);
    }
    refreshHelp(); lockIfDone();
    if (ps.recorded) drawOutcome();
  }


  // -- shared pieces for typed-answer and quiz items ---------------------------------
  function outcomeBox(ps, item, mode) {
    var o = ps.outcome, ev = o.events, lines = [];
    if (ps.solved) {
      lines.push("**Solved: " + E.ASSIST_LABEL[o.level].toLowerCase() + ".**");
      if (ev.indexOf("demonstrated") >= 0) lines.push("Competency demonstrated. The section check will confirm it without hints.");
      if (ev.indexOf("needs_independent") >= 0) lines.push("This counts as practice, not as proof. A fresh problem on the same idea has been added to your queue to solve without help.");
      if (ev.indexOf("recovered") >= 0) lines.push("Back to Mastered. The next review is tomorrow.");
      if (ev.indexOf("mastered") >= 0) lines.push("Mastered. The first retention review is due tomorrow.");
      if (ev.indexOf("review_passed") >= 0) lines.push("Review passed. The next one is further out.");
      if (ev.indexOf("review_slow") >= 0) lines.push("Review passed on the last try. The same interval will be repeated.");
      if (mode === "diag") lines.push("This section can be tested out of with its section check.");
      if (item.role === "guided") lines.push("Next comes a problem with less support.");
    } else {
      lines.push("**Not solved.**");
      if (ev.indexOf("needs_practice") >= 0) lines.push("A short practice session on this idea has been added to your queue.");
      if (ev.indexOf("review_failed") >= 0) lines.push("This competency is marked Review required. A short practice session has been added to your queue.");
      if (ev.indexOf("check_failed") >= 0) lines.push("This competency goes back to practice. You can retake the check after the practice session.");
      if (mode === "diag") lines.push("You will start this section from its first level.");
    }
    return h("div", { class: "outcome " + (ps.solved ? "good" : "bad"), id: "outcome", html: U.md(lines.join(" ")) });
  }
  function itemHead(ctx, item, k) {
    var left = ctx.left, page = ctx.page;
    left.appendChild(h("div", { class: "badge" + (assessed() ? " strict" : ""), text: assessed() ? (page.cumulative ? "Cumulative item" : MODE[sess.mode]) : (item.kind === "choice" && item.role !== "guided" ? "Quiz question" : ROLE[item.role]) }));
    left.appendChild(h("h1", { text: item.title }));
    left.appendChild(h("div", { class: "prose", html: U.md(item.prompt) }));
    if (item.method && !assessed()) left.appendChild(h("div", { class: "method" }, h("div", { class: "panel-title", text: "Method" }), h("div", { class: "prose", html: U.md(item.method) })));
  }
  function compLine(left, k) { if (k) left.appendChild(h("p", { class: "muted small", text: "Competency: " + k.n + " " + k.title + " (" + E.LABEL[E.status(st(), k.id)] + ")" })); }
  function tutorPanel(box, ps, item, k, work, summary) {
    box.innerHTML = "";
    box.appendChild(h("div", { class: "panel-title", text: "Tutor" }));
    if (!App.Tutor.ready) { box.appendChild(h("p", { class: "muted small", text: App.Tutor.note || "The tutor is not available here." })); return; }
    box.appendChild(h("p", { class: "muted small", text: "The tutor asks questions and points you to the next step. It will not give the answer. Each message counts as assistance." }));
    var thread = h("div", { class: "thread" });
    ps.tutor.forEach(function (t) { thread.appendChild(h("div", { class: "msg me", text: t.q })); thread.appendChild(h("div", { class: "msg", text: t.a })); });
    var input = h("textarea", { id: "tutor-input", rows: "2", "aria-label": "Question for the tutor", placeholder: "Ask about this problem" });
    var send = h("button", { class: "btn small primary", id: "tutor-send", onclick: function () {
      var q = input.value.trim(); if (!q || send.disabled) return;
      var entry = { q: q, a: "" }, reply = h("div", { class: "msg", text: "Thinking…" });
      if (!ps.solved) ps.tutor.push(entry);
      thread.appendChild(h("div", { class: "msg me", text: q })); thread.appendChild(reply); input.value = ""; send.disabled = true;
      var weak = Object.keys(st().comp).filter(function (id) { return st().comp[id].work && course().comps[id]; }).map(function (id) { return course().comps[id].title; }).slice(0, 5);
      App.Tutor.ask({ task: item.prompt, code: work(), result: summary() || "nothing submitted yet", competency: k ? k.title : "", status: k ? E.LABEL[E.status(st(), k.id)] : "",
        hintsShown: ps.hints, solution: item.explain, weak: weak, history: ps.tutor.slice(0, -1) }, q, function (text) { reply.textContent = text || "Thinking…"; })
        .then(function (text) { entry.a = text; reply.textContent = text; }, function (err) {
          reply.textContent = err && err.code === "rate_limited" ? "The tutor is busy. Try again in a minute." : "The tutor could not answer just now.";
          if (err && err.code === "not_granted") { App.Tutor.ready = false; App.Tutor.note = "The tutor was not allowed in this view."; }
          var at = ps.tutor.indexOf(entry); if (at >= 0) ps.tutor.splice(at, 1);
        }).then(function () { send.disabled = false; });
    } }, "Ask");
    box.appendChild(thread); box.appendChild(input); box.appendChild(h("div", { class: "row" }, send));
  }

  // -- typed answers: maths problems ----------------------------------------------------
  function renderAnswer(ctx, item) {
    var page = ctx.page, ps = pstate(sess.idx), c = course(), k = item.comp ? c.comps[item.comp] : null, mode = page.mode || sess.mode, left = ctx.left;
    if (!ps.inputs) ps.inputs = item.parts.map(function () { return ""; });
    itemHead(ctx, item, k);
    if (assessed()) left.appendChild(h("p", { class: "note strictnote", text: "Hints and the tutor are off. You have " + sess.maxSubmissions + " submissions." + (page.cumulative ? " This item comes from an earlier section." : "") }));
    var panels = h("div", { class: "panels" }), hintBtn, solBtn, swapBtn;
    var hintsBox = h("div", { class: "panel", hidden: true }), tutorBox = h("div", { class: "panel", hidden: true }), solBox = h("div", { class: "panel", hidden: true });
    if (sess.assist) {
      hintBtn = h("button", { class: "btn small", id: "hint-btn", onclick: function () { if (ps.hints < item.hints.length) { ps.hints += 1; help(); } } });
      solBtn = h("button", { class: "btn small ghost", id: "solution-btn", hidden: true, onclick: function () { tutorBox.hidden = true; solBox.hidden = !solBox.hidden; drawSolution(); } }, "Worked solution");
      swapBtn = h("button", { class: "btn small ghost", id: "swap-btn", hidden: true, onclick: function () { finishItem(page, ps, item, false); page.id = E.pickVariant(st(), c, item.comp, [item.id]); sess.states[sess.idx] = null; App.render(); } }, "Try a different problem");
      left.appendChild(h("div", { class: "help-row" }, hintBtn,
        h("button", { class: "btn small", id: "tutor-btn", onclick: function () { solBox.hidden = true; tutorBox.hidden = !tutorBox.hidden; if (!tutorBox.hidden) tutorPanel(tutorBox, ps, item, k, function () { return "Typed answers: " + JSON.stringify(ps.inputs); }, function () { return ps.lastSummary; }); } }, "Tutor"), solBtn, swapBtn));
    }
    [hintsBox, tutorBox, solBox].forEach(function (b) { panels.appendChild(b); });
    left.appendChild(panels); compLine(left, k);

    var fb = h("div", { class: "feedback" }), fields = [];
    var form = h("div", { class: "answer-form" }, h("h2", { text: item.parts.length > 1 ? "Your answers" : "Your answer" }));
    item.parts.forEach(function (p, i) {
      var inp = h("input", { type: "text", class: "ans", id: "ans-" + i, autocomplete: "off", autocapitalize: "off", spellcheck: "false", "aria-label": p.label || "Answer", placeholder: p.type === "set" ? "e.g. -2, 3" : p.type === "ineq" ? "e.g. x >= 2" : p.type === "expr" ? "an expression" : "" });
      inp.value = ps.inputs[i];
      inp.addEventListener("input", function () { ps.inputs[i] = inp.value; });
      inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); if (i < fields.length - 1) fields[i + 1].focus(); else check(); } });
      fields.push(inp);
      form.appendChild(h("label", { class: "ans-row" }, h("span", { class: "ans-label", html: p.label ? '<span class="math">' + App.MathCheck.pretty(p.label) + "</span>" : "" }), inp, h("span", { class: "ans-mark", id: "mark-" + i })));
    });
    var checkBtn = h("button", { class: "btn primary", id: "check-btn", onclick: check }, "Check answer");
    form.appendChild(h("div", { class: "row" }, checkBtn));
    form.appendChild(h("details", { class: "typing" }, h("summary", { text: "How to type maths" }),
      h("div", { class: "prose", html: U.md("- Fractions: `3/4`\n- Powers: `x^2`\n- Roots: `sqrt(2)`\n- Pi: `pi`, as in `2pi/3`\n- Multiplication: `2x` or `2*x`\n- Several answers: separate with commas") })));
    ctx.right.appendChild(form); ctx.right.appendChild(fb);

    function help() {
      if (!sess.assist) return;
      var left3 = item.hints.length - ps.hints;
      hintBtn.textContent = left3 > 0 ? "Hint " + (ps.hints + 1) + " of " + item.hints.length : "No more hints"; hintBtn.disabled = left3 <= 0;
      hintsBox.hidden = ps.hints === 0; hintsBox.innerHTML = "";
      item.hints.slice(0, ps.hints).forEach(function (t, i) { hintsBox.appendChild(h("div", { class: "hint" }, h("div", { class: "hint-n", text: "Hint " + (i + 1) }), h("div", { class: "prose", html: U.md(t) }))); });
      solBtn.hidden = !(ps.hints >= item.hints.length || ps.subs >= 3 || ps.solved);
      swapBtn.hidden = !(E.isEvidence(item) && ps.subs >= 3 && !ps.solved && c.comps[item.comp].pool.length > 1);
    }
    function drawSolution() {
      solBox.innerHTML = "";
      if (!ps.solved && !ps.solutionShown) {
        solBox.appendChild(h("p", { class: "prose", text: "Viewing the solution means this problem cannot count as independent work. You will be given a different problem on the same idea later." }));
        solBox.appendChild(h("div", { class: "row" }, h("button", { class: "btn small", id: "solution-yes", onclick: function () { ps.solutionShown = true; drawSolution(); } }, "Show it"),
          h("button", { class: "btn small ghost", onclick: function () { solBox.hidden = true; } }, "Keep trying")));
        return;
      }
      solBox.appendChild(h("div", { class: "panel-title", text: "Worked solution" })); solBox.appendChild(h("div", { class: "prose", html: U.md(item.explain) }));
    }
    function lock() {
      var done = ps.solved || ps.failed;
      ctx.nextBtn.disabled = !(done || sess.idx < sess.max);
      checkBtn.disabled = done && (assessed() || ps.solved);
      fields.forEach(function (f) { f.readOnly = done && (assessed() || ps.solved); });
      if (assessed() && !done) checkBtn.textContent = "Check answer (" + (sess.maxSubmissions - ps.subs) + " left)";
    }
    function marks(g) { g.parts.forEach(function (r, i) { var m = document.getElementById("mark-" + i); m.textContent = r.ok ? "✓" : r.error ? "?" : "✗"; m.className = "ans-mark " + (r.ok ? "ok" : "no"); }); }
    function outcome() {
      if (!ps.recorded) return;
      fb.appendChild(outcomeBox(ps, item, mode));
      if (assessed() || ps.solved) fb.appendChild(h("details", { class: "ref" }, h("summary", { text: "Worked solution" }), h("div", { class: "prose", html: U.md(item.explain) })));
    }
    function check() {
      if (checkBtn.disabled) return;
      var g = App.MathCheck.grade(item, ps.inputs);
      fb.innerHTML = ""; marks(g);
      if (g.unreadable) {
        g.parts.forEach(function (r, i) { if (r.error) fb.appendChild(h("div", { class: "note warn", text: (item.parts.length > 1 ? "Answer " + (i + 1) + ": " : "") + r.error })); });
        fb.appendChild(h("p", { class: "muted small", text: "Nothing was submitted. Fix the entry and check again." })); return;
      }
      ps.subs += 1;
      var okN = g.parts.filter(function (r) { return r.ok; }).length;
      ps.lastSummary = g.passed ? "correct" : "wrong: typed " + JSON.stringify(ps.inputs) + ", " + okN + " of " + g.parts.length + " parts correct";
      App.Store.recordSubmission({ item: item.id, course: c.id, mode: mode, content: JSON.stringify(ps.inputs), passed: g.passed, summary: ps.lastSummary });
      fb.appendChild(h("div", { class: "note " + (g.passed ? "good" : "bad"), id: "result-banner", text: g.passed ? "Correct." : item.parts.length > 1 ? okN + " of " + g.parts.length + " parts correct." : "Not correct yet." }));
      g.parts.forEach(function (r) { if (!r.ok && r.note) fb.appendChild(h("p", { class: "small", text: r.note })); });
      if (g.passed) { ps.solved = true; finishItem(page, ps, item, true); }
      else if (sess.maxSubmissions && ps.subs >= sess.maxSubmissions) { ps.failed = true; finishItem(page, ps, item, false); }
      outcome(); help(); lock();
      if (!g.passed && !assessed() && ps.subs === 3) fb.appendChild(h("div", { class: "note", html: U.md("Three tries so far. Redo it on paper one line at a time, take a hint, or ask the tutor. If this problem is not clicking, **Try a different problem** on the same idea.") }));
    }
    if (assessed() && !ps.solved && !ps.failed) ctx.foot.insertBefore(h("button", { class: "btn ghost", id: "skip-btn", onclick: function () { ps.failed = true; finishItem(page, ps, item, false); fb.innerHTML = ""; outcome(); lock(); } }, "I can't solve this one"), ctx.nextBtn);
    help(); lock();
    if (ps.recorded) outcome();
  }


  // -- SQL: a query editor with a result table, graded on shown and hidden rows ---------------
  function resultTable(res, max) {
    var rows = res.rows.slice(0, max || 50);
    var t = h("table", { class: "result" }, h("thead", {}, h("tr", {}, res.columns.map(function (c) { return h("th", { text: c }); }))),
      h("tbody", {}, rows.map(function (r) { return h("tr", {}, r.map(function (v) { return h("td", v === null ? { class: "null", text: "NULL" } : { text: String(v) }); })); })));
    return h("div", { class: "scroll-x" }, t, res.rows.length > rows.length ? h("p", { class: "muted small", text: "Showing " + rows.length + " of " + res.rows.length + " rows." }) : null);
  }
  function tablesPanel(left, data) {
    var box = h("div", { class: "tables" }, h("div", { class: "prose", html: U.md(data.about) }));
    data.preview.forEach(function (p) { box.appendChild(h("details", {}, h("summary", { text: p.table + " (" + p.rows.length + " rows)" }), resultTable(p, 20))); });
    left.appendChild(box);
  }
  function sqlBench(ctx, o) {
    var data = course().datasets[o.db], out = h("div", { class: "out-wrap" }), feedback = h("div", { class: "feedback" }), status = h("span", { class: "run-status muted small", "aria-live": "polite" }), edHost = h("div");
    var ed = App.Editor.create(edHost, { value: o.sql, minLines: 6, onChange: function (v) { if (o.onChange) o.onChange(v); } });
    var runBtn = h("button", { class: "btn", id: "run-btn", onclick: run }, "▶ Run");
    var resetBtn = h("button", { class: "btn ghost", id: "reset-code-btn", title: "Put the starting query back", onclick: function () { ed.setValue(o.original); out.innerHTML = ""; if (o.onChange) o.onChange(o.original); } }, "Reset");
    ctx.right.appendChild(h("div", { class: "toolbar" }, runBtn, resetBtn, status, h("span", { class: "grow" }), o.checkBtn || null));
    ctx.right.appendChild(edHost); ctx.right.appendChild(out); ctx.right.appendChild(feedback);
    function busy(on, msg) { [runBtn, o.checkBtn].forEach(function (b) { if (b) b.disabled = on || b._locked; }); status.textContent = on ? (msg || (App.Sql.status === "ready" ? "Running…" : "Starting the SQL engine (the first time takes a while)…")) : ""; }
    function errBox(text) { return h("div", { class: "err" }, h("div", { class: "err-title", text: text })); }
    function run() {
      busy(true);
      return App.Sql.run(data.setup, ed.getValue()).then(function (r) {
        busy(false); out.innerHTML = "";
        if (r.error) { out.appendChild(errBox(r.error)); return; }
        out.appendChild(h("div", { class: "out-label", text: "Result: " + r.rows.length + " row" + (r.rows.length === 1 ? "" : "s") }));
        var t = resultTable(r); t.id = "output"; out.appendChild(t);
      });
    }
    return { ed: ed, out: out, feedback: feedback, busy: busy, errBox: errBox, data: data };
  }
  function renderSql(ctx, item) {
    var page = ctx.page, ps = pstate(sess.idx), c = course(), k = item.comp ? c.comps[item.comp] : null, mode = page.mode || sess.mode, left = ctx.left;
    if (ps.code == null) ps.code = (sess.assist && App.Store.getDraft(item.id)) || item.starter || "";
    itemHead(ctx, item, k);
    tablesPanel(left, c.datasets[item.db]);
    if (assessed()) left.appendChild(h("p", { class: "note strictnote", text: "Hints and the tutor are off. You have " + sess.maxSubmissions + " submissions." + (page.cumulative ? " This item comes from an earlier section." : "") }));
    var panels = h("div", { class: "panels" }), hintBtn, solBtn, swapBtn, timer = null;
    var hintsBox = h("div", { class: "panel", hidden: true }), tutorBox = h("div", { class: "panel", hidden: true }), solBox = h("div", { class: "panel", hidden: true });
    var checkBtn = h("button", { class: "btn primary", id: "check-btn", onclick: check }, "Check answer");
    var wb = sqlBench(ctx, { sql: ps.code, original: item.starter || "", db: item.db, checkBtn: checkBtn, onChange: function (v) {
      ps.code = v; if (sess.assist) { clearTimeout(timer); timer = setTimeout(function () { if (!ps.solved) App.Store.setDraft(item.id, ps.code); }, 900); } } });
    if (sess.assist) {
      hintBtn = h("button", { class: "btn small", id: "hint-btn", onclick: function () { if (ps.hints < item.hints.length) { ps.hints += 1; help(); } } });
      solBtn = h("button", { class: "btn small ghost", id: "solution-btn", hidden: true, onclick: function () { tutorBox.hidden = true; solBox.hidden = !solBox.hidden; drawSolution(); } }, "Reference solution");
      swapBtn = h("button", { class: "btn small ghost", id: "swap-btn", hidden: true, onclick: function () { finishItem(page, ps, item, false); page.id = E.pickVariant(st(), c, item.comp, [item.id]); sess.states[sess.idx] = null; App.render(); } }, "Try a different problem");
      left.appendChild(h("div", { class: "help-row" }, hintBtn,
        h("button", { class: "btn small", id: "tutor-btn", onclick: function () { solBox.hidden = true; tutorBox.hidden = !tutorBox.hidden; if (!tutorBox.hidden) tutorPanel(tutorBox, ps, item, k, function () { return wb.ed.getValue(); }, function () { return ps.lastSummary; }); } }, "Tutor"), solBtn, swapBtn));
    }
    [hintsBox, tutorBox, solBox].forEach(function (b) { panels.appendChild(b); });
    left.appendChild(panels); compLine(left, k);
    function help() {
      if (!sess.assist) return;
      var left3 = item.hints.length - ps.hints;
      hintBtn.textContent = left3 > 0 ? "Hint " + (ps.hints + 1) + " of " + item.hints.length : "No more hints"; hintBtn.disabled = left3 <= 0;
      hintsBox.hidden = ps.hints === 0; hintsBox.innerHTML = "";
      item.hints.slice(0, ps.hints).forEach(function (t, i) { hintsBox.appendChild(h("div", { class: "hint" }, h("div", { class: "hint-n", text: "Hint " + (i + 1) }), h("div", { class: "prose", html: U.md(t) }))); });
      solBtn.hidden = !(ps.hints >= item.hints.length || ps.subs >= 3 || ps.solved);
      swapBtn.hidden = !(E.isEvidence(item) && ps.subs >= 3 && !ps.solved && c.comps[item.comp].pool.length > 1);
    }
    function reference(box) { box.appendChild(h("pre", { class: "sample code", text: item.solution })); box.appendChild(h("div", { class: "prose", html: U.md(item.explain) })); }
    function drawSolution() {
      solBox.innerHTML = "";
      if (!ps.solved && !ps.solutionShown) {
        solBox.appendChild(h("p", { class: "prose", text: "Viewing the answer means this exercise cannot count as independent work. You will be given a different problem on the same idea later." }));
        solBox.appendChild(h("div", { class: "row" }, h("button", { class: "btn small", id: "solution-yes", onclick: function () { ps.solutionShown = true; drawSolution(); } }, "Show it"),
          h("button", { class: "btn small ghost", onclick: function () { solBox.hidden = true; } }, "Keep trying")));
        return;
      }
      solBox.appendChild(h("div", { class: "panel-title", text: "Reference solution" })); reference(solBox);
    }
    function lock() {
      var done = ps.solved || ps.failed;
      ctx.nextBtn.disabled = !(done || sess.idx < sess.max);
      checkBtn._locked = done && assessed(); checkBtn.disabled = checkBtn._locked;
      if (assessed() && done) wb.ed.setReadOnly(true);
      if (assessed() && !done) checkBtn.textContent = "Check answer (" + (sess.maxSubmissions - ps.subs) + " left)";
    }
    function outcome() {
      if (!ps.recorded) return;
      wb.feedback.appendChild(outcomeBox(ps, item, mode));
      if (assessed() || ps.solved) { var d = h("details", { class: "ref" }, h("summary", { text: "Compare with a reference solution" })); reference(d); wb.feedback.appendChild(d); }
    }
    function check() {
      var sql = wb.ed.getValue(), fb = wb.feedback;
      wb.busy(true, App.Sql.status === "ready" ? "Running the tests…" : null);
      App.Sql.grade(item, wb.data, sql).then(function (g) {
        wb.busy(false); fb.innerHTML = ""; wb.out.innerHTML = "";
        if (g.rejected) { fb.appendChild(h("div", { class: "note warn", id: "result-banner", text: g.rejected })); return; }
        if (g.unavailable) { fb.appendChild(wb.errBox(g.error)); return; }
        ps.subs += 1;
        var okN = g.tests.filter(function (t) { return t.ok; }).length, bad = g.tests.filter(function (t) { return !t.ok; })[0];
        ps.lastSummary = g.passed ? "All tests pass" : bad.error ? "Query error: " + bad.error : "Wrong result on '" + bad.name + "': " + bad.note;
        App.Store.addHistory(item.id, sql, g.passed);
        App.Store.recordSubmission({ item: item.id, course: c.id, mode: mode, content: sql, passed: g.passed, summary: ps.lastSummary });
        fb.appendChild(h("div", { class: "note " + (g.passed ? "good" : "bad"), id: "result-banner", text: g.passed ? "All " + g.tests.length + " tests pass." : okN + " of " + g.tests.length + " tests pass." }));
        fb.appendChild(h("ul", { class: "tests" }, g.tests.map(function (t) { return h("li", { class: t.ok ? "ok" : "no" }, h("span", { class: "mark", text: t.ok ? "✓" : "✗" }), h("span", { text: t.name })); })));
        if (bad) {
          var box = h("div", { class: "fail" }, h("div", { class: "panel-title", text: "First failing test: " + bad.name }));
          if (bad.error) box.appendChild(wb.errBox(bad.error));
          else {
            if (bad.hidden) box.appendChild(h("p", { class: "small", text: "Your query is right for the rows you can see and wrong for other rows. Look for a value or a count that is tied to these particular rows." }));
            box.appendChild(h("p", { class: "small", text: bad.note }));
            box.appendChild(h("div", { class: "cols" }, h("div", {}, h("div", { class: "out-label", text: "Expected result" }), resultTable(bad.expected, 12)), h("div", {}, h("div", { class: "out-label", text: "Your result" }), resultTable(bad.got, 12))));
          }
          fb.appendChild(box);
        }
        if (g.passed) { ps.solved = true; finishItem(page, ps, item, true); }
        else if (sess.maxSubmissions && ps.subs >= sess.maxSubmissions) { ps.failed = true; finishItem(page, ps, item, false); }
        outcome(); help(); lock();
        if (!g.passed && !assessed() && ps.subs === 3) fb.appendChild(h("div", { class: "note", html: U.md("Three tries so far. **Run** the query and compare its rows with the tables, take a hint, or ask the tutor. If this problem is not clicking, **Try a different problem** on the same idea.") }));
      });
    }
    if (assessed() && !ps.solved && !ps.failed) ctx.foot.insertBefore(h("button", { class: "btn ghost", id: "skip-btn", onclick: function () { ps.failed = true; finishItem(page, ps, item, false); wb.feedback.innerHTML = ""; outcome(); lock(); } }, "I can't solve this one"), ctx.nextBtn);
    help(); lock();
    if (ps.recorded) outcome();
  }

  // -- single-choice quiz questions: one attempt ---------------------------------------------
  function renderChoice(ctx, item) {
    var page = ctx.page, ps = pstate(sess.idx), c = course(), k = item.comp ? c.comps[item.comp] : null, mode = page.mode || sess.mode;
    itemHead(ctx, item, k);
    ctx.left.appendChild(h("p", { class: "muted small", text: "One attempt. Decide before you click." }));
    compLine(ctx.left, k);
    if (!ps.order) {                      // stable shuffle for this visit
      var seed = 0, i; for (i = 0; i < item.id.length; i++) seed = (seed * 31 + item.id.charCodeAt(i) + (st().items[item.id] || { n: 0 }).n * 7) % 2147483647;
      ps.order = item.options.map(function (_, n) { return n; });
      for (i = ps.order.length - 1; i > 0; i--) { seed = (seed * 48271 + 11) % 2147483647; var j = seed % (i + 1), t = ps.order[i]; ps.order[i] = ps.order[j]; ps.order[j] = t; }
    }
    var fb = h("div", { class: "feedback" }), done = ps.solved || ps.failed;
    var list = h("div", { class: "choices", role: "radiogroup" });
    ps.order.forEach(function (n) {
      var radio = h("input", { type: "radio", name: "choice", value: String(n), disabled: done });
      if (ps.pick === n) radio.checked = true;
      radio.addEventListener("change", function () { ps.pick = n; checkBtn.disabled = false; });
      list.appendChild(h("label", { class: "choice" + (done && n === item.correct ? " right" : "") + (done && ps.pick === n && n !== item.correct ? " wrong" : ""), "data-n": String(n) }, radio, h("span", { html: U.md(item.options[n]) })));
    });
    var checkBtn = h("button", { class: "btn primary", id: "check-btn", disabled: done || ps.pick == null, onclick: function () {
      if (ps.pick == null) return;
      ps.subs += 1; ps.lastSummary = ps.pick === item.correct ? "correct" : "chose a wrong option";
      if (ps.pick === item.correct) ps.solved = true; else ps.failed = true;
      App.Store.recordSubmission({ item: item.id, course: c.id, mode: mode, content: item.options[ps.pick], passed: ps.solved, summary: ps.lastSummary });
      finishItem(page, ps, item, ps.solved); App.render();
    } }, "Check answer");
    ctx.right.appendChild(h("div", { class: "answer-form" }, h("h2", { text: "Choose one" }), list, h("div", { class: "row" }, checkBtn)));
    ctx.right.appendChild(fb);
    if (done) {
      fb.appendChild(h("div", { class: "note " + (ps.solved ? "good" : "bad"), id: "result-banner", text: ps.solved ? "Correct." : "Not correct." }));
      fb.appendChild(h("div", { class: "prose", html: U.md(item.explain) }));
      if (ps.recorded) fb.appendChild(outcomeBox(ps, item, mode));
    }
    ctx.nextBtn.disabled = !(done || sess.idx < sess.max);
  }

  // -- end of session --------------------------------------------------------------------
  function renderEnd(root) {
    var s = st(), c = course(), now = Date.now(), lines = [], title = "Session complete";
    var solved = sess.results.filter(function (r) { return r.solved; }).length, total = sess.results.length;
    if (sess.kind === "level") {
      var k = c.comps[sess.id], status = E.status(s, sess.id);
      title = "Level " + k.n + " complete";
      lines.push("Competency **" + k.title + "** is now **" + E.LABEL[status] + "**.");
      lines.push(status === "demonstrated" ? "You solved the independent exercise without help. The section check will confirm it." : "You finished the level with assistance, so one more problem on this idea is queued for you to solve alone.");
    } else if (sess.kind === "practice") {
      var st2 = E.status(s, sess.id);
      title = "Practice complete";
      lines.push("Competency **" + c.comps[sess.id].title + "** is now **" + E.LABEL[st2] + "**.");
      if (s.comp[sess.id].work) lines.push("It still needs one solve without help. Another fresh problem is queued.");
    } else if (sess.kind === "check") {
      title = sess.passed ? "Section check passed" : "Section check: not passed yet";
      lines.push("You solved **" + solved + " of " + total + "** items without assistance.");
      lines.push(sess.passed ? "Every competency in this section is Mastered. Retention reviews start tomorrow, and the next section is unlocked." : "The competencies you missed have a short practice session each. Retake the check when they are done; it will use different problems.");
    } else if (sess.kind === "review") {
      title = "Retention review complete";
      lines.push("You passed **" + solved + " of " + total + "**.");
      lines.push(solved === total ? "Each passed review moves to a longer interval." : "Missed competencies are marked Review required and have practice queued.");
    } else if (sess.kind === "diag") {
      title = "Placement check complete";
      var placed = E.diagOf(s, App.courses[sess.course]).passed.length;
      lines.push(placed ? "You showed prior knowledge in **" + placed + " section" + (placed === 1 ? "" : "s") + "**. For those, go straight to the section check; passing it is what counts as mastery." : "Nothing was placed, so you start from Level 1.1. That is a normal result and costs you nothing.");
    } else if (sess.kind === "sim") {
      title = "Practice assessment complete";
      var share = total ? Math.round(solved / total * 100) : 0;
      lines.push("You solved **" + solved + " of " + total + "** (" + share + "%) with no help. " + (share >= 80 ? "That is at or above the 80% mark this app uses for assessment-ready." : "Below the 80% mark this app uses for assessment-ready. The items you missed show where to practise."));
      lines.push("This is an original practice assessment written for this app from the published course competencies. It is not WGU's assessment and does not predict its questions.");
    } else if (sess.kind === "project") {
      title = "Project complete";
      lines.push("All stages pass their tests. This was your own program from the first line to the last.");
    }
    var list = sess.results.length ? h("ul", { class: "tests" }, sess.results.map(function (r) {
      return h("li", { class: r.solved ? "ok" : "no" }, h("span", { class: "mark", text: r.solved ? "✓" : "✗" }),
        h("span", { text: r.item.title + (r.cumulative ? " (cumulative)" : "") }), h("span", { class: "muted small", text: r.solved ? E.ASSIST_LABEL[r.level] : "Not solved" }));
    })) : null;
    var q = U.tasks(now)[0];
    sess = null;
    root.appendChild(h("div", { class: "end card" }, h("h1", { id: "end-title", text: title }), h("div", { class: "prose", html: U.md(lines.join("\n\n")) }), list,
      h("div", { class: "row" },
        q.type !== "done" ? h("button", { class: "btn primary big", id: "end-continue", onclick: function () { U.startTask(q); } }, "Next: " + q.title) : null,
        h("button", { class: "btn", id: "end-home", onclick: function () { App.go("home"); } }, "Back to Today"))));
  }

  // -- active practice time ----------------------------------------------------------------
  ["keydown", "pointerdown"].forEach(function (ev) { document.addEventListener(ev, function () { lastActive = Date.now(); }, true); });
  var ticks = 0;
  setInterval(function () {
    if (!sess || sess.ended || document.hidden || Date.now() - lastActive > 60000) return;
    E.day(st(), Date.now()).sec += 5;
    var ps = sess.states[sess.idx]; if (ps) ps.sec += 5;
    if (++ticks % 12 === 0) { st().updatedAt = Date.now(); App.Store.save("main"); }
  }, 5000);

  App.Player = P;
})();
