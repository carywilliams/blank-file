/* Persistence. Everything is written to this browser first, so the app is instant and
   keeps working offline. When signed in, the same data is saved to the database:
   the learner state as one document, plus one row per competency, finished attempt,
   submission and assessment. Rows that could not be sent wait in an outbox. */
(function () {
  "use strict";
  var E = App.Engine, C = App.Cloud, KEY = "blankfile.v1.";
  var S = { state: null, drafts: {}, hist: {}, log: [], outbox: [], mode: "local", note: "Saved in this browser only.", listeners: [] };
  var timers = {}, busy = {}, again = {}, pushedComp = {}, draftQueue = {}, flushing = false;

  function readLocal(name) { try { var s = window.localStorage.getItem(KEY + name); return s ? JSON.parse(s) : null; } catch (e) { return null; } }
  function writeLocal(name, v) { try { window.localStorage.setItem(KEY + name, JSON.stringify(v)); } catch (e) {} }
  function emit(what) { S.listeners.forEach(function (f) { try { f(what); } catch (e) {} }); }
  function clone(v) { return JSON.parse(JSON.stringify(v)); }
  function uuid() {
    if (window.crypto && window.crypto.randomUUID) return window.crypto.randomUUID();
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, function (c) { var r = Math.random() * 16 | 0; return (c === "x" ? r : (r & 3) | 8).toString(16); });
  }
  function iso(ms) { return ms ? new Date(ms).toISOString() : null; }
  function setMode(mode, note) { if (S.mode !== mode || S.note !== note) { S.mode = mode; S.note = note; emit("mode"); } }
  function online() { return C.configured && !!C.session; }
  function isEmpty(st) { return !Object.keys(st.items).length && !Object.keys(st.comp).length && !st.diag.done && !Object.keys(st.wgu || {}).length; }
  S.onChange = function (f) { S.listeners.push(f); };
  S.reportHealth = function (h) { writeLocal("health", h); };

  function body(name) {
    if (name === "main") return clone(S.state);
    if (name === "work") return clone({ drafts: S.drafts, hist: S.hist, updatedAt: Date.now() });
    return clone({ entries: S.log, updatedAt: Date.now() });
  }
  function courseOf(cid) { var ids = Object.keys(App.courses); for (var i = 0; i < ids.length; i++) if (App.courses[ids[i]].comps[cid]) return ids[i]; return null; }
  function compRows() {
    var uid = C.user.id, rows = [];
    Object.keys(S.state.comp).forEach(function (cid) {
      var c = S.state.comp[cid];
      var row = { user_id: uid, comp_id: cid, course_id: courseOf(cid), status: c.s, review_stage: c.stage || 0, due_at: iso(c.due), independent_solves: c.indep || 0,
        assisted_solves: c.assisted || 0, fails: c.fails || 0, needs_practice: !!c.work, mastered_once: !!c.m, last_activity_at: iso(c.last) };
      var sig = JSON.stringify(row);
      if (pushedComp[cid] !== sig) { row._sig = sig; rows.push(row); }
    });
    return rows;
  }
  /* Send the learner state and any competency rows that changed since the last send. */
  function pushMain() {
    if (!online()) return;
    if (busy.main) { again.main = true; return; }
    busy.main = true; again.main = false;
    var snapshot = body("main"), rows = compRows();
    C.upsert("learner_state", [{ user_id: C.user.id, state: snapshot, updated_at: iso(snapshot.updatedAt || Date.now()) }], "user_id").then(function () {
      if (!rows.length) return;
      var clean = rows.map(function (r) { var o = clone(r); delete o._sig; return o; });
      return C.upsert("competencies", clean, "user_id,comp_id").then(function () { rows.forEach(function (r) { pushedComp[r.comp_id] = r._sig; }); });
    }).then(function () { setMode("cloud", "Saved to your account as " + C.user.email + "."); },
      function (err) { setMode("local", "Saved in this browser. The last save to your account failed (" + err.message + "); it will be retried."); })
      .then(function () { busy.main = false; if (again.main) pushMain(); flush(); });
  }
  function pushDrafts() {
    if (!online()) return;
    var ids = Object.keys(draftQueue); if (!ids.length) return;
    var rows = [], gone = [];
    ids.forEach(function (id) { if (S.drafts[id]) rows.push({ user_id: C.user.id, item_id: id, content: S.drafts[id].c, updated_at: iso(S.drafts[id].t) }); else gone.push(id); });
    draftQueue = {};
    var p = rows.length ? C.upsert("drafts", rows, "user_id,item_id") : Promise.resolve();
    p.then(function () { return gone.length ? C.remove("drafts", "item_id=in.(" + gone.map(function (g) { return '"' + g + '"'; }).join(",") + ")") : null; })
      .catch(function () { ids.forEach(function (id) { draftQueue[id] = 1; }); });
  }
  /* Append-only rows (attempts, submissions, assessments) leave through the outbox, in order. */
  function queue(table, row) {
    row.id = uuid();
    S.outbox.push({ t: table, r: row }); if (S.outbox.length > 1000) S.outbox.shift();
    writeLocal("outbox", S.outbox); flush();
  }
  function flush() {
    if (flushing || !online() || !S.outbox.length) return;
    flushing = true;
    var table = S.outbox[0].t, batch = [];
    for (var i = 0; i < S.outbox.length && batch.length < 50 && S.outbox[i].t === table; i++) batch.push(S.outbox[i]);
    C.upsert(table, batch.map(function (b) { return b.r; }), "id").then(function () {
      S.outbox = S.outbox.filter(function (b) { return batch.indexOf(b) < 0; }); writeLocal("outbox", S.outbox);
      flushing = false; flush();
    }, function () { flushing = false; });
  }

  S.save = function (name) {
    name = name || "main";
    writeLocal(name, body(name));
    clearTimeout(timers[name]);
    if (name === "main") timers.main = setTimeout(pushMain, 1500);
    if (name === "work") timers.work = setTimeout(pushDrafts, 4000);
  };

  /* After sign-in: a browser with no progress takes the account's copy; otherwise the newer one wins. */
  function connect() {
    if (!online()) { setMode("local", C.configured ? "Not signed in. Progress is saved in this browser only." : "Saved in this browser only."); return Promise.resolve(); }
    pushedComp = {};
    return C.select("learner_state", "select=state,updated_at&user_id=eq." + C.user.id).then(function (rows) {
      var remote = rows && rows[0] && rows[0].state;
      if (remote && remote.v === 1 && (isEmpty(S.state) || (remote.updatedAt || 0) > (S.state.updatedAt || 0))) {
        S.state = clone(remote); writeLocal("main", S.state);
        return Promise.all([C.select("drafts", "select=item_id,content,updated_at"), C.select("attempts", "select=item_id,title,mode,solved,assist_level,submissions,seconds,created_at&order=created_at.desc&limit=300")]).then(function (r) {
          (r[0] || []).forEach(function (d) { var t = Date.parse(d.updated_at); if (!S.drafts[d.item_id] || S.drafts[d.item_id].t < t) S.drafts[d.item_id] = { c: d.content, t: t }; });
          writeLocal("work", body("work"));
          if (!S.log.length) { S.log = (r[1] || []).map(function (a) { return { t: Date.parse(a.created_at), item: a.item_id, title: a.title || a.item_id, mode: a.mode, ok: a.solved, lvl: a.assist_level, subs: a.submissions, sec: a.seconds }; }); writeLocal("log", body("log")); }
          setMode("cloud", "Saved to your account as " + C.user.email + "."); emit("replaced");
        });
      }
      setMode("cloud", "Saved to your account as " + C.user.email + ".");
      if (!isEmpty(S.state)) pushMain();
    }).catch(function (err) { setMode("local", "Saved in this browser. Your account could not be reached (" + err.message + ")."); }).then(flush);
  }

  S.init = function () {
    var s = readLocal("main");
    S.state = s && s.v === 1 ? s : E.newState(Date.now());
    var w = readLocal("work") || {};
    S.drafts = w.drafts || {}; S.hist = w.hist || {};
    S.log = (readLocal("log") || {}).entries || [];
    S.outbox = readLocal("outbox") || [];
    C.onChange(function () { connect(); emit("auth"); });
    window.addEventListener("online", function () { pushMain(); flush(); });
    connect();
  };

  S.setDraft = function (id, code) {
    S.drafts[id] = { c: String(code).slice(0, 6000), t: Date.now() }; draftQueue[id] = 1;
    var ids = Object.keys(S.drafts);
    if (ids.length > 80) { ids.sort(function (a, b) { return S.drafts[a].t - S.drafts[b].t; }); delete S.drafts[ids[0]]; draftQueue[ids[0]] = 1; }
    S.save("work");
  };
  S.getDraft = function (id) { return S.drafts[id] ? S.drafts[id].c : null; };
  S.clearDraft = function (id) { if (S.drafts[id]) { delete S.drafts[id]; draftQueue[id] = 1; S.save("work"); } };
  S.addHistory = function (id, code, ok) {
    var h = S.hist[id] || (S.hist[id] = []);
    h.unshift({ c: String(code).slice(0, 6000), ok: !!ok, t: Date.now() });
    if (h.length > 3) h.length = 3;
    var ids = Object.keys(S.hist);
    if (ids.length > 60) { ids.sort(function (a, b) { return S.hist[a][0].t - S.hist[b][0].t; }); delete S.hist[ids[0]]; }
    S.save("work");
  };
  S.lastPassing = function (id) { var h = S.hist[id] || []; for (var i = 0; i < h.length; i++) if (h[i].ok) return h[i].c; return null; };
  S.addLog = function (entry) { S.log.unshift(entry); if (S.log.length > 300) S.log.length = 300; S.save("log"); };

  /* One finished exercise. */
  S.recordAttempt = function (a) {
    queue("attempts", { item_id: a.item, title: a.title, course_id: a.course, comp_id: a.comp || null, kind: a.kind, mode: a.mode, solved: !!a.solved, assist_level: a.level,
      submissions: a.submissions || 0, hints: a.hints || 0, tutor_messages: a.tutor || 0, solution_viewed: !!a.solution, seconds: a.seconds || 0, created_at: iso(Date.now()) });
  };
  /* One press of Check answer, with what was submitted. */
  S.recordSubmission = function (s) {
    queue("submissions", { item_id: s.item, course_id: s.course, mode: s.mode, content: String(s.content).slice(0, 8000), passed: !!s.passed, summary: String(s.summary || "").slice(0, 500), created_at: iso(Date.now()) });
  };
  /* One finished section check, review session, placement check or practice assessment. */
  S.recordAssessment = function (a) {
    queue("assessments", { kind: a.kind, ref: a.ref, course_id: a.course, solved: a.solved, total: a.total, passed: a.passed === undefined ? null : !!a.passed, created_at: iso(Date.now()) });
  };

  /* Everything this browser holds, as one object for a backup file. */
  S.exportBackup = function () { return { app: "blank-file", version: 1, exportedAt: new Date().toISOString(), state: body("main"), work: body("work"), log: S.log.slice(), outbox: S.outbox.slice() }; };
  S.importBackup = function (b) {
    if (!b || b.app !== "blank-file" || !b.state || b.state.v !== 1) throw new Error("This file is not a Blank File backup.");
    S.state = clone(b.state); S.state.updatedAt = Date.now();
    S.drafts = (b.work && b.work.drafts) || {}; S.hist = (b.work && b.work.hist) || {}; S.log = b.log || [];
    writeLocal("main", body("main")); writeLocal("work", body("work")); writeLocal("log", body("log"));
    pushedComp = {}; pushMain(); emit("replaced");
  };
  S.reset = function () {
    S.state = E.newState(Date.now()); S.drafts = {}; S.hist = {}; S.log = [];
    S.save("main"); S.save("work"); S.save("log");
    if (online()) { C.remove("competencies", "user_id=eq." + C.user.id).catch(function () {}); C.remove("drafts", "user_id=eq." + C.user.id).catch(function () {}); }
    pushedComp = {}; pushMain();
    emit("replaced");
  };
  S.syncNow = function () { pushMain(); pushDrafts(); flush(); };
  App.Store = S;
})();
