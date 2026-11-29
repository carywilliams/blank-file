/* Shared UI helpers and the three overview screens: Today, Course, Progress. */
(function () {
  "use strict";
  var E = App.Engine, U = {};

  U.h = function (tag, attrs) {
    var el = document.createElement(tag), i, k;
    attrs = attrs || {};
    for (k in attrs) {
      if (attrs[k] == null || attrs[k] === false) continue;
      if (k === "class") el.className = attrs[k];
      else if (k === "text") el.textContent = attrs[k];
      else if (k === "html") el.innerHTML = attrs[k];
      else if (k.slice(0, 2) === "on") el.addEventListener(k.slice(2), attrs[k]);
      else el.setAttribute(k, attrs[k] === true ? "" : attrs[k]);
    }
    for (i = 2; i < arguments.length; i++) {
      var c = arguments[i];
      if (c == null || c === false) continue;
      if (Array.isArray(c)) c.forEach(function (x) { if (x) el.appendChild(typeof x === "string" ? document.createTextNode(x) : x); });
      else el.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
    }
    return el;
  };
  var h = U.h;
  U.esc = function (s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); };

  /* [[ ... ]] is maths; everything else is escaped text with `code` and **bold**. */
  function inline(s) {
    return String(s).split(/(\[\[[\s\S]*?\]\])/).map(function (seg) {
      if (/^\[\[/.test(seg)) return '<span class="math">' + App.MathCheck.pretty(seg.slice(2, -2).trim()) + "</span>";
      return U.esc(seg).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>").replace(/\*([^*]+)\*/g, "<em>$1</em>");
    }).join("");
  }
  /* Minimal markdown: paragraphs, - lists, 1. lists, ``` blocks, `code`, **bold**. */
  U.md = function (text) {
    var out = "", blocks = String(text || "").split(/\n{2,}/), i = 0;
    var joined = [];
    for (; i < blocks.length; i++) {            // re-join fenced blocks split by blank lines
      var b = blocks[i];
      if (/^```/.test(b) && !/```\s*$/.test(b.slice(3))) { while (i + 1 < blocks.length && !/```\s*$/.test(b)) b += "\n\n" + blocks[++i]; }
      joined.push(b);
    }
    joined.forEach(function (b) {
      var m = b.match(/^([\s\S]*?)```\n?([\s\S]*?)```\s*$/);
      if (m) { if (m[1].trim()) out += "<p>" + inline(m[1].trim()) + "</p>"; out += '<pre class="sample">' + U.esc(m[2].replace(/\n$/, "")) + "</pre>"; return; }
      var lines = b.split("\n");
      if (/^\[\[[^\]]*\]\]$/.test(b.trim())) { out += '<p class="math-block">' + inline(b.trim()) + "</p>"; return; }
      if (lines.every(function (l) { return /^- /.test(l); })) { out += "<ul>" + lines.map(function (l) { return "<li>" + inline(l.slice(2)) + "</li>"; }).join("") + "</ul>"; return; }
      if (lines.every(function (l) { return /^\d+\. /.test(l); })) { out += "<ol>" + lines.map(function (l) { return "<li>" + inline(l.replace(/^\d+\. /, "")) + "</li>"; }).join("") + "</ol>"; return; }
      out += "<p>" + inline(lines.join(" ")) + "</p>";
    });
    return out;
  };

  U.pyRepr = function (v) {
    if (v === null || v === undefined) return "None";
    if (v === true) return "True";
    if (v === false) return "False";
    if (typeof v === "string") return v.indexOf("'") >= 0 && v.indexOf('"') < 0 ? '"' + v + '"' : "'" + v.replace(/\\/g, "\\\\").replace(/'/g, "\\'") + "'";
    if (Array.isArray(v)) return "[" + v.map(U.pyRepr).join(", ") + "]";
    if (typeof v === "object") return "{" + Object.keys(v).map(function (k) { return U.pyRepr(k) + ": " + U.pyRepr(v[k]); }).join(", ") + "}";
    return String(v);
  };

  U.explain = function (err) {
    var t = err.type, m = err.msg || "", name;
    if (/____/.test(err.text || "") || /'____'/.test(m)) return "Replace the ____ blank with your own code.";
    if (t === "SyntaxError") {
      if (/expected ':'/.test(m)) return "A line that starts a block (if, elif, else, for, while, def) must end with a colon.";
      if (/was never closed/.test(m)) return "A bracket was opened and never closed. Count the ( and ) on this line and the line above it.";
      if (/unterminated string/.test(m)) return "A piece of text is missing its closing quote.";
      if (/Maybe you meant '=='|cannot assign/.test(m)) return "Use == to compare two values. A single = stores a value.";
      if (/expected an indented block/.test(m)) return "The line after a colon must be indented by four spaces.";
      return "Python could not read this line. Check the quotes, brackets and colons on it and on the line above.";
    }
    if (t === "IndentationError" || t === "TabError") {
      if (/expected an indented block/.test(m)) return "The line after a colon must be indented by four spaces.";
      if (/unexpected indent/.test(m)) return "This line is indented, but nothing above it starts a block. Remove the extra spaces at its start.";
      return "The indentation of this line does not match the block above it. Use four spaces per level.";
    }
    if (t === "NameError") {
      name = (m.match(/name '([^']+)'/) || [])[1];
      return "Python does not know the name " + (name ? "`" + name + "`" : "used here") + " yet. Check its spelling and capital letters, make sure it is assigned on an earlier line, and put quotes around it if it is meant to be text.";
    }
    if (t === "TypeError") {
      if (/can only concatenate str/.test(m) || /unsupported operand.*'str'/.test(m)) return "Text and a number cannot be combined with this operator. Convert the text with int() or float() before calculating, or use an f-string to build output.";
      if (/unsupported operand/.test(m)) return "These two values cannot be combined with this operator. Check their types in the variables table.";
      if (/missing \d+ required positional argument/.test(m)) return "The function was called with fewer values than it has parameters.";
      if (/takes \d+ positional arguments? but/.test(m)) return "The function was called with more values than it has parameters.";
      if (/not subscriptable/.test(m)) return "Square brackets only work on lists, dictionaries and text. This value is something else.";
      if (/not iterable/.test(m)) return "A for loop needs a list, a range or text to go through. This value is a single item.";
      if (/not callable/.test(m)) return "Brackets after a name call it as a function, but this name holds an ordinary value.";
      return "A value has a different type from what this line expects.";
    }
    if (t === "ValueError") {
      if (/invalid literal for int/.test(m)) return "int() can only convert text that looks like a whole number.";
      if (/could not convert string to float/.test(m)) return "float() can only convert text that looks like a number.";
      if (/not in list/.test(m)) return "remove() fails when the item is not in the list. Check with `in` first.";
      return "The value has the right type but cannot be used here.";
    }
    if (t === "ZeroDivisionError") return "The code divides by zero. Check the divisor before dividing.";
    if (t === "IndexError") return "The list has no item at that position. Positions run from 0 to the length minus 1.";
    if (t === "KeyError") return "The dictionary has no key " + m + ". Check the spelling, or use .get() with a default.";
    if (t === "AttributeError") return "This kind of value does not have that method or property. Check the spelling after the dot and the type of the value before it.";
    if (t === "UnboundLocalError") return "The variable is used inside the function before it has been given a value there.";
    if (t === "RecursionError") return "A function keeps calling itself and never stops.";
    if (t === "StepLimit" || t === "Timeout") return "This usually means a loop never ends. Make sure something inside the loop changes the value its condition depends on.";
    return "";
  };

  U.fmtDate = function (ms) { return new Date(ms).toLocaleDateString(undefined, { month: "short", day: "numeric" }); };
  U.fmtMin = function (sec) { var m = Math.round(sec / 60); return m < 60 ? m + " min" : Math.floor(m / 60) + " h " + (m % 60) + " min"; };
  U.pct = function (x) { return x == null ? "—" : Math.round(x * 100) + "%"; };
  U.chip = function (status) { return h("span", { class: "chip st-" + status, text: E.LABEL[status] }); };

  // -- start a queue item -------------------------------------------------------
  /* Subjects in study order: the degree track first, then anything else registered. */
  U.courseList = function () {
    var ids = (App.order || (App.WGU && App.WGU.track) || []).filter(function (id) { return App.courses[id]; });
    Object.keys(App.courses).forEach(function (id) { if (ids.indexOf(id) < 0) ids.push(id); });
    return ids.map(function (id) { return App.courses[id]; });
  };
  U.setFocus = function (id) {
    if (!App.courses[id]) return;
    App.course = App.courses[id];
    var st = App.Store.state; if (st.focus !== id) { st.focus = id; st.updatedAt = Date.now(); App.Store.save("main"); }
  };
  /* Everything due, in order: reviews from every subject, then the current subject's queue.
     When the current subject has nothing left, the next subject in the track is offered. */
  U.tasks = function (now) {
    var st = App.Store.state, c = App.course, reviews = [], rest = [];
    U.courseList().forEach(function (o) {
      if (o.id === c.id) return;
      var due = E.dueReviews(st, o, now);
      if (due.length) reviews.push({ type: "review", course: o.id, n: due.length, title: due.length + " retention review" + (due.length > 1 ? "s" : "") + " due: " + o.title,
        detail: due.slice(0, 3).map(function (id) { return o.comps[id].title; }).join("; ") });
    });
    E.queue(st, c, now).forEach(function (t) { t.course = c.id; if (t.type === "review") { t.title += ": " + c.title; reviews.push(t); } else rest.push(t); });
    var out = reviews.concat(rest.filter(function (t) { return t.type !== "done"; }));
    if (!rest.some(function (t) { return t.type !== "done"; })) {
      var nxt = U.courseList().filter(function (o) { var p = E.progress(st, o); return o.id !== c.id && p.mastered < p.total; })[0];
      if (nxt) out.push({ type: "switch", course: nxt.id, title: "Next subject: " + nxt.title, detail: c.title + " has nothing left to do right now." });
    }
    if (!out.length) out.push({ type: "done", title: "Nothing due right now", detail: "Every competency is mastered and no reviews are due today." });
    return out;
  };
  U.switcher = function () {
    var st = App.Store.state;
    return h("div", { class: "switcher", role: "group", "aria-label": "Subject" }, U.courseList().map(function (o) {
      var p = E.progress(st, o);
      return h("button", { class: "btn small" + (o.id === App.course.id ? " on" : ""), "data-course": o.id, onclick: function () { U.setFocus(o.id); App.render(); } }, o.title + "  " + p.mastered + "/" + p.total);
    }));
  };
  U.startTask = function (task) {
    var st = App.Store.state, c = App.courses[task.course] || App.course, now = Date.now();
    if (task.type === "switch") { U.setFocus(task.course); App.go("home"); App.render(); return; }
    if (task.type === "review") App.Player.open(E.buildReview(st, c, now));
    else if (task.type === "practice") App.Player.open(E.buildPractice(st, c, task.cid));
    else if (task.type === "check") App.Player.open(E.buildCheck(st, c, task.sid));
    else if (task.type === "project") App.Player.open(E.buildProject(st, c, task.pid));
    else if (task.type === "level") {
      var sess = E.buildLevel(st, c, task.cid), saved = (st.levels[task.cid] || {}).page || 0;
      App.Player.open(sess, Math.min(saved, sess.pages.length - 1));
    }
  };
  var VERB = { review: "Start review", practice: "Start practice", check: "Take the check", project: "Open project", level: "Continue", "switch": "Switch subject" };

  // -- Today ------------------------------------------------------------------
  U.renderHome = function (root) {
    var st = App.Store.state, c = App.course, now = Date.now();
    var q = U.tasks(now), sum = E.summary(st, c, now), first = q[0];
    var fresh = !E.progress(st, c).started && !E.diagOf(st, c).done;
    var noun = c.subject === "math" ? "maths" : c.subject === "concept" ? "of this" : "of this";
    var next = h("section", { class: "next" },
      h("div", { class: "next-label", text: (first.type === "review" ? "Due now" : "Up next") + " · " + (App.courses[first.course] || c).title }),
      h("h1", { text: first.title }),
      h("p", { class: "muted", text: first.detail }),
      first.type !== "done" ? h("button", { class: "btn primary big", id: "continue-btn", onclick: function () { U.startTask(first); } },
        fresh && first.type === "level" ? "Start learning" : VERB[first.type]) : null);
    root.appendChild(next);
    root.appendChild(h("section", { class: "card slim subjects" }, h("div", {}, h("strong", { text: "Subject " }), h("span", { class: "muted small", text: "mastered / total competencies" })), U.switcher()));

    if (fresh) {
      root.appendChild(h("section", { class: "card slim" },
        h("div", {}, h("strong", { text: "Know some " + noun + " already? " }), "Take the placement check for " + c.title + ". Each section you pass can be tested out of with its section check instead of working through every level. One problem per section, no hints."),
        h("button", { class: "btn", id: "diag-btn", onclick: function () { App.Player.open(E.buildDiag(c)); } }, "Take the placement check")));
    }
    if (q.length > 1) {
      root.appendChild(h("section", { class: "card" }, h("h2", { text: "Today's queue" }),
        h("ol", { class: "queue" }, q.slice(1).map(function (t) {
          return h("li", {}, h("div", {}, h("div", { class: "q-title", text: t.title }), h("div", { class: "muted small", text: t.detail })),
            h("button", { class: "btn", onclick: function () { U.startTask(t); } }, VERB[t.type] || "Open"));
        }))));
    }

    var tiles = [
      ["Competencies mastered", sum.counts.mastered + " / " + sum.total, sum.counts.demonstrated + " demonstrated, awaiting a check"],
      ["Review required", String(sum.counts.review_required), sum.overdue + " retention review" + (sum.overdue === 1 ? "" : "s") + " due now"],
      ["Independent solve rate", U.pct(sum.independentRate), sum.solved + (sum.solved === 1 ? " exercise" : " exercises") + " solved in total"],
      ["Hints per solved exercise", sum.hintsPerSolved == null ? "—" : sum.hintsPerSolved.toFixed(1), sum.tutor + " tutor messages, " + sum.answers + " answers viewed"],
      ["Independent assessments", U.pct(sum.checkRate), sum.checksPassed + " of " + c.sections.length + " section checks passed"],
      ["Active practice", U.fmtMin(sum.todaySec) + " today", U.fmtMin(sum.weekSec) + " in the last 7 days"]
    ];
    root.appendChild(h("section", { class: "tiles" }, tiles.map(function (t) {
      return h("div", { class: "tile" }, h("div", { class: "tile-label", text: t[0] }), h("div", { class: "tile-value", text: t[1] }), h("div", { class: "muted small", text: t[2] }));
    })));

    var map = h("section", { class: "card" }, h("h2", { text: "Competency map" }),
      h("div", { class: "legend" }, ["not_introduced", "learning", "practicing", "demonstrated", "mastered", "review_required"].map(U.chip)));
    c.sections.forEach(function (sec) {
      map.appendChild(h("div", { class: "map-row" }, h("div", { class: "map-sec", text: sec.n + ". " + sec.title }),
        h("div", { class: "map-chips" }, sec.comps.map(function (cid) {
          var s = E.status(st, cid);
          return h("span", { class: "dot st-" + s, title: c.comps[cid].n + " " + c.comps[cid].title + ": " + E.LABEL[s], text: c.comps[cid].n });
        }))));
    });
    root.appendChild(map);

    var max = Math.max.apply(null, sum.upcoming.map(function (d) { return d.n; }).concat([1]));
    root.appendChild(h("section", { class: "card" }, h("h2", { text: "Retention reviews, next 14 days" }),
      sum.mastered ? h("div", { class: "bars" }, sum.upcoming.map(function (d) {
        return h("div", { class: "bar-col", title: d.n + " due" }, h("div", { class: "bar-num", text: d.n ? String(d.n) : "" }),
          h("div", { class: "bar", style: "height:" + Math.round(d.n / max * 48 + (d.n ? 4 : 1)) + "px" }),
          h("div", { class: "bar-day", text: d.day === 0 ? "today" : "+" + d.day }));
      })) : h("p", { class: "muted", text: "Reviews are scheduled 1, 3, 7, 14 and 30 days after you master a competency in a section check. Nothing is scheduled yet." })));
  };

  // -- Course -----------------------------------------------------------------
  U.renderCourse = function (root) {
    var st = App.Store.state, c = App.course;
    root.appendChild(h("header", { class: "page-head" }, h("h1", { text: c.title }), h("p", { class: "muted", text: c.blurb }), U.switcher()));
    c.units.forEach(function (unit) {
      root.appendChild(h("h2", { class: "unit", text: unit.title }));
      unit.sections.forEach(function (sid) {
        var sec = E.section(c, sid), unlocked = E.sectionUnlocked(st, c, sid), passed = E.sectionPassed(st, c, sid), ready = E.checkReady(st, c, sid);
        var state = passed ? "Passed" : !unlocked ? "Locked" : ready ? "Check ready" : "In progress";
        var box = h("section", { class: "card sec" + (unlocked ? "" : " locked") },
          h("div", { class: "sec-head" }, h("div", {}, h("h3", { text: "Section " + sec.n + ": " + sec.title }), h("p", { class: "muted small", text: sec.goal })),
            h("span", { class: "pill " + state.toLowerCase().replace(" ", "-"), text: state })));
        var list = h("ul", { class: "levels" });
        sec.comps.forEach(function (cid) {
          var k = c.comps[cid], open = E.levelUnlocked(st, c, cid);
          list.appendChild(h("li", {}, h("span", { class: "lv-n", text: k.n }), h("span", { class: "lv-t", text: k.title }), U.chip(E.status(st, cid)),
            open ? h("button", { class: "btn small", onclick: function () { U.startTask({ type: "level", cid: cid }); } }, E.levelDone(st, cid) ? "Revisit" : "Open") : h("span", { class: "muted small", text: "Locked" })));
        });
        list.appendChild(h("li", {}, h("span", { class: "lv-n", text: sec.n + ".C" }), h("span", { class: "lv-t", text: "Section check (independent, no hints or tutor)" }),
          h("span", { class: "muted small", text: passed ? "Passed" : (st.checks[sid] ? st.checks[sid].attempts + " attempt(s)" : "") }),
          ready ? h("button", { class: "btn small primary", onclick: function () { U.startTask({ type: "check", sid: sid }); } }, "Take the check") : h("span", { class: "muted small", text: passed ? "" : "Unlocks when every competency is demonstrated" })));
        if (sec.project) {
          var p = c.projects[sec.project], done = st.projects[sec.project] && st.projects[sec.project].done;
          list.appendChild(h("li", {}, h("span", { class: "lv-n", text: "P" }), h("span", { class: "lv-t", text: "Project: " + p.title }),
            h("span", { class: "muted small", text: done ? "Done" : "" }),
            passed ? h("button", { class: "btn small", onclick: function () { U.startTask({ type: "project", pid: p.id }); } }, done ? "Revisit" : "Open") : h("span", { class: "muted small", text: "Unlocks after the section check" })));
        }
        box.appendChild(list);
        root.appendChild(box);
      });
    });
  };

  // -- Account, backup and self-test ---------------------------------------------
  U.accountCard = function () {
    var C = App.Cloud, S = App.Store, card = h("section", { class: "card", id: "account" }, h("h2", { text: "Account and backup" })), msg = h("p", { class: "small", id: "account-msg", "aria-live": "polite" });
    if (!C.configured) card.appendChild(h("p", { text: "No database is configured for this site, so progress is saved in this browser only. Use a backup file to move it." }));
    else if (!C.session) {
      var email = h("input", { type: "email", id: "auth-email", autocomplete: "username", placeholder: "Email", "aria-label": "Email" });
      var pass = h("input", { type: "password", id: "auth-password", autocomplete: "current-password", placeholder: "Password", "aria-label": "Password" });
      var go = function (fn) { return function (e) { if (e) e.preventDefault(); if (!email.value || !pass.value) { msg.textContent = "Enter an email and a password."; return; }
        msg.textContent = "Working…"; fn(email.value.trim(), pass.value).then(function (r) { msg.textContent = r && r.message ? r.message : ""; }, function (err) { msg.textContent = err.message; }); }; };
      card.appendChild(h("p", { text: "Sign in to save progress to your account and use it on every device. Until then it is saved in this browser only." }));
      var form = h("form", { class: "auth" }, email, pass, h("button", { class: "btn primary", id: "auth-signin", type: "submit" }, "Sign in"),
        h("button", { class: "btn", id: "auth-signup", type: "button", onclick: go(C.signUp) }, "Create account"));
      form.addEventListener("submit", go(C.signIn)); card.appendChild(form);
    } else {
      card.appendChild(h("p", { id: "account-who", text: "Signed in as " + C.user.email + ". " + S.note + (S.outbox.length ? " " + S.outbox.length + " record(s) waiting to be sent." : "") }));
      card.appendChild(h("div", { class: "row" }, h("button", { class: "btn", id: "sync-now", onclick: function () { S.syncNow(); msg.textContent = "Sync started."; } }, "Sync now"),
        h("button", { class: "btn ghost", id: "auth-signout", onclick: function () { C.signOut(); } }, "Sign out")));
    }
    var file = h("input", { type: "file", id: "backup-file", accept: "application/json,.json", hidden: true });
    file.addEventListener("change", function () {
      var f = file.files && file.files[0]; if (!f) return;
      f.text().then(function (t) { S.importBackup(JSON.parse(t)); msg.textContent = "Backup restored."; }).catch(function (err) { msg.textContent = "Could not restore: " + err.message; });
    });
    card.appendChild(h("div", { class: "row" },
      h("button", { class: "btn", id: "backup-download", onclick: function () {
        var blob = new Blob([JSON.stringify(S.exportBackup(), null, 1)], { type: "application/json" }), a = h("a", { href: URL.createObjectURL(blob), download: "blank-file-backup-" + E.dayKey(Date.now()) + ".json" });
        document.body.appendChild(a); a.click(); a.remove(); msg.textContent = "Backup file downloaded.";
      } }, "Download a backup file"),
      h("button", { class: "btn", id: "backup-restore", onclick: function () { file.click(); } }, "Restore from a backup file"), file,
      h("button", { class: "btn", id: "selftest-btn", onclick: function () { msg.textContent = "Testing…"; U.selfTest(false).then(function (r) { msg.textContent = r.lines.join("  ·  "); }); } }, "Run a self-test")));
    card.appendChild(msg);
    return card;
  };
  /* Checks the engines and the database from inside the running site. deep=true also grades every
     reference solution for code and SQL exercises, which takes a minute or two. */
  U.selfTest = function (deep) {
    var out = { ok: true, lines: [], failures: [] }, C = App.Cloud;
    function line(name, good, extra) { out.lines.push(name + ": " + (good ? "ok" : "FAILED") + (extra ? " (" + extra + ")" : "")); if (!good) out.ok = false; }
    var sqlCourse = Object.keys(App.courses).map(function (id) { return App.courses[id]; }).filter(function (c) { return c.datasets && Object.keys(c.datasets).length; })[0];
    return App.Runner.run("import sys\nprint(6 * 7, sys.version_info[0])", false).then(function (r) { line("Python", r.stdout === "42 3\n", App.Runner.detail); })
      .then(function () { if (!sqlCourse) return; var d = sqlCourse.datasets[Object.keys(sqlCourse.datasets)[0]];
        return App.Sql.run(d.setup, "SELECT COUNT(*) FROM " + d.preview[0].table).then(function (r) { line("SQL", !r.error && r.rows && r.rows[0][0] === d.preview[0].rows.length, r.error || App.Sql.detail); }); })
      .then(function () { if (!C.configured) { out.lines.push("Database: not configured"); return; } if (!C.session) { out.lines.push("Database: not signed in"); return; }
        return C.select("learner_state", "select=updated_at").then(function (rows) { line("Database", Array.isArray(rows), rows.length ? "saved " + rows[0].updated_at : "no saved state yet"); }, function (err) { line("Database", false, err.message); }); })
      .then(function () {
        if (!deep) return out;
        var items = []; Object.keys(App.courses).forEach(function (id) { var c = App.courses[id]; Object.keys(c.items).forEach(function (k) { items.push([c, c.items[k]]); }); });
        var n = { write: 0, sql: 0 }, i = 0;
        function next() {
          if (i >= items.length) { line("Code solutions", !out.failures.length, n.write + " Python, " + n.sql + " SQL graded"); return out; }
          var c = items[i][0], it = items[i][1]; i += 1;
          if (it.kind === "write") return App.Runner.grade(it.solution, it.spec).then(function (g) { n.write += 1; if (!g.passed) out.failures.push(it.id); return next(); });
          if (it.kind === "sql") return App.Sql.grade(it, c.datasets[it.db], it.solution).then(function (g) { n.sql += 1; if (!g.passed) out.failures.push(it.id + ": " + JSON.stringify(g.tests.filter(function (t) { return !t.ok; })[0] || g).slice(0, 200)); return next(); });
          return next();
        }
        return next();
      });
  };

  // -- Progress ---------------------------------------------------------------
  U.renderProgress = function (root) {
    var st = App.Store.state, c = App.course, now = Date.now(), sum = E.summary(st, c, now);
    root.appendChild(h("header", { class: "page-head" }, h("h1", { text: "Progress" }),
      h("p", { class: "muted", text: "What you can do without help, and what is scheduled for review. The table shows the subject selected here." }), U.switcher()));
    root.appendChild(U.accountCard());
    var rows = [["Exercises attempted", sum.attempted], ["Exercises solved", sum.solved], ["Solved independently", U.pct(sum.independentRate)],
      ["Hints per solved exercise", sum.hintsPerSolved == null ? "—" : sum.hintsPerSolved.toFixed(1)], ["Tutor messages", sum.tutor], ["Answers viewed", sum.answers],
      ["Assessment items passed", U.pct(sum.checkRate) + " of " + sum.checkItems], ["Retention reviews passed", U.pct(sum.reviewRate) + " of " + sum.reviews],
      ["Active practice, last 7 days", U.fmtMin(sum.weekSec)]];
    root.appendChild(h("section", { class: "card" }, h("h2", { text: "Summary" }),
      h("dl", { class: "facts" }, rows.map(function (r) { return h("div", {}, h("dt", { text: r[0] }), h("dd", { text: String(r[1]) })); }))));

    var table = h("table", { class: "grid" }, h("thead", {}, h("tr", {}, ["", "Competency", "Status", "Independent", "Assisted", "Next review"].map(function (t) { return h("th", { text: t }); }))));
    var tb = h("tbody");
    Object.keys(c.comps).forEach(function (cid) {
      var k = c.comps[cid], x = st.comp[cid] || {};
      tb.appendChild(h("tr", {}, h("td", { text: k.n }), h("td", { text: k.title }), h("td", {}, U.chip(E.status(st, cid))),
        h("td", { class: "num", text: String(x.indep || 0) }), h("td", { class: "num", text: String(x.assisted || 0) }),
        h("td", { text: x.s === "mastered" && x.due ? (x.due <= now ? "Due now" : U.fmtDate(x.due)) : x.work ? "Practice queued" : "" })));
    });
    table.appendChild(tb);
    root.appendChild(h("section", { class: "card" }, h("h2", { text: "Competencies" }), h("div", { class: "scroll-x" }, table)));

    var log = h("table", { class: "grid" }, h("thead", {}, h("tr", {}, ["When", "Exercise", "Mode", "Result", "Tries"].map(function (t) { return h("th", { text: t }); }))));
    var lb = h("tbody");
    App.Store.log.slice(0, 30).forEach(function (e) {
      lb.appendChild(h("tr", {}, h("td", { text: U.fmtDate(e.t) }), h("td", { text: e.title }), h("td", { text: e.mode }),
        h("td", { text: e.ok ? E.ASSIST_LABEL[e.lvl] : "Not solved" }), h("td", { class: "num", text: String(e.subs) })));
    });
    log.appendChild(lb);
    root.appendChild(h("section", { class: "card" }, h("h2", { text: "Recent attempts" }),
      App.Store.log.length ? h("div", { class: "scroll-x" }, log) : h("p", { class: "muted", text: "No attempts yet." })));

    var confirmBox = h("div", { class: "confirm", hidden: true },
      h("p", { text: "This erases every competency status, schedule, draft and log entry. It cannot be undone." }),
      h("button", { class: "btn danger", id: "reset-yes", onclick: function () { App.Store.reset(); App.go("home"); } }, "Erase my progress"),
      h("button", { class: "btn", onclick: function () { confirmBox.hidden = true; } }, "Keep it"));
    root.appendChild(h("section", { class: "card" }, h("h2", { text: "System" }),
      h("dl", { class: "facts" },
        h("div", {}, h("dt", { text: "Progress storage" }), h("dd", { id: "store-note", text: App.Store.note })),
        h("div", {}, h("dt", { text: "Python" }), h("dd", { text: App.Runner.status === "ready" ? "Ready (Python 3.12 in your browser, " + App.Runner.detail + ")" : App.Runner.status === "failed" ? App.Runner.detail : App.Runner.status === "loading" ? "Starting…" : "Not started yet" })),

        h("div", {}, h("dt", { text: "Tutor" }), h("dd", { text: App.Tutor.ready ? "Available in practice. Off during checks, reviews and assessments." : App.Tutor.note }))),
      h("details", { class: "syslog" }, h("summary", { text: "Python start-up log" }), h("pre", { class: "out small", id: "engine-log", text: (App.Runner.log || []).join("\n") || "(empty)" })),
      h("button", { class: "btn", id: "reset-btn", onclick: function () { confirmBox.hidden = false; } }, "Reset all progress…"), confirmBox));
  };

  App.UI = U;
})();
