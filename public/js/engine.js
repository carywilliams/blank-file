/* Competency, progression and retention engine. Pure logic: no DOM, no storage.
   Every function that depends on time takes `now` (ms) so it can be tested. */
(function (root) {
  "use strict";
  var DAY = 86400000;
  var INTERVALS = [1, 3, 7, 14, 30];      // days after mastery; then every 60
  var RANK = { not_introduced: 0, learning: 1, practicing: 2, review_required: 2, demonstrated: 3, mastered: 4 };
  var LABEL = {
    not_introduced: "Not introduced", learning: "Learning", practicing: "Practicing",
    demonstrated: "Demonstrated", mastered: "Mastered", review_required: "Review required"
  };

  function newState(now) {
    return { v: 1, createdAt: now, updatedAt: now, comp: {}, items: {}, levels: {}, checks: {}, projects: {},
      diag: { done: false, offered: false, passed: [] }, diags: {}, wgu: {}, sims: {}, focus: null,
      stats: { solved: 0, solvedIndep: 0, hints: 0, tutor: 0, answers: 0, submissions: 0, checkItems: 0, checkSolved: 0, reviews: 0, reviewsPassed: 0, days: {} },
      pos: null };
  }

  function comp(state, cid) {
    return state.comp[cid] || (state.comp[cid] = { s: "not_introduced", stage: 0, due: null, indep: 0, assisted: 0, fails: 0, work: false, placed: false, m: false, last: null });
  }
  function status(state, cid) { return state.comp[cid] ? state.comp[cid].s : "not_introduced"; }
  function dayKey(now) { var d = new Date(now); return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function day(state, now) { var k = dayKey(now); return state.stats.days[k] || (state.stats.days[k] = { sec: 0, solved: 0, indep: 0 }); }

  function assistLevel(a) {
    a = a || {};
    if (a.solution) return "answer";
    var n = (a.hints || 0) + (a.tutor || 0);
    if (n === 0) return "independent";
    if (n === 1) return "minor";
    return "extensive";
  }
  var ASSIST_LABEL = { independent: "Independent", minor: "Minor assistance", extensive: "Extensive assistance", answer: "After viewing the answer" };

  function isEvidence(item) { return item.kind !== "predict" && (item.role === "independent" || item.role === "debug"); }
  /* Placement record per course. The first course keeps the original field. */
  function diagOf(state, course) {
    if (!course || course.id === "py-fund") return state.diag;
    state.diags = state.diags || {};
    return state.diags[course.id] || (state.diags[course.id] = { done: false, passed: [] });
  }
  function nextDue(stage, now) { return now + (stage < INTERVALS.length ? INTERVALS[stage] : 60) * DAY; }
  function master(c, now) { c.s = "mastered"; c.m = true; c.stage = 0; c.due = nextDue(0, now); c.work = false; c.fails = 0; }

  /* Record one finished attempt at an item. ev: {item, mode, solved, submissions, assist, seconds}
     mode: learn | practice | review | check | diag | project. Returns {level, events[]}. */
  function record(state, course, ev, now) {
    var item = course.items[ev.item], events = [], lvl = assistLevel(ev.assist), st = state.stats;
    var rec = state.items[item.id] || (state.items[item.id] = { n: 0, solved: 0, last: 0, best: null });
    rec.n += 1; rec.last = now;
    st.submissions += ev.submissions || 0;
    st.hints += (ev.assist && ev.assist.hints) || 0;
    st.tutor += (ev.assist && ev.assist.tutor) || 0;
    if (ev.assist && ev.assist.solution) st.answers += 1;
    if (ev.solved) {
      rec.solved += 1;
      var order = ["answer", "extensive", "minor", "independent"];
      if (!rec.best || order.indexOf(lvl) > order.indexOf(rec.best)) rec.best = lvl;
      if (item.kind !== "predict") {
        st.solved += 1; day(state, now).solved += 1;
        if (lvl === "independent") { st.solvedIndep += 1; day(state, now).indep += 1; }
      }
    }
    state.updatedAt = now;
    if (ev.mode === "project") {
      var p = state.projects[item.project] || (state.projects[item.project] = { stages: {}, done: false });
      if (ev.solved) p.stages[item.id] = lvl;
      p.done = course.projects[item.project].stages.every(function (s) { return p.stages[s]; });
      if (p.done) events.push("project_done");
      return { level: lvl, events: events };
    }
    if (!item.comp) return { level: lvl, events: events };
    var c = comp(state, item.comp);
    c.last = now;

    if (ev.mode === "review") {
      st.reviews += 1;
      if (ev.solved && (ev.submissions || 1) <= 2) {
        st.reviewsPassed += 1; c.stage += 1; c.due = nextDue(c.stage, now); c.s = "mastered"; events.push("review_passed");
      } else if (ev.solved) {
        st.reviewsPassed += 1; c.due = nextDue(Math.max(0, c.stage - 1), now); events.push("review_slow");
      } else {
        c.s = "review_required"; c.work = true; c.stage = 0; c.due = null; c.fails += 1; events.push("review_failed");
      }
      return { level: lvl, events: events };
    }
    if (ev.mode === "check") {
      st.checkItems += 1;
      if (ev.solved) { st.checkSolved += 1; master(c, now); events.push("mastered"); }
      else { if (!c.m) c.s = "practicing"; c.work = true; c.fails += 1; events.push("check_failed"); }
      return { level: lvl, events: events };
    }
    if (ev.mode === "diag" || ev.mode === "sim") return { level: lvl, events: events };

    // learn / practice
    if (c.s === "not_introduced") c.s = "learning";
    if (ev.solved) {
      if (c.s === "learning") c.s = "practicing";
      if (isEvidence(item)) {
        if (lvl === "independent") {
          c.indep += 1; c.work = false; c.fails = 0;
          if (c.s === "review_required") { master(c, now); events.push("recovered"); }
          else if (c.s === "practicing") { c.s = "demonstrated"; events.push("demonstrated"); }
        } else {
          c.assisted += 1;
          if (RANK[c.s] < RANK.demonstrated || c.s === "review_required") { c.work = true; events.push("needs_independent"); }
        }
      }
    } else {
      c.fails += 1;
      if (isEvidence(item) && (RANK[c.s] < RANK.demonstrated || c.s === "review_required")) { c.work = true; events.push("needs_practice"); }
    }
    return { level: lvl, events: events };
  }

  function introduce(state, cid, now) { var c = comp(state, cid); if (c.s === "not_introduced") { c.s = "learning"; c.last = now; state.updatedAt = now; } }

  // -- structure ------------------------------------------------------------
  function section(course, sid) { for (var i = 0; i < course.sections.length; i++) if (course.sections[i].id === sid) return course.sections[i]; return null; }
  function sectionPassed(state, course, sid) { return section(course, sid).comps.every(function (c) { return state.comp[c] && state.comp[c].m; }); }
  function sectionUnlocked(state, course, sid) {
    var i = course.sections.findIndex(function (s) { return s.id === sid; });
    return i === 0 || sectionPassed(state, course, course.sections[i - 1].id);
  }
  function levelDone(state, cid) { return !!(state.levels[cid] && state.levels[cid].done); }
  function levelUnlocked(state, course, cid) {
    var sec = section(course, course.comps[cid].section);
    if (!sectionUnlocked(state, course, sec.id)) return false;
    var i = sec.comps.indexOf(cid);
    return i === 0 || levelDone(state, sec.comps[i - 1]) || RANK[status(state, sec.comps[i - 1])] >= RANK.demonstrated;
  }
  function checkReady(state, course, sid) {
    if (!sectionUnlocked(state, course, sid) || sectionPassed(state, course, sid)) return false;
    return section(course, sid).comps.every(function (c) {
      var x = state.comp[c]; return x && (x.m || (x.s === "demonstrated" && !x.work));
    });
  }

  function pickVariant(state, course, cid, exclude) {
    exclude = exclude || [];
    var pool = course.comps[cid].pool.filter(function (id) { return exclude.indexOf(id) < 0; });
    if (!pool.length) pool = course.comps[cid].pool.slice();
    pool.sort(function (a, b) { return ((state.items[a] || {}).last || 0) - ((state.items[b] || {}).last || 0); });
    return pool[0];
  }

  // -- sessions ---------------------------------------------------------------
  function buildLevel(state, course, cid) {
    var c = course.comps[cid], pages = c.pages.map(function (p) { return { t: p.t, title: p.title, md: p.md, code: p.code, comp: cid, lang: p.lang, db: p.db }; });
    if (c.predicts.length) pages.push({ t: "item", id: c.predicts[0] });
    pages.push({ t: "item", id: c.guided });
    if (c.debug) pages.push({ t: "item", id: c.debug });
    pages.push({ t: "item", id: c.pool[0] });
    return { course: course.id, kind: "level", mode: "learn", id: cid, title: c.n + " " + c.title, pages: pages, assist: true };
  }
  function buildPractice(state, course, cid) {
    var c = course.comps[cid], x = comp(state, cid), pages = [{ t: "recap", comp: cid }];
    if (x.fails >= 3 && c.prereqs.length) pages.push({ t: "recap", comp: c.prereqs[c.prereqs.length - 1], prereq: true });
    if (x.fails >= 2 || x.s === "review_required") {
      if (c.predicts.length > 1) pages.push({ t: "item", id: c.predicts[1] });
      pages.push({ t: "item", id: c.guided });
    }
    pages.push({ t: "item", id: pickVariant(state, course, cid, [c.pool[0]]), goal: true });
    return { course: course.id, kind: "practice", mode: "practice", id: cid, title: "Practice: " + c.title, pages: pages, assist: true };
  }
  function dueReviews(state, course, now) {
    var out = [];
    Object.keys(state.comp).forEach(function (cid) {
      var c = state.comp[cid];
      if (course.comps[cid] && c.s === "mastered" && c.due && c.due <= now) out.push(cid);
    });
    out.sort(function (a, b) { return state.comp[a].due - state.comp[b].due; });
    return out;
  }
  function buildReview(state, course, now) {
    var cids = dueReviews(state, course, now).slice(0, 5);
    return { course: course.id, kind: "review", mode: "review", id: "review", title: "Retention review: " + course.title, assist: false, maxSubmissions: 3,
      pages: cids.map(function (cid) { return { t: "item", id: pickVariant(state, course, cid) }; }) };
  }
  function buildCheck(state, course, sid) {
    var sec = section(course, sid), pages = [];
    sec.comps.forEach(function (cid) {
      if (!(state.comp[cid] && state.comp[cid].m)) pages.push({ t: "item", id: pickVariant(state, course, cid) });
    });
    var earlier = Object.keys(state.comp).filter(function (cid) {
      return course.comps[cid] && state.comp[cid].m && course.comps[cid].section !== sid;
    }).sort(function (a, b) { return (state.comp[a].last || 0) - (state.comp[b].last || 0); });
    if (earlier.length) pages.push({ t: "item", id: pickVariant(state, course, earlier[0]), mode: "review", cumulative: true });
    return { course: course.id, kind: "check", mode: "check", id: sid, title: "Section " + sec.n + " check: " + sec.title, pages: pages, assist: false, maxSubmissions: 3 };
  }
  function finishCheck(state, course, sid, now) {
    var k = state.checks[sid] || (state.checks[sid] = { attempts: 0, passed: false });
    k.attempts += 1; k.last = now; k.passed = sectionPassed(state, course, sid);
    state.updatedAt = now;
    return k.passed;
  }
  function buildDiag(course) {
    return { course: course.id, kind: "diag", mode: "diag", id: "diag", title: "Placement check: " + course.title, assist: false, maxSubmissions: 2, stopAfterMisses: 2,
      pages: course.diag.map(function (d) { return { t: "item", id: d.item, section: d.section }; }) };
  }
  function placeSection(state, course, sid, now) {
    section(course, sid).comps.forEach(function (cid) {
      var c = comp(state, cid);
      if (RANK[c.s] < RANK.demonstrated) { c.s = "demonstrated"; c.placed = true; c.last = now; }
    });
    var d = diagOf(state, course); if (d.passed.indexOf(sid) < 0) d.passed.push(sid);
    state.updatedAt = now;
  }
  function buildProject(state, course, pid) {
    var p = course.projects[pid];
    return { course: course.id, kind: "project", mode: "project", id: pid, title: "Project: " + p.title, assist: true, noSolution: true,
      pages: [{ t: "intro", title: p.title, md: p.intro }].concat(p.stages.map(function (id) { return { t: "item", id: id }; })) };
  }

  // -- what to do next --------------------------------------------------------
  function queue(state, course, now) {
    var q = [], due = dueReviews(state, course, now);
    if (due.length) q.push({ type: "review", n: due.length, title: due.length + " retention review" + (due.length > 1 ? "s" : "") + " due",
      detail: due.slice(0, 3).map(function (c) { return course.comps[c].title; }).join("; ") });
    course.sections.forEach(function (sec) {
      if (!sectionUnlocked(state, course, sec.id)) return;
      sec.comps.forEach(function (cid) {
        var c = state.comp[cid];
        if (c && c.work) q.push({ type: "practice", cid: cid, title: "Practice: " + course.comps[cid].title,
          detail: c.s === "review_required" ? "Review required after a missed retention check" : "Solve a fresh problem without help to show you have it" });
      });
    });
    for (var i = 0; i < course.sections.length; i++) {
      var sec = course.sections[i];
      if (!sectionUnlocked(state, course, sec.id)) break;
      if (sectionPassed(state, course, sec.id)) {
        if (sec.project && !(state.projects[sec.project] && state.projects[sec.project].done))
          q.push({ type: "project", pid: sec.project, title: "Project: " + course.projects[sec.project].title, detail: course.projects[sec.project].detail || "Combine the competencies so far on one business problem" });
        continue;
      }
      if (checkReady(state, course, sec.id)) {
        q.push({ type: "check", sid: sec.id, title: "Section " + sec.n + " check: " + sec.title, detail: "Independent assessment. Hints and tutor are off." });
      } else {
        var next = sec.comps.filter(function (cid) { return !levelDone(state, cid) && RANK[status(state, cid)] < RANK.demonstrated; })[0];
        if (next && !(state.comp[next] && state.comp[next].work))
          q.push({ type: "level", cid: next, title: "Level " + course.comps[next].n + ": " + course.comps[next].title, detail: "Section " + sec.n + ": " + sec.title });
      }
      break;
    }
    if (!q.length) q.push({ type: "done", title: "Nothing due right now", detail: "Every competency is mastered and no reviews are due today." });
    return q;
  }

  /* Share of a course (or of some of its sections) that is mastered, for the degree dashboard. */
  function progress(state, course, sectionIds) {
    var out = { total: 0, mastered: 0, demonstrated: 0, started: 0, review: 0 };
    course.sections.forEach(function (sec) {
      if (sectionIds && sectionIds.indexOf(sec.id) < 0) return;
      sec.comps.forEach(function (cid) {
        var s = status(state, cid); out.total += 1;
        if (s !== "not_introduced") out.started += 1;
        if (s === "demonstrated") out.demonstrated += 1;
        if (s === "mastered") out.mastered += 1;
        if (s === "review_required") out.review += 1;
      });
    });
    return out;
  }
  /* An original practice assessment across the sections mapped to one degree course:
     one unseen variant per competency, no help. Mastered competencies are scored as
     retention reviews; the rest are scored without changing their status. */
  function buildSim(state, courses, refs, title, key, cap) {
    var pages = [];
    refs.forEach(function (r) {
      var course = courses[r.course]; if (!course) return;
      course.sections.forEach(function (sec) {
        if (r.sections && r.sections.indexOf(sec.id) < 0) return;
        sec.comps.forEach(function (cid) {
          pages.push({ t: "item", course: course.id, id: pickVariant(state, course, cid), mode: state.comp[cid] && state.comp[cid].s === "mastered" ? "review" : "sim" });
        });
      });
    });
    cap = cap || 14;
    if (pages.length > cap) { var step = pages.length / cap; pages = pages.filter(function (_, i) { return Math.floor(i % step) === 0; }).slice(0, cap); }
    return { course: refs[0].course, kind: "sim", mode: "sim", id: key, title: title, pages: pages, assist: false, maxSubmissions: 2 };
  }
  function finishSim(state, key, solved, total, now) {
    state.sims = state.sims || {};
    var list = state.sims[key] || (state.sims[key] = []);
    list.push({ t: now, solved: solved, total: total }); if (list.length > 10) list.shift();
    state.updatedAt = now;
  }

  function summary(state, course, now) {
    var counts = { not_introduced: 0, learning: 0, practicing: 0, demonstrated: 0, mastered: 0, review_required: 0 }, total = 0, upcoming = [];
    Object.keys(course.comps).forEach(function (cid) { counts[status(state, cid)] += 1; total += 1; });
    for (var d = 0; d < 14; d++) upcoming.push({ day: d, n: 0 });
    var overdue = 0;
    Object.keys(state.comp).forEach(function (cid) {
      var c = state.comp[cid];
      if (!course.comps[cid] || c.s !== "mastered" || !c.due) return;
      var start = new Date(now); start.setHours(0, 0, 0, 0);
      var dd = Math.floor((c.due - start.getTime()) / DAY);
      if (c.due <= now) overdue += 1;
      else if (dd >= 0 && dd < 14) upcoming[dd].n += 1;
    });
    var st = state.stats, week = 0;
    for (var i = 0; i < 7; i++) { var k = dayKey(now - i * DAY); week += (st.days[k] || {}).sec || 0; }
    return {
      counts: counts, total: total, mastered: counts.mastered + counts.review_required, overdue: overdue, upcoming: upcoming,
      attempted: Object.keys(state.items).length, solved: st.solved,
      independentRate: st.solved ? st.solvedIndep / st.solved : null,
      hintsPerSolved: st.solved ? st.hints / st.solved : null, tutor: st.tutor, answers: st.answers,
      checkRate: st.checkItems ? st.checkSolved / st.checkItems : null, checkItems: st.checkItems,
      checksPassed: course.sections.filter(function (s) { return sectionPassed(state, course, s.id); }).length,
      reviewRate: st.reviews ? st.reviewsPassed / st.reviews : null, reviews: st.reviews,
      todaySec: (st.days[dayKey(now)] || {}).sec || 0, weekSec: week
    };
  }

  var Engine = {
    DAY: DAY, INTERVALS: INTERVALS, RANK: RANK, LABEL: LABEL, ASSIST_LABEL: ASSIST_LABEL,
    newState: newState, comp: comp, status: status, dayKey: dayKey, day: day, assistLevel: assistLevel, isEvidence: isEvidence,
    record: record, introduce: introduce, section: section, sectionPassed: sectionPassed, sectionUnlocked: sectionUnlocked,
    levelDone: levelDone, levelUnlocked: levelUnlocked, checkReady: checkReady, pickVariant: pickVariant,
    buildLevel: buildLevel, buildPractice: buildPractice, dueReviews: dueReviews, buildReview: buildReview,
    buildCheck: buildCheck, finishCheck: finishCheck, buildDiag: buildDiag, placeSection: placeSection, buildProject: buildProject,
    queue: queue, summary: summary, diagOf: diagOf, progress: progress, buildSim: buildSim, finishSim: finishSim
  };
  root.App = root.App || {};
  root.App.Engine = Engine;
  if (typeof module !== "undefined" && module.exports) module.exports = Engine;
})(typeof window !== "undefined" ? window : globalThis);
