/* Degree dashboard: the WGU B.S. AI Engineering course list from the official program
   guide, a status per course that you set, and how this app's lessons map onto each
   published competency. The mapping is this project's own and is not endorsed by WGU. */
(function () {
  "use strict";
  var E = App.Engine, U = App.UI, h = U.h, D = {};
  var STATUS = [["not_started", "Not started"], ["studying", "Studying"], ["assessment_ready", "Assessment ready"], ["planned_transfer", "Planned for transfer"], ["transferred", "Transferred"], ["completed", "Completed at WGU"]];
  var LABEL = {}; STATUS.forEach(function (s) { LABEL[s[0]] = s[1]; });

  function statusOf(st, id) { return (st.wgu && st.wgu[id]) || "not_started"; }
  function refsOf(course, kind) { var out = []; course.comps.forEach(function (k) { k[kind].forEach(function (r) { out.push(r); }); }); return out; }
  /* Mastered and total competencies over a list of lesson references, each lesson counted once. */
  function coverage(st, refs) {
    var seen = {}, out = { total: 0, mastered: 0, demonstrated: 0, started: 0 };
    refs.forEach(function (r) {
      var c = App.courses[r.course]; if (!c) return;
      c.sections.forEach(function (sec) {
        if (r.sections && r.sections.indexOf(sec.id) < 0) return;
        sec.comps.forEach(function (cid) {
          if (seen[cid]) return; seen[cid] = 1;
          var s = E.status(st, cid); out.total += 1;
          if (s === "mastered") out.mastered += 1;
          if (s === "demonstrated") out.demonstrated += 1;
          if (s !== "not_introduced") out.started += 1;
        });
      });
    });
    return out;
  }
  function refLabel(r) {
    var c = App.courses[r.course]; if (!c) return r.course;
    if (!r.sections) return c.title;
    var ns = r.sections.map(function (sid) { return E.section(c, sid).n; });
    return c.title + ", section" + (ns.length > 1 ? "s " : " ") + ns.join(", ");
  }
  function bar(done, total, label) {
    return h("div", { class: "cov" }, h("div", { class: "cov-track", role: "img", "aria-label": label }, h("div", { class: "cov-fill", style: "width:" + (total ? Math.round(done / total * 100) : 0) + "%" })), h("span", { class: "small muted", text: label }));
  }
  function setStatus(id, value) {
    var st = App.Store.state; st.wgu = st.wgu || {};
    if (value === "not_started") delete st.wgu[id]; else st.wgu[id] = value;
    st.updatedAt = Date.now(); App.Store.save("main");
  }
  function firstOpen(st, refs) {
    for (var i = 0; i < refs.length; i++) { var c = App.courses[refs[i].course], p = c && E.progress(st, c, refs[i].sections); if (p && p.mastered < p.total) return c.id; }
    return refs.length ? refs[0].course : null;
  }

  D.render = function (root) {
    var W = App.WGU, st = App.Store.state;
    if (!W) { root.appendChild(h("p", { text: "The degree map is not loaded." })); return; }
    root.appendChild(h("header", { class: "page-head" }, h("h1", { text: "WGU B.S. AI Engineering" }),
      h("p", { class: "muted" }, "Program " + W.code + ", catalog " + W.catalog + ", guide published " + W.published + ". " + W.courses.length + " courses, " + W.totalCU + " competency units. ",
        h("a", { href: W.guide, target: "_blank", rel: "noopener", text: "Official program guide" }), ".")));

    // totals -----------------------------------------------------------------
    var cu = {}; STATUS.forEach(function (s) { cu[s[0]] = 0; });
    W.courses.forEach(function (c) { cu[statusOf(st, c.id)] += c.cu; });
    var done = cu.transferred + cu.completed, all = { total: 0, mastered: 0 };
    U.courseList().forEach(function (c) { var p = E.progress(st, c); all.total += p.total; all.mastered += p.mastered; });
    var tiles = [["Units finished", done + " / " + W.totalCU, cu.transferred + " transferred, " + cu.completed + " completed at WGU"],
      ["Planned for transfer", cu.planned_transfer + " CU", "courses you intend to bring in"], ["Assessment ready", cu.assessment_ready + " CU", "prepared here, not yet taken"],
      ["Studying", cu.studying + " CU", "in progress in this app"], ["Not started", cu.not_started + " CU", ""],
      ["Prep competencies mastered", all.mastered + " / " + all.total, "across the " + U.courseList().length + " subjects built so far"]];
    root.appendChild(h("section", { class: "tiles" }, tiles.map(function (t) { return h("div", { class: "tile" }, h("div", { class: "tile-label", text: t[0] }), h("div", { class: "tile-value", text: t[1] }), h("div", { class: "muted small", text: t[2] })); })));
    root.appendChild(h("div", { class: "seg", role: "img", "aria-label": "Competency units by status" }, STATUS.filter(function (s) { return cu[s[0]]; }).map(function (s) {
      return h("div", { class: "seg-part s-" + s[0], style: "flex:" + cu[s[0]], title: s[1] + ": " + cu[s[0]] + " CU" }, h("span", { text: s[1] + " " + cu[s[0]] }));
    })));

    // admission ----------------------------------------------------------------
    var pc = App.courses["pre-calc"], py = App.courses["py-fund"];
    root.appendChild(h("section", { class: "card" }, h("h2", { text: "Admission" }),
      h("ul", { class: "plain" }, W.admission.map(function (t) { return h("li", { text: t }); })),
      h("p", { class: "note warn", text: W.admissionNote }),
      h("div", { class: "adm" },
        pc ? h("div", {}, h("strong", { text: "Precalculus readiness" }), bar(E.progress(st, pc).mastered, E.progress(st, pc).total, E.progress(st, pc).mastered + " of " + E.progress(st, pc).total + " competencies mastered")) : null,
        py ? h("div", {}, h("strong", { text: "Programming readiness" }), bar(E.progress(st, py).mastered, E.progress(st, py).total, E.progress(st, py).mastered + " of " + E.progress(st, py).total + " competencies mastered")) : null),
      h("p", { class: "small" }, h("a", { href: W.admissionUrl, target: "_blank", rel: "noopener", text: "WGU School of Technology admission requirements" }))));

    // study order -------------------------------------------------------------------
    var order = h("ol", { class: "queue" });
    U.courseList().forEach(function (c) {
      var p = E.progress(st, c);
      order.appendChild(h("li", {}, h("div", {}, h("div", { class: "q-title", text: c.title }), bar(p.mastered, p.total, p.mastered + " of " + p.total + " mastered" + (p.demonstrated ? ", " + p.demonstrated + " awaiting a check" : ""))),
        h("button", { class: "btn" + (c.id === App.course.id ? " primary" : ""), "data-study": c.id, onclick: function () { U.setFocus(c.id); App.go("home"); } }, c.id === App.course.id ? "Continue" : "Study this")));
    });
    root.appendChild(h("section", { class: "card" }, h("h2", { text: "Study order" }), order,
      h("p", { class: "muted small", text: "Planned next, not built yet: " + W.planned.join(", ") + "." })));

    // courses by term ------------------------------------------------------------------
    var terms = {};
    W.courses.forEach(function (c) { (terms[c.term] = terms[c.term] || []).push(c); });
    Object.keys(terms).sort(function (a, b) { return a - b; }).forEach(function (t) {
      var sec = h("section", { class: "card deg-term" }, h("h2", { text: "Term " + t + " in the standard path · " + terms[t].reduce(function (n, c) { return n + c.cu; }, 0) + " CU" }));
      terms[t].forEach(function (c) { sec.appendChild(courseRow(c, st)); });
      root.appendChild(sec);
    });
    root.appendChild(h("p", { class: "muted small", text: "Course names, competency units, competencies and prerequisites are taken from WGU's published program guide; competency wording is paraphrased. Term numbers are as read from the guide's Standard Path table: confirm them against the PDF. Lesson mappings and practice assessments are original to this app. They are not WGU materials and do not reproduce or predict WGU assessments." }));
  };

  function courseRow(c, st) {
    var covers = refsOf(c, "covers"), found = refsOf(c, "foundation"), cov = coverage(st, covers), status = statusOf(st, c.id);
    var select = h("select", { class: "status s-" + status, "aria-label": "Status of " + c.name, "data-wgu": c.id });
    STATUS.forEach(function (s) { var o = h("option", { value: s[0], text: s[1] }); if (s[0] === status) o.selected = true; select.appendChild(o); });
    select.addEventListener("change", function () { setStatus(c.id, select.value); App.render(); });
    var sims = (st.sims || {})[c.id] || [], last = sims[sims.length - 1];
    var prep = covers.length ? bar(cov.mastered, cov.total, "Prep: " + cov.mastered + " of " + cov.total + " competencies mastered") :
      h("span", { class: "small muted", text: found.length ? "Foundations only so far" : c.gened ? "General education: no prep module" : "No prep module yet" });
    var ready = covers.length && cov.mastered === cov.total && last && last.solved / last.total >= 0.8;
    var hint = ready && (status === "not_started" || status === "studying") ? "Prep complete and practice assessment at 80% or better. You can mark this Assessment ready." :
      cov.started && status === "not_started" ? "You have started the prep for this course." : "";
    var body = h("div", { class: "deg-body" }, h("p", { text: c.summary }),
      c.prereq ? h("p", { class: "small" }, h("strong", { text: "Prerequisite: " }), c.prereq) : null,
      h("div", { class: "out-label", text: "Published competencies (paraphrased)" }));
    var list = h("ul", { class: "deg-comps" });
    c.comps.forEach(function (k) {
      var li = h("li", {}, h("div", { text: k.t }));
      k.covers.forEach(function (r) { var p = coverage(st, [r]); li.appendChild(h("div", { class: "map covers" }, h("span", { class: "tag", text: "Covered by" }), refLabel(r) + " · " + p.mastered + "/" + p.total + " mastered")); });
      k.foundation.forEach(function (r) { var p = coverage(st, [r]); li.appendChild(h("div", { class: "map" }, h("span", { class: "tag", text: "Foundation" }), refLabel(r) + " · " + p.mastered + "/" + p.total + " mastered")); });
      if (!k.covers.length && !k.foundation.length) li.appendChild(h("div", { class: "map none muted", text: "No lessons yet" }));
      list.appendChild(li);
    });
    body.appendChild(list);
    var actions = h("div", { class: "row" });
    var target = firstOpen(st, covers.length ? covers : found);
    if (target) actions.appendChild(h("button", { class: "btn small", "data-study-for": c.id, onclick: function () { U.setFocus(target); if (status === "not_started") setStatus(c.id, "studying"); App.go("home"); } }, "Study for this course"));
    if (covers.length) actions.appendChild(h("button", { class: "btn small", "data-sim": c.id, onclick: function () { App.Player.open(E.buildSim(st, App.courses, covers, "Practice assessment: " + c.name, c.id)); } }, "Take a practice assessment"));
    if (last) actions.appendChild(h("span", { class: "small muted", text: "Last practice assessment: " + last.solved + " of " + last.total + " (" + Math.round(last.solved / last.total * 100) + "%) on " + new Date(last.t).toLocaleDateString() }));
    body.appendChild(actions);
    return h("details", { class: "deg-row", id: "wgu-" + c.id },
      h("summary", {}, h("span", { class: "deg-name" }, h("span", { text: c.name }), h("span", { class: "muted small", text: c.cu + " CU · " + c.area })),
        h("span", { class: "deg-prep" }, prep), h("span", { class: "deg-status", onclick: function (e) { e.stopPropagation(); } }, select)),
      hint ? h("p", { class: "note small", text: hint }) : null, body);
  }

  App.Degree = D;
})();
